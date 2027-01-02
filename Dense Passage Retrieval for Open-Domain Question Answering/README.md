# Dense Passage Retrieval for Open-Domain Question Answering

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**要旨の「BM25を9–19%上回る」はTable 2のSQuAD（−5.6点）を含めると成立しない可能性がある。**

[原論文](https://arxiv.org/abs/2004.04906) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:2004.04906v3` |
<!-- AUTO-CASE-META:END -->

Karpukhin et al. (`arXiv:2004.04906v3`) 要旨は、dense retriever が top-20 精度で BM25 を "9%-19% absolute" 上回ると述べる。

1. **数値反例:** Table 2 の Single DPR − BM25（top-20）は NQ +19.3、TriviaQA +12.5、WQ +18.2、TREC +8.9、SQuAD −5.6 点である。9–19% の範囲は SQuAD を除いた4件でのみ（丸めて）成立し、要旨にその限定はない。あわせて Table 2 caption の指標定義「percentage of top 20/100 retrieved passages that contain the answer」は、§2 の定義（検索集合に答えを含む質問の割合）と食い違う。
2. **対照条件:** §5.1 は "With the exception of SQuAD" と明記しており、SQuAD 以外の4件の差は丸めると9–19点に収まる。
3. **修正:** 要旨は「SQuADを除く4データセットで9–19点」。既報 errata は見つからなかった。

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
- **対象命題（誤り／不一致候補）:** Abstract of arXiv:2004.04906v3: outperforms BM25 by 9%-19% absolute in top-20 accuracy across a wide range of datasets; Table 2 caption metric definition.
- **修正・成立条件:** Single-dataset top-20 gaps are +19.3/+12.5/+18.2/+8.9 on NQ/TriviaQA/WQ/TREC and -5.6 on SQuAD, so 9-19% holds only excluding SQuAD (as Section 5.1 notes). Top-k accuracy is per-question (Section 2), not per-passage. No author errata found. Formalization is out of scope because this is table arithmetic.
- **数値確認:** Abstract: dense retriever outperforms BM25 by 9%-19% absolute in top-20 accuracy. Table 2 Single DPR minus BM25 top-20: NQ +19.3, TriviaQA +12.5, WQ +18.2, TREC +8.9, SQuAD -5.6. The 9-19 range (rounded) covers only the four non-SQuAD datasets, which the abstract does not state; SQuAD is below BM25. Table 2 caption also defines the metric as 'percentage of top 20/100 retrieved passages that contain the answer', whereas Section 2 defines top-k accuracy as the fraction of questions whose retrieved set contains an answer span.
- **対照条件:** Section 5.1 states the SQuAD exception explicitly ('With the exception of SQuAD, DPR performs consistently better than BM25'), and the four non-SQuAD Single gaps round to 9-19.
- **データ整合性:** Gaps recomputed from printed Table 2 top-20 values for all five datasets.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:2004.04906v3`（[出典](https://arxiv.org/abs/2004.04906)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
