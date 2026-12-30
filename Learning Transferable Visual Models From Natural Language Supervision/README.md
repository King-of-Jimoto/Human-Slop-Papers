# Learning Transferable Visual Models From Natural Language Supervision

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**§3.1.5のUCF101「7.7%上回る」は表の差では5.7ポイントの可能性がある。**

[原論文](https://arxiv.org/abs/2103.00020) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:2103.00020v1` |
<!-- AUTO-CASE-META:END -->

Radford et al. (`arXiv:2103.00020v1`) §3.1.5 はUCF101で教師ありベースラインを7.7%上回ると書いている。Table 11 の76.9とTable 10 の71.2の差は5.7ポイントである。

1. **数値反例:** §3.1.3 のaYahoo誤差削減「95%」も `(27.6-1.6)/27.6=94.2%`。Table 9 のFood-101クラス数102（正しくは101）、Country211 train 43,200（正しくは42,200）も合わない。
2. **対照条件:** 同段落のKinetics700の14.5ポイント差は表と一致する。

## 範囲と限界

本文・表の数値の不整合であり、CLIPの結論への影響は主張しない。既報errataは見つからなかった。

![Verification plot](verification.svg)

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Section 3.1.5 of arXiv:2103.00020v1: UCF101 margin 7.7%; Section 3.1.3: aYahoo error reduction 95%.
- **修正・成立条件:** UCF101 margin is 5.7 points (76.9 vs 71.2); aYahoo error reduction is 94.2%. Formalization is out of scope because this is table arithmetic.
- **数値確認:** Section 3.1.5: CLIP outperforms the supervised baseline on UCF101 by 7.7%. Tables 11/10 give 76.9-71.2=5.7 points. Section 3.1.3 aYahoo error reduction 95% is (27.6-1.6)/27.6=94.2%. Table 9 also lists Food-101 classes as 102 (75750/101=750, so 101) and Country211 train 43,200 (211x200=42,200).
- **対照条件:** Kinetics700 margin 14.5 points in the same paragraph matches the tables.
- **データ整合性:** Arithmetic on printed table values.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:2103.00020v1`（[出典](https://arxiv.org/abs/2103.00020)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
