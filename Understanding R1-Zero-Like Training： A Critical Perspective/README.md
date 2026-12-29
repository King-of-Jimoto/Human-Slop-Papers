# Understanding R1-Zero-Like Training: A Critical Perspective (Dr. GRPO)

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**グループ平均ベースラインは自分自身の報酬 `R_i` を含むため、Appendix A Eq.(6) の方策勾配推定量の期待値は `∇J` ではなく `(1 − 1/G)·∇J` になる。**

[原論文](https://arxiv.org/abs/2503.20783) (arXiv:2503.20783v2, Appendix A Eq.(6)) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `High` | 既知の制約 | `stdlib` | [Lean 4](../formal/lean/DrGRPOBias.lean) | `arXiv:2503.20783v2, Appendix A Eq.(6) (eq:grpo_pg_without_kl)` |

> [!NOTE]
> **既知の制約・議論あり:** このケースは論文・実装上の既知の制約または先行研究で議論されている性質です。
<!-- AUTO-CASE-META:END -->

Dr. GRPO は GRPO の `std` 正規化と `1/|o_i|` を外し、Eq.(6) でベースラインをグループ平均 `mean({R(q,o_1),...,R(q,o_G)})` とした上で、

`∇J = E[(1/G) Σ_i Σ_t ∇log π(o_{i,t}) Ã_{i,t}],  Ã_{i,t} = R(q,o_i) − mean({R_1..R_G})`

を**不偏**な方策勾配の等式として表示する。しかしグループ平均は `R_i` 自身を含むため、score `∇log π(o_i)` が自分のベースライン項と相関する。

単一トークン応答のモデル（語彙 `{a,b}`、`π(a)=p`、`R(a)=1`、`R(b)=0`、score は `1/p` と `−1/(1−p)`、真の勾配 `∇J = dE[R]/dp = 1` は任意の `G` で一定）で全 2^G 個の結果を有理数厳密に列挙すると、

`E[Eq.(6) 推定量] = (1 − 1/G)·∇J`

となる。`G=2` で `1/2`、`G=3` で `2/3`、`G=4` で `3/4`、`G=8` で `7/8`（いずれも `∇J=1` に対して）。

表示された Eq.(6) の等式はちょうど係数 `(1−1/G)` だけずれている。実際、この推定量は点ごとに RLOO 推定量（自分を除く `G−1` 個の平均をベースラインに使う）の定数倍 `((G−1)/G)` に一致し、RLOO 自体は厳密に不偏（`E = 1`）。

つまり不偏性は、`R_i` を自分のベースラインから取り除いて初めて成立する（なお固定グループサイズ `G` の下ではこの定数倍 `(1−1/G)` はステップ幅／学習率に吸収されるため、実用上の最適化方向自体は RLOO と比例関係にある）。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/DrGRPOBias.lean) — 任意の `G` と `p ∈ (0,1)` について `E[Eq.(6) 推定量] = (G−1)/G`、RLOO は `E = 1`、そして `G=2` での反例 `1/2 ≠ 1` を検証。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** Appendix A Eq.(6) (eq:grpo\_pg\_without\_kl) sets the baseline B = mean({R(q,o\_1),...,R(q,o\_G)}) and displays grad J = E\[(1/G) sum\_i grad log pi(o\_i) Atilde\_i\] with Atilde\_i = R\_i - mean({R\_1..R\_G}) as an equality: an unbiased policy-gradient estimator once the std factor is removed.
- **修正・成立条件:** The group mean contains R\_i itself, so the score grad log pi(o\_i) is correlated with its own baseline: E\[(1/G) sum\_i grad log pi(o\_i)(R\_i - mean(R))\] = (1 - 1/G) grad J, e.g. 1/2 at G=2 instead of 1. The estimator equals ((G-1)/G) times the RLOO estimator, so the displayed Eq.(6) identity is false by exactly that factor (for fixed group size G this constant (1 - 1/G) factor is absorbed into the learning rate); exact unbiasedness requires the leave-one-out baseline (mean of the other G-1 rewards), which gives E\[estimator\] = grad J.
- **数値確認:** Exact Fraction enumeration over all 2^G outcomes (p=1/3): E\[Eq.(6) estimator\] = 1/2 (G=2), 2/3 (G=3), 3/4 (G=4), 7/8 (G=8), while the true gradient grad J = dE\[R\]/dp = 1 at every G; the bias factor is exactly (G-1)/G.
- **対照条件:** RLOO (baseline = mean of the other G-1 rewards, independent of R\_i) is exactly unbiased in the same model: E\[estimator\] = 1 = grad J for every G.
- **データ整合性:** Exact rational arithmetic (no rounding); asserts E\[Eq.(6) estimator\] == (G-1)/G \* grad J and E\[RLOO\] == grad J hold exactly for G in {2,3,4,8}; at G=2, p=2/5 the expectation is again exactly 1/2, confirming the bias factor is independent of p.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/DrGRPOBias.lean)
- **固定参照:** `arXiv:2503.20783v2, Appendix A Eq.(6) (eq:grpo_pg_without_kl)`（[出典](https://arxiv.org/abs/2503.20783)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
