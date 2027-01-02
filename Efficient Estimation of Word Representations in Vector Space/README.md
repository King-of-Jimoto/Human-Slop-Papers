# Efficient Estimation of Word Representations in Vector Space

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table 4のRNNLM行Total（12.7/24.6）は明記された問題数の加重平均（12.27/23.84）と両立しない可能性がある。**

[原論文](https://arxiv.org/abs/1301.3781) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:1301.3781v3` |
<!-- AUTO-CASE-META:END -->

Mikolov et al. (`arXiv:1301.3781v3`) §4.1 は評価集合を semantic 8,869問、syntactic 10,675問（計19,544問）と固定する。したがって Table 4 の Total は Semantic と Syntactic の加重平均になるはずである。

1. **数値反例:** RNNLM 80d は (8869×4.9 + 10675×18.4)/19544 = 12.27 で印刷値12.7、640d は (8869×8.6 + 10675×36.5)/19544 = 23.84 で印刷値24.6 である。差0.43/0.76点は小数第1位への丸め（上限約0.10点）では説明できない。82K語彙のRNNLMで語彙外単語を含む問題が除外されていた可能性はあるが、論文にその記載はなく、Table 4 caption は "Full vocabularies are used" と述べる。
2. **対照条件:** 同じ加重平均で CBOW 300d は36.04（印刷36.1）、Skip-gram 300d は53.22（印刷53.3）と丸め範囲で一致する。
3. **修正:** 明記された分母では Total は約12.3%/23.8%。除外があったなら実際の分母と除外規則の開示が必要。既報 errata は見つからなかった。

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
- **対象命題（誤り／不一致候補）:** Table 4 of arXiv:1301.3781v3: RNNLM Total accuracies 12.7% (80d) and 24.6% (640d) over the stated 8,869/10,675-question test set.
- **修正・成立条件:** With the stated denominators the printed Semantic/Syntactic values give Totals of about 12.3% and 23.8%. If out-of-vocabulary questions were excluded for the RNNLM rows, the actual denominators and exclusion rule need disclosure, since the Totals then cover a different subset than other rows. No author errata found. Formalization is out of scope because this is table arithmetic.
- **数値確認:** Section 4.1 fixes the test set at 8,869 semantic and 10,675 syntactic questions (19,544 total), so Table 4 Total should be the weighted mean of Semantic and Syntactic. RNNLM 80d: (8869\*4.9+10675\*18.4)/19544=12.27, printed 12.7. RNNLM 640d: (8869\*8.6+10675\*36.5)/19544=23.84, printed 24.6. Gaps of 0.43/0.76 points exceed what one-decimal rounding can explain (about 0.10). A likely cause is undisclosed exclusion of out-of-vocabulary questions for the 82K-vocabulary RNNLM, but the paper does not state any exclusion and Table 4 caption says full vocabularies are used.
- **対照条件:** Other Table 4 rows match the same weighted mean within rounding: CBOW 300d gives 36.04 (printed 36.1) and Skip-gram 300d gives 53.22 (printed 53.3).
- **データ整合性:** Weighted means recomputed from printed Semantic/Syntactic values and the stated question counts; rounding intervals checked.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:1301.3781v3`（[出典](https://arxiv.org/abs/1301.3781)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
