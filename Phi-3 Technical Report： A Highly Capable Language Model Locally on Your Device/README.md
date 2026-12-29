# Phi-3 Technical Report

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**6ページのベンチマーク表の `Average` 行で、GPT-3.5 version 1106 の `72.8` と Phi-3-medium 14b の `76.7` が、同じ列に並ぶ20行の平均（`73.776` と `77.19`）から到達できない。**

[原論文](https://arxiv.org/abs/2404.14219) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Medium` | 未確認（未報告候補） | `stdlib` | [Lean 4](../formal/lean/Phi3TableAverage.lean) | `arXiv:2404.14219v4` |
<!-- AUTO-CASE-META:END -->

`arXiv:2404.14219v4` の6ページにある無番号のベンチマーク表（`tbl:benchmarks`）は、20のベンチマークを行、9モデルを列にとり、最終行に `Average` を置く。各列の20スコアを合計し、記載の `Average` と照合した（すべて `fractions.Fraction` による厳密計算）。

| 列 | 記載 Average | 20行合計 | 厳密平均 | 差 |
| --- | --- | --- | --- | --- |
| Phi-3-mini 3.8b | 69.7 | 1394.30 | 69.715 | +0.015 |
| Phi-3-small 7b | 73.6 | 1473.70 | 73.685 | +0.085 |
| **Phi-3-medium 14b** | **76.7** | 1543.80 | **77.190** | **+0.490** |
| Mistral 7b | 58.9 | 1178.40 | 58.920 | +0.020 |
| Gemma 7b | 59.3 | 1186.50 | 59.325 | +0.025 |
| Llama-3-In 8b | 67.3 | 1346.80 | 67.340 | +0.040 |
| Mixtral 8x7b | 66.8 | 1337.60 | 66.880 | +0.080 |
| **GPT-3.5 v1106** | **72.8** | 1475.52 | **73.776** | **+0.976** |

各セルは小数第1位表示であり、入力の丸め幅は `±0.05`、`Average` の表示丸めも `±0.05` なので、記載スコアから到達できる平均の幅は厳密平均 `±0.1` になる。

- Phi-3-medium 14b: 到達可能域 `[77.14, 77.24]` に対し `76.7` は `[76.65, 76.75)` を要求し、交わらない。
- GPT-3.5 v1106: 到達可能域 `[73.726, 73.826]` に対し `72.8` は `[72.75, 72.85)` を要求し、交わらない。
- 他6列は差が最大 `0.085` で、いずれも到達可能域に入る。

GPT-3.5 列は1行落としても `72.8` を再現できない（19行平均で `[72.75, 72.85)` に入る組み合わせは無い）。また同じ表で小数第2位まで印刷されているセルは BigBench-Hard の `68.32` のみである。本記録は観察可能な数値の食い違い候補のみを記す。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/Phi3TableAverage.lean)（20セル平均の厳密値、入力丸めで平均が動きうる幅が `±0.05` であること、Phi-3-medium と GPT-3.5 の記載値がその幅の外にあること、他6列が幅の内側にあることを証明）

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 採点・表の相違候補（`benchmark-bug-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** In arXiv:2404.14219v4 the Average row of the p.6 benchmark table is the mean of the twenty benchmark scores printed in the same column, for every column.
- **修正・成立条件:** The printed 72.8 for GPT-3.5 version 1106 and 76.7 for Phi-3-medium 14b cannot be the means of their printed 20-row columns: the exact means are 73.776 and 77.19, and input rounding plus one-decimal printing confines any reachable value to \[73.726, 73.826\] and \[77.14, 77.24\], which exclude both cells, while the other six columns lie within 0.085 of their means.
- **数値確認:** The p.6 benchmark table's GPT-3.5 version 1106 column sums to 1475.52 over its 20 rows (exact mean 73.776) but prints Average 72.8, off by 0.976; Phi-3-medium 14b sums to 1543.80 (exact mean 77.19) and prints 76.7, off by 0.490.
- **対照条件:** The other six columns are reachable from their own 20 printed scores: mini 69.715 vs 69.7, small 73.685 vs 73.6, Mistral 7b 58.920 vs 58.9, Gemma 7b 59.325 vs 59.3, Llama-3-In 8b 67.340 vs 67.3, Mixtral 8x7b 66.880 vs 66.8, all inside the 0.1 window left by input rounding plus one-decimal printing.
- **データ整合性:** Exact fractions.Fraction 20-row means for all eight columns, plus a single-row-drop scan (no 19-row mean of the GPT-3.5 column reproduces 72.8) and a precision scan showing BigBench-Hard 68.32 as the only two-decimal cell in the table.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/Phi3TableAverage.lean)
- **固定参照:** `arXiv:2404.14219v4`（[出典](https://arxiv.org/abs/2404.14219)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
