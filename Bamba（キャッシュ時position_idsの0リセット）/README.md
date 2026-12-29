# Bamba（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**キャッシュありの既定 `position_ids` が `+ past_seen_tokens` を欠き、毎ステップ RoPE 位置が 0 に戻る。**

[既報 #52145](https://github.com/huggingface/transformers/issues/52145) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | **`Critical`** | 既報・関連Issueあり | `external-data` | スクリプト中心 | `transformers==5.24.1` |

> [!NOTE]
> **既報・関連 Issue あり:** このケースは上流リポジトリや先行議論で関連報告が確認されている既知の項目です。 関連リンク: [transformers Issue #52145](https://github.com/huggingface/transformers/issues/52145)
<!-- AUTO-CASE-META:END -->

Transformers 5.24.1 の `models/bamba/modeling_bamba.py:973-974` は `position_ids = torch.arange(hidden_states.shape[1])` のみを生成し、`past_seen_tokens` を加算しない。最小構成（CPU FP32、`L=8`）で全列一括と1トークン逐次を比較すると：

- `attn_layer_indices=[0]`: 既定 **`4.322e-04`** / 明示 `position_ids` **`1.416e-07`**
- `attn_layer_indices=[1]`: 既定 **`5.838e-04`** / 明示 `position_ids` **`1.043e-07`**
- `attn_layer_indices=[0, 2]`: 既定 **`1.817e-03`** / 明示 `position_ids` **`8.941e-08`**

既報 issue #52145（closed）。`generate()` は事前計算した `position_ids` を渡すため回避される。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Bamba's default cached position\_ids assign each new token its absolute sequence position, so token-by-token cached decoding matches the full forward.
- **修正・成立条件:** Default position\_ids must be offset by past\_seen\_tokens; passing absolute positions explicitly reduces the full-vs-cached gap from 4.3e-4..1.8e-3 to at most 1.5e-7 in all three layer layouts.
- **数値確認:** Default vs full max\_abs\_diff: 4.322e-4 (\[0\]), 5.838e-4 (\[1\]), 1.817e-3 (\[0, 2\]).
- **対照条件:** Passing explicit position\_ids drops all 3 configs to 8.941e-8..1.416e-7 (\~10^4x lower).
- **データ整合性:** output.txt isolates only the position\_ids argument across 3 attention-layer placements.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `transformers==5.24.1`（[出典](https://github.com/huggingface/transformers/issues/52145)）
- **上流・先行議論:** [transformers Issue #52145](https://github.com/huggingface/transformers/issues/52145)

</details>
<!-- AUTO-CASE-DETAILS:END -->
