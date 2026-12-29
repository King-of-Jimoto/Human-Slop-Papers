# Contrastive Learning with Hard Negative Samples

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**「Analysis of Hard Sampling」の証明で使われた対数の定義域制限 `(Q+1)e^{-1/t}` とリプシッツ定数 `e^{1/t}/(Q+1)` は、2行後の論文自身の bound `|f(x)^T f(x^-)| <= 1/t^2` と整合しない可能性がある。**

[原論文](https://arxiv.org/abs/2010.04592) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `Medium` | 数理的性質 | `stdlib` | [Lean 4](../formal/lean/HardNegLipschitz.lean) | `arXiv:2010.04592v2` |
<!-- AUTO-CASE-META:END -->

Robinson et al.（`arXiv:2010.04592v2`）付録「Analysis of Hard Sampling」の β-convergence 命題の証明は、

> we have used the fact that f lies on the hypersphere of radius 1/t to restrict the domain of the logarithm to values greater than **(Q+1)e^{-1/t}**. Because of this the logarithm is Lipschitz with parameter **e^{1/t}/(Q+1)**. Using again the fact that f lies on the hypersphere we know that **|f(x)^T f(x^-)| <= 1/t^2** ...

と述べる。しかし半径 `1/t` の超球面上の内積は `-1/t^2` まで達する（反対側の点対）ため、対数の引数が取り得る真の下限は `(Q+1)e^{-1/t^2}` であり、`t < 1` では `1/t^2 > 1/t` より主張された下限より真に小さい。

1. **下限の食い違い候補（t=0.5, Q=1）:** 真の下限 `(Q+1)e^{-1/t^2} = 2e^{-4} = 0.036631` は、主張された下限 `(Q+1)e^{-1/t} = 2e^{-2} = 0.270671` を86.47%下回る。
2. **リプシッツステップの達成可能な違反:** 反対側の正例対 `s+ = -1/t^2` とコーシー・シュワルツ bound にある負例、β軟化された期待値の隙間 `eta = 1e-3` で、許容域の対 `A = 0.035631, B = 0.036631` が取れる。このとき `|log A - log B| = 0.027679` に対し主張された bound は `(e^{1/t}/(Q+1))|A-B| = 0.003695` でしかなく、**7.49倍**違反する。
3. **結論への影響:** 命題の結論（`L(f, q_beta) -> L*(f)`）自体は真だが、妥当なリプシッツ定数は `e^{1/t^2}/(Q+1)` であり、出版された証明は `t < 1` をカバーしていない。

![Verification plot](verification.svg)

<details>
<summary>判定の要約（Verdict・日本語）</summary>

- **判定:** `counterexample-proven`（`formal_status: lean4-verified`）
- **誤りの命題:** 半径 `1/t` の超球面上で対数の引数は `(Q+1)e^{-1/t}` より大きく、ゆえに対数はリプシッツ定数 `e^{1/t}/(Q+1)` を持つ。
- **修正版の正の命題:** 同じ球面上で引数の取り得る最小値は `(Q+1)e^{-1/t^2}`（`t<1` で主張値より真に小さい）。`t=0.5, Q=1` では許容域の対 `A = 2e^{-4} - 1/1000 < B = 2e^{-4}` が `|log A - log B| > (e^{2}/2)|A-B|` を満たし、主張されたリプシッツ定数では評価できない。有効な定数は `e^{1/t^2}/(Q+1)`。

</details>

## 再現と検証資料

- 再現スクリプト: [repro.py](repro.py)（Python 3 標準ライブラリのみ、決定的。浮動小数残差はすべて `1e-12` 未満で検証し `PASS (< 1e-12)` と印字）
- 実行出力: [output.txt](output.txt)（真の下限 `0.036631` < 主張下限 `0.270671`、違反比 `7.49x`、局所傾き `1/B = 27.299 > 3.694`）
- 実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
- **形式検証（Lean 4）:** [HardNegLipschitz.lean](../formal/lean/HardNegLipschitz.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** On the hypersphere of radius 1/t the log argument is restricted to values greater than (Q+1)e^{-1/t}, so the logarithm is Lipschitz with parameter e^{1/t}/(Q+1) (arXiv:2010.04592v2, Analysis of Hard Sampling).
- **修正・成立条件:** The same sphere admits inner products down to -1/t^2 (the paper's own bound two lines later), so the attainable argument floor is (Q+1)e^{-1/t^2} &lt; (Q+1)e^{-1/t} for t &lt; 1, and the claimed Lipschitz constant is violated by attainable admissible pairs (7.49x at t=0.5, Q=1). A valid constant is e^{1/t^2}/(Q+1); the proposition's conclusion remains true.
- **数値確認:** At t=0.5, Q=1: true attainable log-argument floor (Q+1)e^{-1/t^2} = 2e^{-4} = 0.036631 &lt; claimed floor (Q+1)e^{-1/t} = 2e^{-2} = 0.270671; admissible pair A = 0.035631, B = 0.036631 gives |log A - log B| = 0.027679 &gt; claimed bound (e^{1/t}/(Q+1))|A-B| = 0.003695, a 7.49x violation; local slope 1/B = 27.299075 &gt; claimed constant 3.694528.
- **対照条件:** The paper's own next line |f(x)^T f(x^-)| &lt;= 1/t^2 is respected by the witness (antipodal positive pair and negatives at the Cauchy-Schwarz bound on the radius-2 sphere), and the identities e^{1/t}\*e^{-1/t} = 1 and e^{1/t^2}\*e^{-1/t^2} = 1 each hold to &lt; 1e-12, confirming the setup uses the real exp/log consistently.
- **データ整合性:** All displayed floors, pair values and gaps are printed at 6 decimals from double-precision exp/log; every float identity is asserted below 1e-12 and reported as PASS (&lt; 1e-12), so Python 3.10 and 3.12 produce byte-identical output.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/HardNegLipschitz.lean)
- **固定参照:** `arXiv:2010.04592v2`（[出典](https://arxiv.org/abs/2010.04592)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
