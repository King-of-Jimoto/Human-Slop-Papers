# DeBERTa: Decoding-enhanced BERT with Disentangled Attention

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table 1のGLUE平均90.00は成分からは89.88で、要旨のSQuAD改善幅も表と合わない可能性がある。**

[原論文](https://arxiv.org/abs/2006.03654) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:2006.03654v6` |
<!-- AUTO-CASE-META:END -->

He et al. (`arXiv:2006.03654v6`) Table 1 はDeBERTa-largeのGLUE平均を90.00としている。成分の和は719.0で、8で割ると89.88となり、丸めでも90.00には到達しない。

1. **数値反例:** 要旨のSQuAD v2.0「+2.3% (88.4 vs 90.7)」はTable 2 では89.4 vs 90.7で+1.3。Table 12 の1.5B平均91.17も成分からは91.05–91.08である。
2. **対照条件:** Table 1 の他行の平均は成分と一致する。

## 範囲と限界

平均値・要旨数値の不整合であり、手法の結論への影響は主張しない。

![Verification plot](verification.svg)

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Table 1 of arXiv:2006.03654v6: DeBERTa-large GLUE average 90.00; abstract SQuAD v2.0 improvement +2.3%.
- **修正・成立条件:** GLUE average from components is 89.88; SQuAD v2.0 improvement in Table 2 is +1.3 (89.4 to 90.7). Formalization is out of scope because this is table averaging.
- **数値確認:** Table 1 DeBERTa-large GLUE average 90.00: components sum to 719.0, /8=89.88, unreachable by rounding. Abstract SQuAD v2.0 +2.3% (88.4 vs 90.7) is +1.3 in Table 2 (89.4 vs 90.7). Table 12 1.5B average 91.17 is 91.05-91.08 from components.
- **対照条件:** Other Table 1 row averages match their components.
- **データ整合性:** Averages recomputed from printed components; rounding bounds checked.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:2006.03654v6`（[出典](https://arxiv.org/abs/2006.03654)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
