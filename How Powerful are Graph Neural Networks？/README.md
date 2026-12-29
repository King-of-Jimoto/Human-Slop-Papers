# How Powerful are Graph Neural Networks?

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**GIN v1 の Lemma 4 は「有限なら一様なサイズ境界 |X| < N が存在する」という偽の前提に基づき、構成 f(x) = N^{-Z(x)} は全ての固定 N で非単射（Z=1 の N 個と Z=0 の 1 個が共に和 1）。v2 で bounded size に黙って弱められた。**

[原論文](https://arxiv.org/abs/1810.00826) · [修正版 (v2)](https://arxiv.org/abs/1810.00826v2) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `High` | 後版で修正済 | `stdlib` | [Lean 4](../formal/lean/GINLemma4.lean) | `arXiv:1810.00826v1` |

> [!NOTE]
> **後版で修正済:** このケースは後続バージョンで修正または条件が補完されています（記録は対象版時点の検証です）。 関連リンク: [arXiv:1810.00826v2](https://arxiv.org/abs/1810.00826v2)
<!-- AUTO-CASE-META:END -->

GIN（`arXiv:1810.00826v1`）の Lemma 4（Sec. 3.1）は sum 集約器の普遍性を主張し、付録 B の証明で「multiset X は有限だから、全ての X で |X| < N となる N が存在する。そのとき f(x) = N^{-Z(x)} とすればよい」と述べる。

1. **前提が偽:** 各 multiset の有限性は一様な基数境界を与えない。候補 N=2, 10, 100 のそれぞれで、サイズ N の有限 multiset が |X| < N に反例する。
2. **構成が非単射（繰上がり衝突）:** 全ての固定 N で、Z=1 の要素 N 個の multiset の和は `N·N⁻¹ = 1`、Z=0 の要素 1 個の和は `N⁰ = 1`。異なる有限 multiset が同じ和 1 に衝突する（N=2, 3, 10 で厳密有理数検証）。
3. **v2 の弱め化と制御:** 著者らは v2（ICLR 2019 カメラレディ、そちらでは Lemma 5）で主張を bounded size に黙って弱めた。N=3, Z ∈ {0,1,2}, |X| ≤ 2 の全 10 multiset の列挙で衝突 0 件 — bounded size 制限が構成を救う。一方、衝突する {Z=1 の 3 個} はサイズ 3 で |X| < 3 の外。非単射 Z（証明は単射を要求しない）でも単元集合 {xa}, {xb} が 1 == 1 で衝突する。

![Verification plot](verification.svg)

<details>
<summary>判定の要約（Verdict・日本語）</summary>

- **判定:** `counterexample-proven`（`formal_status: lean4-verified`）
- **誤りの命題:** v1 Lemma 4: 可算宇宙上の全ての有限 multiset に対して h(X) = Σ f(x) が一意（f(x) = N^{-Z(x)}、N は全有限 |X| の一様境界）。
- **修正版の正の命題:** 主張は bounded size（|X| < N）の multiset でのみ成立する（v2 の弱め方）。Lean 証明は (1) 一様境界の不存在、(2) 全 N ≥ 1 で h(A) = h(B) = 1 ∧ A ≠ B、(3) bounded size では 10 個の h 値が全て相異なること、を機械検証する。

</details>

## 再現と検証資料

- 再現スクリプト: [repro.py](repro.py)（Python 3 標準ライブラリのみ、`fractions.Fraction` の厳密計算で決定的）
- 実行出力: [output.txt](output.txt)（N=2,3,10 で衝突、bounded size で 10 multiset 0 衝突）
- 実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
- **形式検証（Lean 4）:** [GINLemma4.lean](../formal/lean/GINLemma4.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** Lemma 4 of arXiv:1810.00826v1: there is a function f: X -&gt; R^n with h(X) = sum\_x f(x) unique for each finite multiset X over a countable universe (with f(x) = N^{-Z(x)} for a uniform N bounding all finite |X|), because finiteness of each multiset implies a uniform bound |X| &lt; N.
- **修正・成立条件:** Finiteness does not give a uniform cardinality bound, and f(x) = N^{-Z(x)} is non-injective for every fixed N: N copies of Z=1 and one copy of Z=0 both sum to 1. The claim only holds for multisets of bounded size |X| &lt; N (the v2/ICLR camera-ready weakening, Lemma 5 there), verified exhaustively for N=3, |X| &lt;= 2.
- **数値確認:** Lemma 4's construction f(x) = N^{-Z(x)} collides for every fixed N (exact rationals): the multiset of N copies of Z=1 aggregates to N \* N^-1 = 1 and the singleton of Z=0 aggregates to N^0 = 1, verified for N in {2, 3, 10}; the premise 'finite =&gt; exists N with |X| &lt; N for all X' is violated by the size-N multiset for every candidate N in {2, 10, 100}.
- **対照条件:** v2's weakened bounded-size statement holds: exhaustive enumeration of all 10 multisets over Z in {0,1,2} with |X| &lt;= 2 (N=3) yields 0 collisions, so the bounded-size restriction is exactly what rescues the construction; the colliding multiset {3 copies of Z=1} has size 3, outside the |X| &lt; 3 bound.
- **データ整合性:** All computations use fractions.Fraction (exact rational arithmetic); the bounded-size enumeration is exhaustive by construction (multiplicity generator over m0+m1+m2 &lt;= 2), and the non-injective-Z secondary check (Z(xa)=Z(xb)=0 permitted by 'a mapping Z: X -&gt; N') shows singletons {xa}, {xb} collide as 1 == 1.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/GINLemma4.lean)
- **固定参照:** `arXiv:1810.00826v1`（[出典](https://arxiv.org/abs/1810.00826)）
- **上流・先行議論:** [arXiv:1810.00826v2](https://arxiv.org/abs/1810.00826v2)

</details>
<!-- AUTO-CASE-DETAILS:END -->
