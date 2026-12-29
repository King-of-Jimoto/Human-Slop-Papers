# Gemma 4（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`inputs_embeds` のPLE逆引きで非スケール pad 行を参照し、PLE無効KV共有構成の prefill が例外で落ちる。**

[既報 #51857](https://github.com/huggingface/transformers/issues/51857) · [既報 #51578](https://github.com/huggingface/transformers/issues/51578) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `High` | 既報・関連Issueあり | `external-data` | スクリプト中心 | `transformers==5.24.1` |

> [!NOTE]
> **既報・関連 Issue あり:** このケースは上流リポジトリや先行議論で関連報告が確認されている既知の項目です。 関連リンク: [transformers Issue #51857](https://github.com/huggingface/transformers/issues/51857) · [transformers Issue #51578](https://github.com/huggingface/transformers/issues/51578)
<!-- AUTO-CASE-META:END -->

Transformers 5.24.1 の `models/gemma4/modeling_gemma4.py` には次の2件がある。

1. `inputs_embeds` 経路（2384〜2388行）が非スケールの pad 埋め込み行を使う一方、逆引き側（1726〜1743行）は `weight * sqrt(hidden_size)` と照合するため、非ゼロ pad 行では `RuntimeError` になる（ゼロ pad 行の対照は通過）。
2. `hidden_size_per_layer_input=0` かつ KV 共有層ありの構成で `per_layer_inputs` が `None` のまま添字参照（1833行）し、`TypeError: 'NoneType' object is not subscriptable` になる。

![Verification plot](verification.svg)

## 検証資料

[repro_ple.py](repro_ple.py) · [ple.txt](ple.txt) · [repro_kvshare.py](repro_kvshare.py) · [kvshare.txt](kvshare.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Gemma 4 in Transformers 5.24.1 accepts inputs\_embeds with any pad-embedding row, and runs a KV-shared prefill with per-layer embeddings disabled (hidden\_size\_per\_layer\_input=0).
- **修正・成立条件:** The PLE reverse lookup must compare against the same scaled pad embedding that the inputs\_embeds path carries, and KV-shared layers must not subscript per\_layer\_inputs when it is None; with a zero pad row the identical inputs\_embeds call succeeds.
- **数値確認:** Nonzero pad row triggers RuntimeError on inputs\_embeds path; KV-shared PLE-less prefill triggers TypeError: 'NoneType' object is not subscriptable.
- **対照条件:** Zero pad row control succeeds on the identical inputs\_embeds call.
- **データ整合性:** ple.txt and kvshare.txt verify both defects and the zero-pad control independently.
- **再現コマンド:** `python3 repro_ple.py` / 比較基準: `ple.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `transformers==5.24.1`（[出典](https://github.com/huggingface/transformers/issues/51857)）
- **上流・先行議論:** [transformers Issue #51857](https://github.com/huggingface/transformers/issues/51857) · [transformers Issue #51578](https://github.com/huggingface/transformers/issues/51578)

</details>
<!-- AUTO-CASE-DETAILS:END -->
