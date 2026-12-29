# Mamba2・Nemotron-H・Zamba2（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`time_step_limit`（`dt_limit`）がチャンク経路のみに適用され、1トークンdecode経路では未適用。**

[既報 #49465](https://github.com/huggingface/transformers/issues/49465) · [既報 #50187](https://github.com/huggingface/transformers/issues/50187) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `High` | 既報・関連Issueあり | `external-data` | スクリプト中心 | `transformers==5.24.1` |

> [!NOTE]
> **既報・関連 Issue あり:** このケースは上流リポジトリや先行議論で関連報告が確認されている既知の項目です。 関連リンク: [transformers Issue #49465](https://github.com/huggingface/transformers/issues/49465) · [transformers Issue #50187](https://github.com/huggingface/transformers/issues/50187)
<!-- AUTO-CASE-META:END -->

Transformers 5.24.1 の `models/mamba2/modeling_mamba2.py:280` はチャンク経路で `dt_limit` を clamp する一方、1トークンdecode経路（196行）には引数がない。最小構成で `time_step_limit=(0.5, inf)` を設定すると、`13 prefill + 1 decode` と全列一括の最大絶対差は **`7.506e-02`**（`(0.0, inf)` では `3.576e-07`）。

さらに `nemotron_h:415` / `zamba2:670` は `(config.time_step_min, inf)` をハードコードしており、チェックポイント側の `time_step_limit` 上限を無視する。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [harness.py](harness.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Mamba2 applies time\_step\_limit identically in the chunked forward and in single-token cached decoding.
- **修正・成立条件:** The single-token update must clamp dt with the same dt\_limit; with (0.5, inf) prefill plus decode differs from the full forward by 7.5e-2, while non-binding limits (0.0, inf) and (0.001, inf) agree within 3.6e-7.
- **数値確認:** With time\_step\_limit=(0.5, inf), 13 prefill + 1 decode vs full differs by 7.506030e-2 (rel 4.613e-2).
- **対照条件:** With (0.0, inf) and (0.001, inf) the same test yields 3.576e-7 and 2.831e-7.
- **データ整合性:** output.txt compares 3 time\_step\_limit settings under identical seeds and lengths.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `transformers==5.24.1`（[出典](https://github.com/huggingface/transformers/issues/49465)）
- **上流・先行議論:** [transformers Issue #49465](https://github.com/huggingface/transformers/issues/49465) · [transformers Issue #50187](https://github.com/huggingface/transformers/issues/50187)

</details>
<!-- AUTO-CASE-DETAILS:END -->
