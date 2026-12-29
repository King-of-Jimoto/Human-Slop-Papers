# REINFORCE++: Stabilizing Critic-Free Policy Optimization with Global Advantage Normalization

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Appendix A Step 3 の証明ステップ誤り（定理の結論自体は真）: 表示された 2 つの等式は偽で、N=2 で Step 3 の「0」と主張された項は −∞ に発散し（N=3 では −0.4055）、導出された恒等式の右辺も発散する一方、真の `E[A_i|ε_i] = 2Φ(1)−1 ≈ 0.6827` は有界。**

[原論文](https://arxiv.org/abs/2501.03262) (arXiv:2501.03262v9, Appendix A `appendix:proof_GRPO` Step 3) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `Medium` | 数理的性質 | `stdlib` | [Lean 4](../formal/lean/ReinforcePPProof.lean) | `arXiv:2501.03262v9, Appendix A Step 3 (appendix:proof_GRPO)` |
<!-- AUTO-CASE-META:END -->

論文の Appendix A は「GRPO の優越度推定量は偏っている」という定理（結論自体は正しい）の証明を与える。本指摘は定理の結論ではなく**証明ステップ（Step 3）の誤り**であり、Step 3 は次の 2 つの等式を表示する:

- (S3) `E[(−(1/N) Σ_{j≠i} ε_j) · (1/D) | ε_i] = 0` — 理由付けは「`Σ_{j≠i} ε_j` の条件付き分布は 0 について対称、`1/D` は常に正」。
- (S4) `E[A_i | ε_i] = (1 − 1/N) · ε_i · g(ε_i)`, `g(ε_i) := E[1/D | ε_i]`。

しかし `ε_j` と `1/D` は**同じ乱数から計算される**ため相関があり、対称性だけでは積の期待値は消えない。設定は `r_i = θ + ε_i`、`ε_i ~ N(0,σ²)` iid、`D = sqrt((1/N) Σ_j (ε_j − ε̄)²)`、`A_i = (ε_i − ε̄)/D`。

**N=2 の厳密な帰結:** `ε̄ = (ε_i+ε_j)/2`、`D = |ε_i−ε_j|/2` より `A_i = sign(ε_i − ε_j)`（a.e.）。したがって真の条件付き期待値は

`E[A_i | ε_i = 1] = 2Φ(1) − 1 = 0.6826894921`（有限、`|·| < 1`）

である。一方 (S4) の右辺は `ε_i · E[1/|ε_i − ε_j| | ε_i]` に等しく、Gaussian では `1/|u|` 特異点で非可積分なので **+∞ に発散**する。

実際、打ち切り積分 `E[2/|ε_i−ε_j| ; |u|>δ]` は `δ = 1e-1, 1e-2, 1e-3, 1e-4` に対して `2.861, 5.089, 7.307, 9.431` と増大し、(S3) の項の打ち切り値も `−0.750, −1.862, −2.971, −4.033` と `−∞` 側へ発散する（「0」どころではない）。

**N=3 の Monte Carlo（seed 0、10^6 回）:** Step 3 の項は `−0.405504`（0 ではない）であり、そのため (S4) の値 `1.282577` は真の `E[A_i|ε_i] = 0.877073` と一致しない（なお `N=3` における各点の正規化上界は `|A_i| ≤ √(N−1) = √2 ≈ 1.4142` であり `1` ではないため、`1.283` は一般的な `|A_i| ≤ √2` 境界には反していない）。

![Verification plot](verification.svg)

形式検証では、Step 3 の前提が**すべて成立する**離散モデル（N=2、`ε_i = 1/2` を support 外の定数として固定 — 論文の証明が `ε_i` を任意の定数として扱うのと同じ付け方、`ε_j ∈ {−1,+1}` 各確率 `1/2` — 対称・平均 0、`D = |ε_i−ε_j|/2 ∈ {1/4, 3/4} > 0` で全量が定義される）において、(S3) の項が厳密に `−2/3 ≠ 0`、(S4) が左辺 `0` ≠ 右辺 `2/3`（各点で `|A_i| = 1`）となることを有理数厳密に示す。つまり 2 つの表示等式は「対称性 + 正値性」からは導かれず、Gaussian ではさらに発散によって破れる。

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/ReinforcePPProof.lean) — N=2 の厳密な簡約 `A_i = sgn(ε_i−ε_j)`（`D²` の同定を含む）と、対称 iid モデルでの (S3) `−2/3 ≠ 0`、(S4) `0 ≠ 2/3`、法の対称性・平均 0・`|A_i| = 1` を検証。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** Proof step error in Appendix A, Step 3 of 'The GRPO Advantage Estimator is Biased': displays (i) E\[(-(1/N) sum\_{j!=i} eps\_j) \* (1/D) | eps\_i\] = 0, justified only by 'the conditional distribution of sum\_{j!=i} eps\_j is symmetric about zero, while 1/D is always positive', and (ii) the derived identity E\[A\_i | eps\_i\] = (1 - 1/N) eps\_i g(eps\_i) with g(eps\_i) = E\[1/D | eps\_i\].
- **修正・成立条件:** This is a proof-step error (the bias conclusion of the theorem itself is true): eps\_j and 1/D are computed from the same draws, so symmetry of sum\_{j!=i} eps\_j does not make the product vanish. In the discrete two-point model with eps\_i = 1/2 fixed off-support outside eps\_j in {-1,+1} (D in {1/4, 3/4}), the Step-3 term is exactly -2/3 and the identity reads 0 != 2/3 with all quantities finite. For the paper's Gaussian at N=2, the Step-3 term diverges to -inf and the identity's RHS diverges while true E\[A\_i|eps\_i\] = 2\*Phi(1)-1 = 0.6827 &lt;= 1; at N=3, E\[Step-3 term\] = -0.4055 (MC, seed 0) and (S4) 1.2826 != true 0.8771 (both below the N=3 pointwise bound sqrt(2)).
- **数値確認:** Proof-step error (theorem's bias conclusion itself holds): at N=2, eps\_i=1, sigma=1, true E\[A\_i|eps\_i\] = 2\*Phi(1)-1 = 0.6826894921 (finite, |A\_i|=1), while Step-4 identity needs g(eps\_i)=E\[1/D|eps\_i\], whose truncated values 2.861, 5.089, 7.307, 9.431 at delta=1e-1..1e-4 diverge. At N=3 Monte Carlo (1e6 draws, seed 0), E\[Step-3 term\] = -0.405504 != 0 and (S4) 1.282577 != true 0.877073 (note the pointwise N=3 bound is |A\_i| &lt;= sqrt(N-1) = sqrt(2) \~ 1.4142, not 1).
- **対照条件:** In a discrete symmetric mean-zero iid noise model with D &gt; 0 at every draw (N=2, eps\_i=1/2 fixed off-support outside eps\_j in {-1,+1} with prob 1/2 each, matching how the proof treats eps\_i as an arbitrary constant), every premise Step 3 states holds (symmetry, mean zero, positivity), yet the Step-3 term is exactly -2/3 (not 0) and the derived identity reads 0 != 2/3, while |A\_i| = 1 pointwise keeps E\[A\_i|eps\_i\] bounded.
- **データ整合性:** Monte Carlo uses a fixed seed (0) and reproduces byte-identical output; the N=2 reduction is asserted exactly (A\_i == sign(eps\_i - eps\_j)) on 5 spot draws; N=3 sample mean satisfies &lt;= sqrt(2); truncated integrals use a fixed trapezoid grid of 400001 points over \[-9,9\].
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/ReinforcePPProof.lean)
- **固定参照:** `arXiv:2501.03262v9, Appendix A Step 3 (appendix:proof_GRPO)`（[出典](https://arxiv.org/abs/2501.03262)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
