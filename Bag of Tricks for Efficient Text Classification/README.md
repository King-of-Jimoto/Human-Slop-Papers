# Bag of Tricks for Efficient Text Classification

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**§3.1の「bigramで1–4%改善」はTable 1の差（0.3–4.4点）と両立しない可能性がある。**

[原論文](https://arxiv.org/abs/1607.01759) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:1607.01759v3` |
<!-- AUTO-CASE-META:END -->

Joulin et al. (`arXiv:1607.01759v3`) §3.1 は "adding bigram information improves the performance by 1-4%" と述べる。

1. **数値反例:** Table 1 の fastText h=10（bigramあり − なし）の差は AG +1.0、Sogou +2.9、DBP +0.5、Yelp P. +1.9、Yelp F. +3.5、Yah. A. +0.3、Amz. F. +4.4、Amz. P. +3.4 点で、範囲は0.3–4.4点である。小数第1位への丸めを考慮しても0.3が1に、4.4が4になることはなく、相対改善率（約0.42–7.89%）でも範囲外である。
2. **対照条件:** 8件中5件（+1.0/+2.9/+1.9/+3.5/+3.4）は主張された1–4の内側にあり、差の取り方自体は論文と一致する。
3. **修正:** §3.1 は「0.3–4.4点の改善」。既報 errata は見つからなかった。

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
- **対象命題（誤り／不一致候補）:** Section 3.1 of arXiv:1607.01759v3: adding bigram information improves performance by 1-4%.
- **修正・成立条件:** Table 1 gives bigram gains of 0.3-4.4 accuracy points across the eight datasets (Yah. A. +0.3 and DBP +0.5 below 1; Amz. F. +4.4 above 4). No author errata found. Formalization is out of scope because this is table arithmetic.
- **数値確認:** Section 3.1: 'adding bigram information improves the performance by 1-4%'. Table 1 fastText h=10 with vs without bigram differences (points): AG +1.0, Sogou +2.9, DBP +0.5, Yelp P. +1.9, Yelp F. +3.5, Yah. A. +0.3, Amz. F. +4.4, Amz. P. +3.4. The range is 0.3-4.4 points, outside 1-4 at both ends; rounding of the printed one-decimal values cannot move 0.3 up to 1 or 4.4 down to 4, and relative gains (0.42%-7.89%) also fall outside.
- **対照条件:** Five of the eight differences (+1.0/+2.9/+1.9/+3.5/+3.4) lie inside the claimed 1-4 range, so the difference computation itself matches the paper's method.
- **データ整合性:** Differences recomputed from all eight printed Table 1 fastText h=10 rows; rounding intervals checked.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:1607.01759v3`（[出典](https://arxiv.org/abs/1607.01759)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
