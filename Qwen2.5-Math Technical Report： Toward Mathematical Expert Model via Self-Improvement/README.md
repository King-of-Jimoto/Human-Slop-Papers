# Qwen2.5-Math Technical Report: Toward Mathematical Expert Model via Self-Improvement

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table `instruct_en_main_results`（EN）の Qwen2.5-Math-7B-Instruct CoT 行は Avg. = 62.9 と印刷されているが、7 ベンチマークの厳密平均は 443/7 = 63.2857（偏差 +0.3857、丸め誤差の界の 3.86 倍）。アブストラクトの TIR MATH 85.3 も表の 85.2 と不一致。**

[原論文](https://arxiv.org/abs/2409.12122) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Medium` | 未確認（未報告候補） | `stdlib` | [Lean 4](../formal/lean/Qwen25MathTableAvg.lean) | `arXiv:2409.12122v1` |
<!-- AUTO-CASE-META:END -->

Qwen2.5-Math 技術レポート（`arXiv:2409.12122v1`）の EN 表 `instruct_en_main_results` は、GSM8K / MATH / MinervaMath / GaoKao2023En / OlympiadBench / CollegeMath / MMLU-STEM の 7 列と Avg. 列を持つ。

1. **不整合行:** Qwen2.5-Math-7B-Instruct（CoT）行 `(95.2, 83.6, 37.1, 66.8, 41.6, 46.8, 71.9)` の和は厳密に 443、平均は `443/7 = 63.285714…`。印刷値 `62.9` との偏差は `27/70 = +0.3857` で、1 桁丸め（セル ±0.05 → 平均 ±0.05、Avg. 自体の丸め ±0.05、計 ±0.10）では説明できない（3.86 倍）。
2. **制御:** 同表の他 40 行は全て ±0.10 内（うち 39 行は ±0.05 内）。最大偏差は 1.5B-Instruct CoT 行の +0.0714 のみ。7B 行の 7 列から 1 列除いた部分平均も 62.9 を再現しない（最も近い 62.70 でも 0.2 ズレ）。
3. **副次的:** アブストラクト（main.tex 99 行目）「MATH scores of 83.6 and 85.3」に対し、表の同行 TIR MATH は `85.2`（CoT 83.6 は一致）。

![Verification plot](verification.svg)

<details>
<summary>判定の要約（Verdict・日本語）</summary>

- **判定:** `benchmark-bug-proven`（`formal_status: lean4-verified`）
- **誤りの命題:** `instruct_en_main_results` の Avg. 列は全行で 7 列の平均に等しい（7B-Instruct CoT の 62.9 を含む）。
- **修正版の正の命題:** 7B-Instruct CoT の Avg. は 443/7 = 63.2857（丸めれば 63.3）。印刷値 62.9 は丸めの界を 3.86 倍超過し、他 40 行は全て界内。Lean 証明は和 443・偏差 27/70・隣接行（maj@8/rm@8/72B）と最悪対照行（1.5B, 1/14）の整合を機械検証する。

</details>

## 再現と検証資料

- 再現スクリプト: [repro.py](repro.py)（Python 3 標準ライブラリのみ、`fractions.Fraction` の厳密計算で決定的）
- 実行出力: [output.txt](output.txt)（全 41 行の厳密平均・偏差、±0.05 内 39 行、±0.10 内 40 行）
- 実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
- **形式検証（Lean 4）:** [Qwen25MathTableAvg.lean](../formal/lean/Qwen25MathTableAvg.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 採点・表の相違候補（`benchmark-bug-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** In arXiv:2409.12122v1 Table instruct\_en\_main\_results, the Avg. column equals the mean of the seven benchmark cells for every row, including Qwen2.5-Math-7B-Instruct CoT (printed 62.9).
- **修正・成立条件:** The Qwen2.5-Math-7B-Instruct CoT Avg. should be 443/7 = 63.2857 (rounds to 63.3); the printed 62.9 violates the 1/10 double-rounding bound by 3.86x while the other 40 rows all satisfy it (39 within ±0.05). The abstract's TIR MATH 85.3 also disagrees with the table's 85.2.
- **数値確認:** Table instruct\_en\_main\_results (EN), Qwen2.5-Math-7B-Instruct CoT row: cells (95.2, 83.6, 37.1, 66.8, 41.6, 46.8, 71.9) sum to exactly 443, so the exact 7-benchmark mean is 443/7 = 63.285714..., but the printed Avg. is 62.9 (deviation 27/70 = +0.3857, 3.86x the 1/10 bound attributable to 1-dp rounding of cells plus average).
- **対照条件:** Of the other 40 rows of the same table, 39 match their exact 7-column means within ±0.05 and all 40 within ±0.10 (the double-rounding bound); the worst other row (1.5B-Instruct CoT) deviates by only +0.0714. No 6-of-7 subset mean of the 7B CoT row reproduces 62.9 either (closest is 62.70, still 0.2 off). Secondary: the abstract prints the same model's TIR MATH as 85.3 vs the table's 85.2 (CoT 83.6 matches).
- **データ整合性:** All 41 rows transcribed from content/experiments.tex (arXiv:2409.12122v1 source); every mean, deviation, and bound check is exact fractions.Fraction arithmetic (no floats); the deviation 27/70 and bound 1/10 are compared exactly.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/Qwen25MathTableAvg.lean)
- **固定参照:** `arXiv:2409.12122v1`（[出典](https://arxiv.org/abs/2409.12122)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
