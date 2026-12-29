# GPT-4 Technical Report

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table 10（App. C.1）の USA Biolympiad 行は、いかなる正の汚染率でも両立し得ない数値を並べている（汚染率 3.00% は150問では 4.5 問、全体スコア 58.17% は非汚染スコアの桁毎のコピー）。**

[原論文](https://arxiv.org/abs/2303.08774) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `High` | 既報・関連Issueあり | `stdlib` | [Lean 4](../formal/lean/GPT4Table10.lean) | `arXiv:2303.08774v6` |

> [!NOTE]
> **既報・関連 Issue あり:** このケースは既報または関連議論がある項目として分類されています。
<!-- AUTO-CASE-META:END -->

OpenAI（`arXiv:2303.08774v6`）の Table 10（付録C.1）は、試験毎の GPT-4 性能とデータ汚染を問数・汚染率・全体・非汚染・汚染のみ・劣化率の列で報告する。`USA Biolympiad Semifinal Exam 2020` 行は次の通りである。

1. **(A) GRIM型の整数性検査:** この試験は `150` 問で、印刷された汚染率は `3.00%` である。汚染問数が整数なら `3.00% × 150 = 4.5` 問となり、`k/150` が 0.005% 以内で 3.00% になる整数 `k ∈ {0..150}` は見当たらない（最近傍は `4/150 = 2.67%` と `5/150 = 3.33%`）。49行全体でこの条件から外れるのはこの行のみである。
2. **(B) 重み付き平均との不整合（採点粒度に依存しない）:** 同じ行は汚染のみ `28.89%`、非汚染 `58.17%` を報告する。正の重み `w` の下では全体スコアは `w·28.89 + (1-w)·58.17 < 58.17` に収まる（行自身の `w = 3.00%` では `57.2916%`）。ところが印刷された全体スコアは `58.17%` で、非汚染スコアと同じ値が記載されており、両列が同時に成立しない可能性がある。

![Verification plot](verification.svg)

<details>
<summary>判定の要約（Verdict・日本語）</summary>

- **判定:** `benchmark-bug-proven`（`formal_status: lean4-verified`）
- **誤りの命題:** Table 10 の USA Biolympiad Semifinal Exam 2020 行（150問、汚染 3.00%、全体 58.17%、非汚染 58.17%、汚染のみ 28.89%）は単一の評価に由来する整合した数値である。
- **修正版の正の命題:** 汚染率が整数問数の比率なら最近傍は `4/150 = 2.67%` または `5/150 = 3.33%` となり、全体スコアは `w·28.89 + (1-w)·58.17 < 58.17` を満たす必要がある。`58.17/58.17/28.89/3.00%` の組み合わせは、正の汚染重みの前提（および整数汚染問数の前提）の下ではそれぞれ整合しない可能性がある。

</details>

## 再現と検証資料

- 再現スクリプト: [repro.py](repro.py)（Python 3 標準ライブラリのみ、`fractions.Fraction` の厳密計算で決定的）
- 実行出力: [output.txt](output.txt)（49行ベースラインで違反はこの行のみ、`w=3%` の混合 `57.2916%`、`4/150 = 2.67%`・`5/150 = 3.33%`）
- 実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
- **形式検証（Lean 4）:** [GPT4Table10.lean](../formal/lean/GPT4Table10.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 採点・表の相違候補（`benchmark-bug-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** The USA Biolympiad Semifinal Exam 2020 row of Table 10 (150 questions, 3.00% contamination, overall 58.17%, non-contaminated 58.17%, contaminated-only 28.89%) is an internally consistent record of a single evaluation (arXiv:2303.08774v6 App. C.1).
- **修正・成立条件:** The row is impossible for any positive contamination weight and any integer contaminated count: 3.00% of 150 questions is 4.5 (no integer k matches at 0.01% precision), and any mixture w\*28.89 + (1-w)\*58.17 with w &gt; 0 is strictly below the printed overall 58.17%, which copies the non-contaminated score verbatim.
- **数値確認:** USA Biolympiad Semifinal Exam 2020 row: 3.00% of 150 questions = 4.5, and no integer k in {0..150} has |100k/150 - 3.00| &lt;= 0.005 (nearest 4/150 = 2.67%, 5/150 = 3.33%); the partition test gives w\*28.89 + (1-w)\*58.17 = 57.2916% at the row's own w = 3.00%, strictly below the printed overall 58.17%, which is a digit-for-digit copy of the non-contaminated score.
- **対照条件:** Across all 49 Table 10 rows, 48 admit an exact integer contaminated count at the printed 0.01% precision (e.g. LSAT 39/100 = 39.00%, AMC 1/25 = 4.00%); the USA Biolympiad row is the only GRIM violation, and any positive contamination weight keeps the mixture strictly below 58.17%.
- **データ整合性:** Exact fractions.Fraction arithmetic: the mixture 3/100\*28.89 + 97/100\*58.17 = 143229/2500 = 57.2916 exactly, and all 49 rows' feasible-count scans use exact rational comparisons.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/GPT4Table10.lean)
- **固定参照:** `arXiv:2303.08774v6`（[出典](https://arxiv.org/abs/2303.08774)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
