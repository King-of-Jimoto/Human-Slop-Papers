# Unpaired Image-to-Image Translation using Cycle-Consistent Adversarial Networks

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**§5.2 の画家データセットサイズは Appendix §7.1 の training set サイズより小さく、両立しない可能性がある。**

[原論文](https://arxiv.org/abs/1703.10593) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:1703.10593v6` |
<!-- AUTO-CASE-META:END -->

Zhu et al. (`arXiv:1703.10593v6`) §5.2 は画家データセットのサイズを Cezanne 526、Monet 1073、Van Gogh 400、Ukiyo-e 563 と述べる。Appendix §7.1 は training set サイズを Cezanne 584、Monet 1074、Van Gogh 401、Ukiyo-e 1433 と述べる。

1. **数値反例:** 4クラスすべてで Appendix の training set が §5.2 のデータセット全体より大きい（差 +58/+1/+1/+870、Ukiyo-e は2.545倍）。training set が全体を超えることはなく、splitの違いでは説明できない。
2. **対照条件:** 他のデータセット（horse 939 / zebra 1177、apple 996 / orange 1020、summer 1273 / winter 854）は本文と Appendix で一致する。著者公式リポジトリの training set サイズも Appendix 側と一致する。
3. **修正:** §5.2 の数値を Appendix §7.1 に合わせるのが妥当。既報: この不整合を指摘する errata は検索で見つからなかった。

![Verification plot](verification.svg)

## 範囲と限界

印刷された数値・式の内部不整合として記録し、実装や実験結果への影響は主張しない。不正の主張もしない。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Section 5.2 of arXiv:1703.10593v6 gives artist dataset sizes smaller than the Appendix 7.1 training-set sizes for the same classes.
- **修正・成立条件:** Section 5.2 should match Appendix 7.1 (Cezanne 584, Monet 1074, Van Gogh 401, Ukiyo-e 1433), as in the authors' repository. No author errata found. Formalization is out of scope because this is closed-form arithmetic on printed numbers.
- **数値確認:** Section 5.2 artist dataset sizes (Cezanne 526, Monet 1073, Van Gogh 400, Ukiyo-e 563) are all smaller than Appendix 7.1 training-set sizes (584, 1074, 401, 1433); differences +58/+1/+1/+870, Ukiyo-e ratio 2.545. A training set cannot exceed the whole dataset.
- **対照条件:** Other datasets agree between body and appendix (horse 939/zebra 1177, apple 996/orange 1020, summer 1273/winter 854), and the authors' official repository lists the appendix training-set sizes.
- **データ整合性:** Integer comparison of the eight printed sizes; ratios computed exactly.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:1703.10593v6`（[出典](https://arxiv.org/abs/1703.10593)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
