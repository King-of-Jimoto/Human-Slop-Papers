# Locally Typical Sampling（タイピカル集合の補集合の反転）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**タイピカル性の補集合の確率が「1 − ε に収束する」と本来の主張の補を取る形で書かれている。**

[原論文](https://arxiv.org/abs/2202.00666) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `Medium` | 数理的性質 | `stdlib` | [Lean 4](../formal/lean/TypicalSampling.lean) | `arXiv:2202.00666v6; Sec.3` |
<!-- AUTO-CASE-META:END -->

典型性定理（論文自身のProposition 3.4）は「`P(y ∈ T_ε) ≥ 1 − ε`」、すなわち**補集合の確率は高々 ε で 0 に収束する**ことを示す。一方、Sec. 3の記述はこれを反転して `P(y ∉ T_ε) → 1 − ε` であるかのように述べており、`P(∉ T_ε) → 1 − ε` と読むと `P(∈ T_ε) → ε` となって典型性の主張と食い違う可能性がある。

論文自身の例（i.i.d.、`p(H)=3/5`、エントロピー `H=0.673012` ナット）で完全な有理数二項和により検証すると：

| ε | 論文の主張（1−ε） | 実測の `P(∉ T_ε)`（T=2000 まで厳密減少） |
|---|---|---|
| 0.01 | 0.99 | 0.7492 → 0.0238（T=2000） |
| 0.10 | 0.90 | 0.1011 → 0.00024（T=50）→ 1e-9 未満 |

たとえば `ε=0.1, T=50` で真の値は `0.00024228` であり、主張される `0.9` とは約3700倍の乖離がある。補集合確率は `P(∈ T) + P(∉ T) = 1`（恒等式）を満たしながら単調に 0 へ向かう。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/TypicalSampling.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** The probability that a sequence is NOT in the typical set T\_eps tends to 1 - eps (Sec. 3, inverting the complement of the typicality statement).
- **修正・成立条件:** Typicality (Proposition 3.4) gives P(y in T\_eps) &gt;= 1 - eps, so the complement probability is at most eps and tends to 0: P(y NOT in T\_eps) &lt;= eps -&gt; 0, never 1 - eps. At eps=0.1 the true complement probability at T=50 is 0.00024, not 0.9.
- **数値確認:** Exact rational binomial sums on the paper's own i.i.d. coin example (p=3/5): P(NOT in T\_eps) strictly decreases, 0.749 -&gt; 0.024 for eps=0.01 and 0.101 -&gt; 0.00024 -&gt; below 1e-9 for eps=0.1, instead of converging to 1-eps (0.99 / 0.90).
- **対照条件:** The complement law P(in T) + P(NOT in T) = 1 is asserted identically for every computed (eps, T) pair, so a limit of 1-eps for the complement would force P(in T) -&gt; eps, contradicting typicality P(in T) &gt;= 1-eps.
- **データ整合性:** All binomial sums use fractions.Fraction; membership |surprisal - H| &lt; eps is evaluated in floats but the summed probabilities are exact rationals, and P(out) &lt; eps assertions are exact rational comparisons.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/TypicalSampling.lean)
- **固定参照:** `arXiv:2202.00666v6; Sec.3`（[出典](https://arxiv.org/abs/2202.00666)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
