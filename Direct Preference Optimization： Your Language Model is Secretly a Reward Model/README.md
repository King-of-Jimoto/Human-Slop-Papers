# Direct Preference Optimization（付録A.4の勾配方向反転）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**付録A.4はEq.(7)の損失を好み方向を反転させて微分しており、最終的な勾配の重みも主本文Eq.(8)と相補の関係にある可能性がある。**

[原論文](https://arxiv.org/abs/2305.18290) · [GitHub Issue #60](https://github.com/eric-mitchell/direct-preference-optimization/issues/60) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `High` | 既報・関連Issueあり | `stdlib` | [Lean 4](../formal/lean/DPOAppendixGrad.lean) | `arXiv:2305.18290v3; Appendix A.4 vs Eq.(7)-(8)` |

> [!NOTE]
> **既報・関連 Issue あり:** このケースは上流リポジトリや先行議論で関連報告が確認されている既知の項目です。 関連リンク: [direct-preference-optimization Issue #60](https://github.com/eric-mitchell/direct-preference-optimization/issues/60)
<!-- AUTO-CASE-META:END -->

主本文Eq.(7)のDPO損失は `-log σ(β log(π(y_w)/π_ref(y_w)) - β log(π(y_l)/π_ref(y_l)))`、その勾配Eq.(8)の重みは `σ(r_l - r_w)` で、ポリシーが正しくなる（`r_w - r_l → ∞`）につれて0に消失する。

ところが付録A.4は `-log σ(r_l - r_w)`、すなわち**y_l と y_w を入れ替えた（好み反転の）損失**を冒頭に置きながら、最終行には先頭のマイナス符号を残したまま重みだけを反転した `σ(r_w - r_l)` と書く。恒等式 `σ(x) + σ(-x) = 1`（2.2e-16の精度で検証）より、この重みは主本文Eq.(8)の重みの**ちょうど1から引いた補**である。

1パラメータ・ロジスティックモデル（`β=0.1`、`π_ref = 0.6/0.4`）でEq.(7)損失の中心差分を実測すると、全ての `z ∈ {-6, -3, 0, 3, 6}` でEq.(8)と1e-8未満で一致し、付録A.4の式とは一致しない（`z=6` で真の勾配 `-0.036367` に対し付録式は `-0.063633`、75%の乖離）。さらにマージン `a-b → 32` とすると、付録最終行は先頭の負符号により向き自体は勝者 `y_w` 側へ押しつつも、重み `σ(r_w - r_l)` が1に近づく——つまり**ポリシーが正しいほど減衰せず最大強度で押し続ける形**になり、主本文 §4 Eq.(8) とも、冒頭に置かれた反転損失 `-log σ(r_l - r_w)`（真の勾配は `+` 符号）とも整合しない可能性がある。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/DPOAppendixGrad.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** Appendix A.4 opens with the preference-inverted loss -log sigma(r\_l - r\_w) and concludes with a minus sign and the complement weight sigma(r\_w - r\_l), presented as the gradient of the same Eq.(7) loss as Sec. 4 Eq.(8).
- **修正・成立条件:** The gradient of the Eq.(7) loss -log sigma(r\_w - r\_l) is Eq.(8) with weight sigma(r\_l - r\_w), exactly the complement of the appendix weight. Because Appendix A.4 keeps the leading minus sign while writing sigma(r\_w - r\_l), it still pushes toward the winner y\_w, but with the inverted complement weight growing to 1 as r\_w - r\_l grows instead of vanishing to 0—contradicting both Sec. 4 Eq.(8) and its own inverted opening loss -log sigma(r\_l - r\_w) (whose true gradient carries a + sign).
- **数値確認:** Central finite differences of the Eq.(7) loss -log sigmoid(r\_w - r\_l) match Eq.(8) to &lt;1e-8 at every z in {-6,-3,0,3,6}, while the Appendix A.4 formula disagrees at every z; at z=6 the true gradient is -0.036367 vs the appendix's -0.063633.
- **対照条件:** The complement identity sigma(x) + sigma(-x) = 1 holds to 2.2e-16, so the Appendix A.4 weight sigma(r\_w - r\_l) is exactly 1 minus the Eq.(8) weight sigma(r\_l - r\_w): the appendix attaches the complement weight to the gradient.
- **データ整合性:** As the preference margin a-b grows 0 -&gt; 32, the Eq.(8) weight strictly decreases (asserted monotonically) toward 0 while the appendix weight tends to 1, i.e. the two formulas prescribe opposite learning dynamics.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/DPOAppendixGrad.lean)
- **固定参照:** `arXiv:2305.18290v3; Appendix A.4 vs Eq.(7)-(8)`（[出典](https://arxiv.org/abs/2305.18290)）
- **上流・先行議論:** [direct-preference-optimization Issue #60](https://github.com/eric-mitchell/direct-preference-optimization/issues/60)

</details>
<!-- AUTO-CASE-DETAILS:END -->
