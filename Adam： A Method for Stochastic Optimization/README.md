# Adam: A Method for Stochastic Optimization

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Theorem 4.1／系（有界勾配下での平均リグレット消失）と Lemma 10.4（Kingma-Ba 上界）について、有界勾配下で反例が生じ得る（既知の議論）。**

[原論文](https://arxiv.org/abs/1412.6980) · [Reddi et al. (ICLR 2018)](https://arxiv.org/abs/1904.09237) · [Bock et al. (2018)](https://arxiv.org/abs/1804.10587) · [Akrout & Tweed (2021)](https://arxiv.org/abs/2111.08162) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | **`Critical`** | 既知の制約 | `stdlib` | [Lean 4](../formal/lean/AdamConvergence.lean) · [Rocq](../formal/rocq/AdamGamma.v) · [Z3](../formal/z3/verify_all.py) | `arXiv:1412.6980v9` |

> [!NOTE]
> **既知の制約・議論あり:** このケースは論文・実装上の既知の制約または先行研究で議論されている性質です。 関連リンク: [arXiv:1904.09237](https://arxiv.org/abs/1904.09237) · [arXiv:1804.10587](https://arxiv.org/abs/1804.10587) · [arXiv:2111.08162](https://arxiv.org/abs/2111.08162)
<!-- AUTO-CASE-META:END -->

Kingma & Ba (`arXiv:1412.6980v9`) の Theorem 4.1 および系は、有界勾配・有界反復点と減衰ステップ幅 `α_t = α/√t`（v1 では `γ_t = 1/t`）の下で `lim_{T→∞} R(T)/T = 0` を主張する。しかし証明中では `Γ_t = t v_t - (t-1) v_{t-1} ≥ 0` が暗黙に仮定されており、EMA 係数 `β_2 < 1` の下では一般には成り立たない。

1. **Theorem 4.1／系の反例（Reddi et al. 構成, `C=3, β_1=0, β_2=0.1`）:**
   領域 `F = [-1, 1]` で `f_t(x) = 3x`（`t ≡ 1 mod 3`）、`-x`（それ以外）を与えると、Theorem 4.1 の仮定（`|g_t| ≤ 3, D = 2, β_1 = 0 < 1`）をすべて満たす。ところが `t=3` で既に `Γ_3 = 3 v_3 - 2 v_2 = -0.207 < 0` となり、`t ≡ 1 mod 3` で過大な `v̂_t` が正勾配を縮小し続けるため、Adam は最悪点 `x = +1` へ収束し、平均リグレットが `2(C-2)/3 = 2/3` に留まる（`T=100000` で `R(T)/T = 0.6607`, `x_T = +0.9967`）。
2. **Lemma 10.4 の反例（`g_t = 1/√t`）:**
   `β_1, β_2 → 0` の極限で Lemma 10.4 の上界は `H_T ≤ 2√H_T`（すなわち `H_T ≤ 4`）に帰着するが、`T=31` で `H_31 = 4.027245 > 4.013599` となり上界を超過し得る。有限係数 `β_1 = β_2 = 0.1, λ = 1 - 10^{-8}` でも `t=59` で上界を超過する（`t=200` で `s_200 = 5.918134 > 5.278130`）。
3. **対照条件（AMSGrad）:**
   同じ系列上で単調非減少な `v̂_max`（AMSGrad）を用いると `x_T = -1.0000`（最適点）へ収束し、`T=100000` で `R(T)/T = -0.0021` となる。

![verification](verification.svg)

<details>
<summary>判定の要約（Verdict・日本語）</summary>

- **判定:** `counterexample-proven`（`formal_status: lean4-verified`）
- **誤りの命題:** 有界勾配・有界パラメータ空間の下で Adam（Theorem 4.1／系）は常に `lim_{T→∞} R(T)/T = 0` を満たし、Lemma 10.4 および `Γ_t ≥ 0` が成立する。
- **修正版の正の命題:** 有効二次モーメント分母を単調非減少に保つ（`v_t ≤ v_{t+1}`、AMSGrad 条件）ことで `Γ_t ≥ 0` が保証され Reddi 反例でも最適点へ収束する。また `g_t = 1/√t` における Lemma 10.4 の極限上界は `H_T ≤ 4`（`T ≤ 30`）の範囲でのみ成立する。

</details>

## 再現と検証資料

- 再現スクリプト: [repro.py](repro.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [output.txt](output.txt)（`Adam alpha_t=1/sqrt(t)` で `R(100000)/100000 = 0.6607`、`AMSGrad` で `-0.0021`、`Lemma 10.4` が `T=31` / `t=59` で上界を超過）
- **形式検証（Lean 4）:** [AdamConvergence.lean](../formal/lean/AdamConvergence.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** Under bounded gradients and bounded iterates, Adam (Theorem 4.1 / Corollary) achieves vanishing average regret lim\_{T-&gt;inf} R(T)/T = 0, supported by Lemma 10.4 and implicit Gamma\_t = t\*v\_t - (t-1)\*v\_{t-1} &gt;= 0.
- **修正・成立条件:** Enforcing non-decreasing effective second-moment denominators (v\_t &lt;= v\_{t+1}, as in AMSGrad) guarantees Gamma\_t &gt;= 0 and restores convergence on the Reddi et al. counterexample; Lemma 10.4's beta-&gt;0 harmonic reduction holds only while H\_T &lt;= 4 (T &lt;= 30).
- **数値確認:** On Reddi et al. (C=3, beta1=0, beta2=0.1), Adam with alpha\_t=1/sqrt(t) converges to x\_T=+0.9967 with R(T)/T=0.6607 at T=100000 (limit 2/3=0.666667); Lemma 10.4 fails at T=31 (H\_31=4.027245 &gt; 2\*sqrt(H\_31)=4.013599) and at t=59 for beta1=beta2=0.1 (s\_200=5.918134 &gt; bound=5.278130).
- **対照条件:** AMSGrad (monotone vhat\_max) on the exact same C=3, beta1=0, beta2=0.1 sequence converges to the optimal x\_T=-1.0000 with vanishing regret R(T)/T=-0.0021 at T=100000; Lemma 10.4 harmonic bound holds for T&lt;=30 (H\_30=3.994987 &lt;= 3.997493).
- **データ整合性:** Exact Gamma\_3 = 3\*v\_3 - 2\*v\_2 = -0.207000 &lt; 0 verified at t=3 (v\_2=1.710, v\_3=1.071) with |g\_t|&lt;=3 and x in \[-1,1\].
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/AdamConvergence.lean) · [Rocq](../formal/rocq/AdamGamma.v) · [Z3](../formal/z3/verify_all.py)
- **固定参照:** `arXiv:1412.6980v9`（[出典](https://arxiv.org/abs/1412.6980)）
- **上流・先行議論:** [arXiv:1904.09237](https://arxiv.org/abs/1904.09237) · [arXiv:1804.10587](https://arxiv.org/abs/1804.10587) · [arXiv:2111.08162](https://arxiv.org/abs/2111.08162)

</details>
<!-- AUTO-CASE-DETAILS:END -->
