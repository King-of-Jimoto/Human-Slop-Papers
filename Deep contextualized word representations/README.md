# Deep contextualized word representations

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**要約の相対誤差削減「最大20%」「6–20%」は自論文 Table 1 の 5.8–24.9% と両立しない可能性がある。**

[原論文](https://arxiv.org/abs/1802.05365) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:1802.05365v2` |
<!-- AUTO-CASE-META:END -->

Peters et al. (`arXiv:1802.05365v2`) §1 は "including up to 20% relative error reductions"、§4 は "relative error reductions ranging from 6 - 20% over strong base models" と述べる。

1. **数値反例:** Table 1 の baseline → ELMo+baseline から相対誤差削減率を再計算すると SQuAD 24.87%、NER 21.02% で、上限20%を2件が超える。実際の範囲は 5.83–24.87%（表の relative 列は 5.8–24.9%）。
2. **対照条件:** Table 1 の relative 列自体は全6件とも再計算と一致し、§4 本文の SQuAD「24.9%」も正しい。要約範囲だけが古い／誤りで、誤りの方向は過小申告である。
3. **修正:** §1 は「up to 24.9%」、§4 は「ranging from 5.8–24.9%」（概数なら 6–25%）。既報: 公式 errata は見つからず、二次レビューでの再計算例があるため新規性は主張しない。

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
- **対象命題（誤り／不一致候補）:** Sections 1 and 4 of arXiv:1802.05365v2 summarize relative error reductions as 'up to 20%' and 'ranging from 6-20%', while Table 1 gives 5.8-24.9%.
- **修正・成立条件:** The range consistent with Table 1 is 5.8-24.9% (up to 24.9%). No author errata found; a secondary review already recomputes 5.8% and 24.9%, so no novelty is claimed. Formalization is out of scope because this is closed-form arithmetic on printed scores.
- **数値確認:** Table 1 recomputation: SQuAD 24.87%, SNLI 5.83%, SRL 17.20%, Coref 9.76%, NER 21.02%, SST-5 6.79%; range 5.8-24.9%, so the Section 1 'up to 20%' and Section 4 '6-20%' summaries are exceeded by SQuAD and NER.
- **対照条件:** Table 1's own relative column matches the recomputation on all six tasks, and Section 4's SQuAD 24.9% figure is correct; only the summary range is stale. The error understates the result.
- **データ整合性:** Relative error reduction recomputed as gain/(100-baseline) from the printed Table 1 scores for all six tasks.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:1802.05365v2`（[出典](https://arxiv.org/abs/1802.05365)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
