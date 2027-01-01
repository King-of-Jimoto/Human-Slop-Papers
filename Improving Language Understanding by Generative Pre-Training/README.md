# Improving Language Understanding by Generative Pre-Training

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**§1 の「GLUE 絶対改善 5.5%」は自論文の 72.8 vs 68.9（差 3.9 点）と両立しない可能性がある。**

[原論文](https://cdn.openai.com/research-covers/language-unsupervised/language_understanding_paper.pdf) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `OpenAI preprint (2018-06, no arXiv version)` |
<!-- AUTO-CASE-META:END -->

Radford et al.（OpenAI preprint、2018-06）§1 は "absolute improvements of 8.9% on commonsense reasoning (Stories Cloze Test), 5.7% on question answering (RACE), 1.5% on textual entailment (MultiNLI) and 5.5% on the recently introduced GLUE multi-task benchmark" と述べる。

1. **数値反例:** §4.2 本文と Table 4 は GLUE 全体スコアを ours 72.8、previous best 68.9 と明記する。絶対改善は 72.8 − 68.9 = 3.9 点で 5.5 ではない。相対改善として読んでも 3.9 / 68.9 = 5.66% で、公表値からは 5.5% にならない（未丸め値由来の相対値だったとしても "absolute" のラベルが誤り）。
2. **対照条件:** 同じ文の他の3件は一致する（Story Cloze 86.5−77.6=8.9、RACE 59.0−53.3=5.7、MultiNLI 82.1−80.6=1.5）。GLUE だけが外れる。
3. **修正:** 「3.9 points on GLUE (72.8 vs. the previous best of 68.9)」。既報: 公式 errata・先行指摘は検索で見つからなかった。

![Verification plot](verification.svg)

## 範囲と限界

印刷された数値・主張の内部不整合として記録し、実装や実験結果への影響は主張しない。不正の主張もしない。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Section 1 of the OpenAI preprint lists 5.5% among 'absolute improvements' for GLUE, while Section 4.2/Table 4 report 72.8 vs 68.9.
- **修正・成立条件:** The absolute GLUE improvement is 3.9 points (72.8 vs 68.9); as a relative figure it is 5.7% from the printed scores. No author errata or prior note found. Formalization is out of scope because this is closed-form arithmetic on printed scores.
- **数値確認:** Section 4.2/Table 4 give GLUE 72.8 vs previous best 68.9: absolute improvement 3.9 points, relative 5.66%; neither equals the Section 1 'absolute improvements of ... 5.5% on GLUE'.
- **対照条件:** The other three figures in the same sentence reproduce exactly: Story Cloze 86.5-77.6=8.9, RACE 59.0-53.3=5.7, MultiNLI 82.1-80.6=1.5.
- **データ整合性:** Differences recomputed from the printed scores in Section 4.2 and Table 4; relative reading also checked.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `OpenAI preprint (2018-06, no arXiv version)`（[出典](https://cdn.openai.com/research-covers/language-unsupervised/language_understanding_paper.pdf)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
