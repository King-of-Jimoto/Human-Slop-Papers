# MobileNets: Efficient Convolutional Neural Networks for Mobile Vision Applications

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table 2 の通常3x3畳み込み Mult-Adds 割合1.19%は1.91%の桁転置とみられ（列合計99.29%）、§4.4 の PlaNet 版 MobileNet「0.58 Million mult-adds」も1000倍小さい可能性がある。**

[原論文](https://arxiv.org/abs/1704.04861) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Medium` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:1704.04861v1` |
<!-- AUTO-CASE-META:END -->

Howard et al. (`arXiv:1704.04861v1`) Table 2 は MobileNet の層種別ごとの Mult-Adds・パラメータ割合を示す。

1. **数値反例（Table 2）:** Mult-Adds 列は 94.86 + 3.06 + 1.19 + 0.18 = 99.29% で0.71ポイント不足する。Table 1 の構成から再計算すると全体568.74M Mult-Adds、最初の通常3x3畳み込みは `3*3*3*32*112*112 = 10.84M` で1.91%。1.19%は1.91%の桁転置とみられ、修正後の列合計は約100.01%になる。
2. **対照条件:** Parameters 列は再計算値 74.59 / 1.06 / 0.02 / 24.33% とすべて一致し合計100.00%。Mult-Adds 列の他の3行も一致するため、数え方の違いではなく1セルの誤記候補である。
3. **副次的指摘（§4.4）:** PlaNet 版 MobileNet は「0.58 Million mult-adds」と書かれるが、通常の1.0 MobileNet-224 本体だけで567.7M（FC除く）、最終層10Mパラメータ分を加えると約578M ≈ 0.58 Billion。正しくは Billion 単位で、記載は1000倍小さい。パラメータ内訳 3+10=13M は一致する（対照）。
4. **副次的指摘（§4.2）:** 0.50 MobileNet-160（60.2%）が AlexNet（57.2%）・SqueezeNet（57.5%）より「4% better」は、差3.0/2.7ポイントでも相対5.2/4.7%でも両方4%にはならない。

![Verification plot](verification.svg)

## 範囲と限界

表・本文の数値表記の不整合指摘であり、モデルの結論への影響は主張しない。既報・errata は検索で見つからなかった。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** In arXiv:1704.04861v1 Table 2, the 3x3 convolution share of Mult-Adds is 1.19 percent, and Section 4.4 PlaNet MobileNet uses 0.58 Million mult-adds.
- **修正・成立条件:** The 3x3 share is 1.91 percent, and PlaNet MobileNet uses about 0.58 Billion mult-adds. Formalization is out of scope: this is table arithmetic.
- **数値確認:** Table 2 Mult-Adds column sums to 99.29 percent; recomputing from Table 1, the first 3x3 convolution is 10.84M of 568.74M mult-adds = 1.91 percent, not the printed 1.19 percent (digit transposition; corrected column sums to about 100.01 percent). Section 4.4 prints 0.58 Million mult-adds for PlaNet MobileNet, but the body alone is 567.7M and with the 10M-parameter final layer about 578M, i.e. 0.58 Billion.
- **対照条件:** The Parameters column recomputes exactly (74.59/1.06/0.02/24.33, sum 100.00) and the other Mult-Adds rows match, isolating the single cell; the 3M+10M=13M parameter split in Section 4.4 also matches.
- **データ整合性:** Stdlib recomputation from the printed Table 1 architecture; totals 568.74M mult-adds and 4.209M parameters match the printed 569M / 4.2M. No author errata found.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:1704.04861v1`（[出典](https://arxiv.org/abs/1704.04861)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
