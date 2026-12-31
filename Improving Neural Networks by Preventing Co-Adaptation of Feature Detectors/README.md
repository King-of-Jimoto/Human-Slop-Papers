# Improving Neural Networks by Preventing Co-Adaptation of Feature Detectors

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Appendix A.1 の momentum 補間式は係数が逆で、本文の「0.5から0.99へ増加」と逆に減少する可能性がある。**

[原論文](https://arxiv.org/abs/1207.0580) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:1207.0580v1` |
<!-- AUTO-CASE-META:END -->

Hinton et al. (`arXiv:1207.0580v1`) Appendix A.1 は momentum が初期値 `p_i = 0.5` から最終値 `p_f = 0.99` へ `T = 500` epoch で線形に増加すると述べ、式を `p^t = (t/T) p_i + (1 - t/T) p_f` と印刷する。

1. **数値反例:** 印刷式では `p^0 = 0.99`、`p^250 = 0.745`、`p^500 = 0.50` となり、増加ではなく減少する。
2. **対照条件:** 係数を入れ替えた `(1 - t/T) p_i + (t/T) p_f` では `0.50 -> 0.745 -> 0.99` と本文どおり増加する。中点 0.745 は両式で一致する。
3. **修正:** `p^t = (1 - t/T) p_i + (t/T) p_f`。既報: この式の誤りを指摘する errata は検索で見つからなかった。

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
- **対象命題（誤り／不一致候補）:** Appendix A.1 of arXiv:1207.0580v1 prints the momentum schedule as p^t = (t/T) p\_i + (1 - t/T) p\_f with p\_i=0.5 and p\_f=0.99, while the text says momentum increases from 0.5 to 0.99.
- **修正・成立条件:** The schedule matching the text is p^t = (1 - t/T) p\_i + (t/T) p\_f. No author errata found. Formalization is out of scope because this is closed-form arithmetic on the printed equation.
- **数値確認:** Appendix A.1 printed p^t=(t/T)p\_i+(1-t/T)p\_f with p\_i=0.5, p\_f=0.99, T=500 gives p^0=0.99, p^250=0.745, p^500=0.50: decreasing, opposite to the text's increase from 0.5 to 0.99.
- **対照条件:** Swapping the coefficients, (1-t/T)p\_i+(t/T)p\_f, gives 0.50 -&gt; 0.745 -&gt; 0.99 as the text states; the midpoint 0.745 agrees under both formulas.
- **データ整合性:** Closed-form linear interpolation evaluated at t=0, 250, 500; endpoints checked exactly.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:1207.0580v1`（[出典](https://arxiv.org/abs/1207.0580)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
