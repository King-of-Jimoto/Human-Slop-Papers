# Finetuned Language Models Are Zero-Shot Learners

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**§3の勝ち数10件は表からは12件で、GLaM比とtranslation平均にも不一致がある可能性がある。**

[原論文](https://arxiv.org/abs/2109.01652) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:2109.01652v5` |
<!-- AUTO-CASE-META:END -->

Wei et al. (`arXiv:2109.01652v5`) §3 は、best dev templateのFLANがfew-shot GPT-3に10データセットで勝つと書いている。付録表から数えると12件で、10件はaverage templateの件数である。

1. **数値反例:** GLaMとの13/19も表からは12/19。Appendix Table 3 のtranslation平均30.7はv5 Table 1 の平均31.0と合わず、v4旧値の平均と一致する。
2. **対照条件:** 同節のzero-shot GPT-3への20/25は表から正しく数えられる。

## 範囲と限界

本文の件数・平均の不整合であり、FLANの結論自体への影響は主張しない（むしろ勝ち数は過小報告）。

![Verification plot](verification.svg)

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Section 3 of arXiv:2109.01652v5: FLAN (best dev template) outperforms few-shot GPT-3 on 10 datasets; GLaM comparison 13/19; Appendix Table 3 translation average 30.7.
- **修正・成立条件:** Best-template wins over few-shot GPT-3 are 12 datasets (10 is the average-template count); GLaM is 12/19; translation average in v5 is 31.0. Formalization is out of scope because this is table counting/averaging.
- **数値確認:** Section 3 says FLAN with best dev template beats few-shot GPT-3 on 10 datasets; counting wins in the appendix tables gives 12 (10 is the average-template count). GLaM 13/19 is 12/19 from the tables, and Appendix Table 3 translation average 30.7 disagrees with v5 Table 1 average 31.0 (30.7 matches the v4 values).
- **対照条件:** Zero-shot GPT-3 comparison 20/25 in the same section counts correctly from the tables.
- **データ整合性:** Win counts and averages recomputed from the paper's own tables; v4/v5 values compared.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:2109.01652v5`（[出典](https://arxiv.org/abs/2109.01652)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
