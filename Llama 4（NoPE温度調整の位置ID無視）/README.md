# Llama 4（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**NoPEの `attn_temperature_tuning` が `position_ids` を無視し、左パディング時にスケールがずれる。**

[参照実装](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/models/llama4/modeling_llama4.py#L360-L367) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `High` | 未確認（未報告候補） | `external-data` | スクリプト中心 | `transformers==5.24.1` |
<!-- AUTO-CASE-META:END -->

Transformers 5.24.1 の `models/llama4/modeling_llama4.py:360-367` は `positions = arange(q_len) + cache_len` を使って注意温度スケールを計算し、行ごとの `position_ids` や左パディングを反映しない。`floor_scale=8192` 境界をまたぐ位置で、単独入力と左パディング入りバッチで異なるスケールが掛かる。

最小構成（CPU FP32）で左パディング行と単独入力を比較すると：

- `attn_temperature_tuning=True`: 最大差 **`2.656020e-04`**
- `attn_temperature_tuning=False`（対照）: `5.960464e-08`

調査時点で該当issueは未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** With attn\_temperature\_tuning, Llama 4 NoPE layers give a left-padded row the same logits as the same sequence run alone.
- **修正・成立条件:** The temperature scale must be derived from each row's position\_ids instead of arange(q\_len) + cache\_len; with tuning disabled the same comparison agrees within 6e-8.
- **数値確認:** Left-padded row vs standalone: max|diff|=2.656020e-4 with attn\_temperature\_tuning=True.
- **対照条件:** With attn\_temperature\_tuning=False the identical comparison drops to 5.960464e-8 (\~4456x smaller).
- **データ整合性:** output.txt isolates only the attn\_temperature\_tuning flag on identical tiny model configs.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `transformers==5.24.1`（[出典](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/models/llama4/modeling_llama4.py#L360-L367)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
