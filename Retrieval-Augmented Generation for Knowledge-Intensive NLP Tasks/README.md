# Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table 4のSpecificity列は合計93.0%しかなく、v1の18.8%が11.8%に転記ミスされた可能性がある。**

[原論文](https://arxiv.org/abs/2005.11401) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:2005.11401v4` |
<!-- AUTO-CASE-META:END -->

Lewis et al. (`arXiv:2005.11401v4`) Table 4（Jeopardy人手評価452ペア）のSpecificity列は16.8+37.4+11.8+6.9+20.1=93.0%で、100%に7.0ポイント不足する。v1では同じ表のBoth goodが18.8%で合計100.0%だった。

§4.3本文の「both factual in a further 17%」もTable 4のBoth good 11.7%と合わない。

1. **数値反例:** 上記のとおり。小数1桁5項目の丸め誤差は最大でも合計0.25ポイント程度である。
2. **対照条件:** Factuality列は合計100.0%。MS-MARCOの2.6/2.6、FEVERの4.3/2.7も表と一致する。

## 範囲と限界

表の転記ミスの候補であり、RAGの結論への影響は主張しない。両点とも二次読書ノートで既報。公式errataは見つからなかった。

![Verification plot](verification.svg)

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Table 4 of arXiv:2005.11401v4: Specificity Both good 11.8% (column total 93.0%); Section 4.3 text: both factual in a further 17%.
- **修正・成立条件:** Specificity Both good appears to be 18.8% as in v1, making the column sum 100.0%; the factuality both-good share in Table 4 is 11.7%, not 17%. Formalization is out of scope: table arithmetic.
- **数値確認:** Table 4 Specificity column sums to 16.8+37.4+11.8+6.9+20.1=93.0%, 7.0 points short of 100 (rounding of five one-decimal values explains at most 0.25). In v1 the Both-good specificity value was 18.8 and the column summed to 100.0, suggesting a transcription error. Section 4.3 text also says both factual in a further 17% vs Table 4 Both-good factuality 11.7%.
- **対照条件:** Table 4 Factuality column sums to 7.1+42.7+11.7+17.7+20.8=100.0; MS-MARCO gains 2.6/2.6 and FEVER gaps 4.3/2.7 in the text match Table 2.
- **データ整合性:** Exact addition of printed percentages; v1 comparison identifies the likely corrected value.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:2005.11401v4`（[出典](https://arxiv.org/abs/2005.11401)）
- **上流・先行議論:** [www.bloss0m.com (1)](https://www.bloss0m.com/en/paper-reading/31-retrieval-augmented-generation/)

</details>
<!-- AUTO-CASE-DETAILS:END -->
