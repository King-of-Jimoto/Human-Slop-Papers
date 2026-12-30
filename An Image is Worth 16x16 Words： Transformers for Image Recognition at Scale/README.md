# An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Appendix Table 6のhybrid計算量は7/14epochで2倍になっておらず、「all tasks」も表と合わない可能性がある。**

[原論文](https://arxiv.org/abs/2010.11929) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:2010.11929v2` |
<!-- AUTO-CASE-META:END -->

Dosovitskiy et al. (`arXiv:2010.11929v2`) Appendix Table 6 はhybridの計算量を7epochで859、14epochで1668 exaFLOPsとしている。859の2倍は1718で、どちらかが誤りである（整合する7epoch値は約834）。

1. **数値反例:** §4.2/Table 2 の「all tasks」も、ViT-L/16は5勝1分1敗（VTAB 76.28<76.29、ReaL同点）である。
2. **対照条件:** Appendix Table 6 の他の7/14epochペアは2倍に一致する。

## 範囲と限界

表と本文の数値の不整合であり、ViTの結論への影響は主張しない。

![Verification plot](verification.svg)

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Appendix Table 6 of arXiv:2010.11929v2: hybrid 859 exaFLOPs at 7 epochs and 1668 at 14 epochs; Section 4.2: outperforms on all tasks.
- **修正・成立条件:** 7-epoch hybrid compute consistent with 1668 is about 834 exaFLOPs; Table 2 record is 5 wins, 1 tie, 1 loss. Formalization is out of scope because this is table arithmetic/counting.
- **数値確認:** Appendix Table 6 hybrid exaFLOPs: 7 epochs 859, 14 epochs 1668; doubling 859 gives 1718, so one value is wrong (consistent 7-epoch value about 834). Section 4.2 all-tasks claim: ViT-L/16 in Table 2 is 5 wins 1 tie 1 loss (VTAB 76.28&lt;76.29, ReaL tie).
- **対照条件:** Other 7/14-epoch pairs in Appendix Table 6 double correctly.
- **データ整合性:** Doubling check on printed exaFLOPs; win/tie/loss count from Table 2.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:2010.11929v2`（[出典](https://arxiv.org/abs/2010.11929)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
