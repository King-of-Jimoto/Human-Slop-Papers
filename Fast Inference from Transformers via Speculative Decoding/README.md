# Fast Inference from Transformers via Speculative Decoding

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**付録 A.5 の lenience 改善倍率 2.5/3.1/3.6/5X は、c=0.015 のもとで Theorem 3.8 の上限（約2.33/2.94/3.45/4.79X）をすべて超えている可能性がある。**

[原論文](https://arxiv.org/abs/2211.17192) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `Medium` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:2211.17192v2` |
<!-- AUTO-CASE-META:END -->

Leviathan et al. (`arXiv:2211.17192v2`) Theorem 3.8 の walltime 改善倍率は `(1-alpha^(gamma+1))/((1-alpha)*(gamma*c+1))` である。付録 A.5 は `c=0.015` として、Table 5 の T5-small の alpha=0.62/0.71/0.76/0.84 に対して改善倍率 2.5/3.1/3.6/5X と書く。

しかし gamma をどう選んでも上限は約 2.33/2.94/3.45/4.79X で、印刷値に届かない。alpha の丸めを最大限許容して alpha+0.005 としても届かない。

1. **数値反例:** alpha=0.62 では最適 gamma=7 でも 2.330X で、主張 2.5X 未満。
2. **対照条件:** 次段落の alpha=0.75/0.80/0.87、gamma=8、c=0.015 は同じ式で 3.303/3.865/4.907 となり、印刷値 3.3/3.9/4.9 と一致する。式の適用自体はそちらでは正しい。
3. **修正:** c=0.015 のもとの上限は約 2.33/2.94/3.45/4.79X。

![Verification plot](verification.svg)

## 範囲と限界

付録の計算値の不整合の記録であり、speculative decoding の手法・実測 speedup（Table 2/4）への影響は主張しない。実測値が理論式を超えること自体は論文 A.3 で説明されており、本ケースはその話ではない。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Appendix A.5 of arXiv:2211.17192v2: with c=0.015, lenience 1/0.5/0.3/0.1 (alpha=0.62/0.71/0.76/0.84 for T5-small, Table 5) gives improvement factors 2.5X, 3.1X, 3.6X and 5X.
- **修正・成立条件:** Under Theorem 3.8 with c=0.015, the maximum factors over gamma are about 2.33X, 2.94X, 3.45X and 4.79X. The printed factors are unreachable for any gamma (consistent with c being dropped or misapplied). Formalization is out of scope because this is formula arithmetic on printed values.
- **数値確認:** Appendix A.5 with c=0.015 and Table 5 T5-small alpha=0.62/0.71/0.76/0.84 claims improvement factors 2.5/3.1/3.6/5. Theorem 3.8 maximized over all gamma gives only 2.330 (gamma=7), 2.939 (gamma=9), 3.446 (gamma=10), 4.789 (gamma=15). Even alpha+0.005 (rounding allowance) stays below each claim.
- **対照条件:** The next A.5 paragraph uses the same formula with c=0.015, gamma=8: alpha=0.75/0.80/0.87 gives 3.303/3.865/4.907, matching the printed 3.3/3.9/4.9. So the formula and c are applied correctly there, isolating the first set of factors.
- **データ整合性:** Exact stdlib arithmetic on the printed alpha/c values; gamma scanned 1..500, beyond which the factor only decreases for these alpha/c.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:2211.17192v2`（[出典](https://arxiv.org/abs/2211.17192)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
