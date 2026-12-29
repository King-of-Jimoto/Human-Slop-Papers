# SimPER（Theorem 3.1の反例：損失最小化はTV距離最小化ではない）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**SimPER損失の最小化がTV距離の「近似的最小化（approximately minimizing）」を主張するTheorem 3.1は、損失が線形であるがゆえに反例を持つ。**

[原論文](https://arxiv.org/abs/2502.00883) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | **`Critical`** | 数理的性質 | `stdlib` | [Lean 4](../formal/lean/SimPER.lean) | `arXiv:2502.00883v4; Theorem 3.1, Eq.(28), Eq.(32), Appendix A` |
<!-- AUTO-CASE-META:END -->

単一トークン応答（`|y| = 1`、論文自身の分析と同じく長さ正規化を除去）で

`L_SimPER(π) = −Σ_y π_ch(y)π(y) + Σ_y π_rj(y)π(y)`、`TV(p, q) = ½Σ_y |p(y) − q(y)|`

とする。`π_ch = (1/2, 1/2, 0)`、`π_rj = (1/3, 0, 2/3)`（選好対 (a,c),(a,c),(b,c),(b,a) から生成）とすると、損失係数は `π_rj − π_ch = (−1/6, −1/2, 2/3)` となり、**最も負の係数は選好トークン b にある**。よって厳密な単体上の全数探索（24分割グリッド、完全な有理数演算）により

- `argmin L_SimPER = δ_b`（点質量、`L = −1/2`）で、そこでの `TV = 1/2`
- `argmin TV = π_ch` で `min TV = 0`（そこでの `L = −1/3`）

となり、**損失最小化はTV距離を最大化する方向へ働く**。Theorem 3.1 は偽。

付随する式でも不整合候補がある：Eq. (32) の `−π_θ(y_w) ≥ TV(π_ch, π_θ)` は `−1/2 ≥ 1/2` となる例があり（点質量の winner に対し `TV = 1 − π_θ(y_w)`）、付録Aの恒等式 `E_y[TV(one-hot(y), π_θ)] = −π_θ(y_i)` は `TV ≥ 0 > −π_θ(y_i)`（`π_θ(y_i) > 0` のとき）より**符号が反転して成り立たない可能性がある**。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/SimPER.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** Theorem 3.1: minimizing the SimPER loss L\_SimPER is presented as approximately minimizing the total variation distance TV(pi\_chosen, pi\_theta); Eq.(28)/(32) support this via -pi\_theta(y\_w|x) &gt;= TV(pi\_chosen, pi\_theta) and the Appendix A identity E\_y\[TV(one-hot(y), pi\_theta)\] = -pi\_theta(y\_i).
- **修正・成立条件:** L\_SimPER is linear in pi\_theta with coefficients (pi\_rejected - pi\_chosen), so its minimizer is the point mass on the token where that coefficient is most negative - which can be a chosen token. In the verified counterexample that minimizer has TV = 1/2 while min TV = 0, so minimizing L\_SimPER does not even approximately minimize TV. Eq.(32) fails (-1/2 &gt;= 1/2 is false), and the Appendix A identity is impossible because TV &gt;= 0 while -pi\_theta(y\_i) &lt; 0 for any pi\_theta(y\_i) &gt; 0.
- **数値確認:** With pi\_chosen = (1/2, 1/2, 0) and pi\_rejected = (1/3, 0, 2/3) over three single-token responses, the exhaustive exact-rational simplex search finds argmin L\_SimPER = delta\_b with loss -1/2 and TV(pi\_chosen, delta\_b) = 1/2, while the minimum TV is 0 at pi\_theta = pi\_chosen (loss -1/3 there).
- **対照条件:** TV(pi\_chosen, pi\_chosen) = 0 exactly and every grid TV value lies in \[0, 1\]; the loss coefficients (pi\_rj - pi\_ch) = (-1/6, -1/2, 2/3) explain the failure: the most negative coefficient sits on a chosen token.
- **データ整合性:** All values are exact fractions; asserted identities include argmin = (0,1,0), L(delta\_b) = -1/2, TV(delta\_b) = 1/2, min TV = 0 at pi\_chosen with L = -1/3, and Eq.(32) failing as -1/2 &gt;= 1/2 = false.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/SimPER.lean)
- **固定参照:** `arXiv:2502.00883v4; Theorem 3.1, Eq.(28), Eq.(32), Appendix A`（[出典](https://arxiv.org/abs/2502.00883)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
