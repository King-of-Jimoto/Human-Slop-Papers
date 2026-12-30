# RoBERTa: A Robustly Optimized BERT Pretraining Approach

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table 7のRACE overall 83.2はMiddle/Highの加重平均82.81と両立しない可能性がある。**

[原論文](https://arxiv.org/abs/1907.11692) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:1907.11692v1` |
<!-- AUTO-CASE-META:END -->

Liu et al. (`arXiv:1907.11692v1`) Table 7 はRoBERTaのRACE overallを83.2（Middle 86.5 / High 81.3）としている。RACEの分割比率で加重平均を取ると82.81となり、成分の丸めを許しても83.2にはならない。

1. **数値反例:** 加重平均は82.81、つまり82.8が整合する値である。
2. **対照条件:** BERT行は71.99→72.0、XLNet行は81.71→81.7と印刷値に一致する。

## 範囲と限界

表の1セルの不整合であり、手法の結論への影響は主張しない。既報errataは見つからなかった。

![Verification plot](verification.svg)

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Table 7 of arXiv:1907.11692v1: RoBERTa RACE overall 83.2 (Middle 86.5, High 81.3).
- **修正・成立条件:** The weighted average of the printed components is 82.81, i.e. 82.8. Formalization is out of scope because this is weighted-mean arithmetic.
- **数値確認:** Table 7 RACE overall 83.2 with Middle 86.5 / High 81.3: weighted average with RACE split weights (middle share about 0.29) is 82.81, incompatible with 83.2 even allowing rounding of components.
- **対照条件:** BERT row weighted average 71.99 rounds to printed 72.0; XLNet 81.71 rounds to 81.7.
- **データ整合性:** Weighted-mean recomputation from printed components; control rows checked.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:1907.11692v1`（[出典](https://arxiv.org/abs/1907.11692)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
