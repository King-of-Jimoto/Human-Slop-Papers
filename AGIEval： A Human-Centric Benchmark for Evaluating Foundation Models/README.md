# AGIEval

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table 2（zero-shot / zero-shot CoT）の `Average` 行のうち、zero-shot TD-003 の `38.1` だけが記載21行の平均 `37.6667` から到達できない。表キャプションは「20 tasks」だが、印刷されているタスク行は21行である。**

[原論文](https://arxiv.org/abs/2304.06364) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Medium` | 未確認（未報告候補） | `stdlib` | [Lean 4](../formal/lean/AGIEvalTable2.lean) | `arXiv:2304.06364v2` |
<!-- AUTO-CASE-META:END -->

`arXiv:2304.06364v2` の Table 2 に並ぶ21タスク行のスコアを列ごとに合計し、`Average` 行の記載値と照合した（すべて `fractions.Fraction` による厳密計算）。

| 列 | 記載 Average | 21行合計 | 厳密平均 | 差 |
| --- | --- | --- | --- | --- |
| zero-shot TD-003 | 38.1 | 791.00 | 37.6667 | −0.4333 |
| zero-shot ChatGPT | 42.9 | 899.90 | 42.8524 | −0.0476 |
| zero-shot GPT-4 | 56.4 | 1184.00 | 56.3810 | −0.0190 |
| zero-shot CoT TD-003 | 37.4 | 786.10 | 37.4333 | +0.0333 |
| zero-shot CoT ChatGPT | 43.2 | 907.00 | 43.1905 | −0.0095 |
| zero-shot CoT GPT-4 | 58.4 | 1225.80 | 58.3714 | −0.0286 |

各セルは小数第1位表示なので、記載スコアが正しいと仮定したときにありうる真の平均は表示平均 `±0.05`、すなわち zero-shot TD-003 では `[37.6167, 37.7167]` に入る。`38.1` を表示できるのは `[38.05, 38.15)` の平均だけであり、両者は交わらない。

記載値 `38.1` が再現できるのは20行での平均のときだけである。

- AQuA-RAT（29.9）を除く20行: `(791 − 29.9) / 20 = 38.055` → `38.1` と表示される
- GK-Math-QA（28.2）を除く20行: `(791 − 28.2) / 20 = 38.140` → `38.1` と表示される

同じ表の他5列は21行平均と一致するため、行全体ではなく zero-shot TD-003 の1セルだけが合わない可能性がある。キャプションの「20 tasks」と印刷21行の食い違いも同時に観察できる。本記録は観察可能な数値の食い違い候補のみを記す。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/AGIEvalTable2.lean)（21セルの平均 `113/3` と、入力丸めで動きうる幅が `38.05` 未満であることからモデル上の `Consistent` が成り立たないこと、他5列が `Consistent` であること、20行平均だけが `38.1` を再現することを検査）

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 採点・表の相違候補（`benchmark-bug-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** In arXiv:2304.06364v2 the zero-shot Text-Davinci-003 Average of 38.1 printed in Table 2 is the mean of the task scores displayed in that table.
- **修正・成立条件:** The 21 displayed zero-shot TD-003 scores sum to 791.00, so every mean consistent with the printed one-decimal cells lies in \[37.6167, 37.7167\] and no assignment of the unrounded scores can print 38.1; the printed value is a twenty-row mean (dropping AQuA-RAT gives 38.055, dropping GK-Math-QA gives 38.140), matching the caption's 20 tasks against the 21 printed rows, and the other five Average cells are the exact 21-row means.
- **数値確認:** Table 2 zero-shot Text-Davinci-003 column: the 21 printed task scores sum to 791.00, an exact mean of 113/3 = 37.6667, while the row prints Average 38.1, which needs a mean of at least 38.05.
- **対照条件:** The five other Average cells in the same row are the 21-row means to within 0.0476 (ChatGPT 42.8524 vs 42.9, GPT-4 56.3810 vs 56.4, CoT TD-003 37.4333 vs 37.4, CoT ChatGPT 43.1905 vs 43.2, CoT GPT-4 58.3714 vs 58.4).
- **データ整合性:** Exact fractions.Fraction 21-row means for all six Average cells plus a single-row-drop scan of the TD-003 column; the caption says 20 tasks while 21 task rows are printed, and the printed 38.1 is reachable exactly as a 20-row mean.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/AGIEvalTable2.lean)
- **固定参照:** `arXiv:2304.06364v2`（[出典](https://arxiv.org/abs/2304.06364)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
