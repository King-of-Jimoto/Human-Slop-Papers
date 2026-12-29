# Contrastive Learning with Hard Negative Samples

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**「Analysis of Hard Sampling」の証明で使われた対数の定義域制限 `(Q+1)e^{-1/t}` とリプシッツ定数 `e^{1/t}/(Q+1)` は、2行後の論文自身の bound `|f(x)^T f(x^-)| <= 1/t^2` と整合しない可能性がある。**

[原論文](https://arxiv.org/abs/2010.04592) · [一覧](../README.md)

Robinson et al.（`arXiv:2010.04592v2`）付録「Analysis of Hard Sampling」の β-convergence 命題の証明は、

> we have used the fact that f lies on the hypersphere of radius 1/t to restrict the domain of the logarithm to values greater than **(Q+1)e^{-1/t}**. Because of this the logarithm is Lipschitz with parameter **e^{1/t}/(Q+1)**. Using again the fact that f lies on the hypersphere we know that **|f(x)^T f(x^-)| <= 1/t^2** ...

と述べる。しかし半径 `1/t` の超球面上の内積は `-1/t^2` まで達する（反対側の点対）ため、対数の引数が取り得る真の下限は `(Q+1)e^{-1/t^2}` であり、`t < 1` では `1/t^2 > 1/t` より主張された下限より真に小さい。

1. **下限の食い違い候補（t=0.5, Q=1）:** 真の下限 `(Q+1)e^{-1/t^2} = 2e^{-4} = 0.036631` は、主張された下限 `(Q+1)e^{-1/t} = 2e^{-2} = 0.270671` を86.47%下回る。
2. **リプシッツステップの達成可能な違反:** 反対側の正例対 `s+ = -1/t^2` とコーシー・シュワルツ bound にある負例、β軟化された期待値の隙間 `eta = 1e-3` で、許容域の対 `A = 0.035631, B = 0.036631` が取れる。このとき `|log A - log B| = 0.027679` に対し主張された bound は `(e^{1/t}/(Q+1))|A-B| = 0.003695` でしかなく、**7.49倍**違反する。
3. **結論への影響:** 命題の結論（`L(f, q_beta) -> L*(f)`）自体は真だが、妥当なリプシッツ定数は `e^{1/t^2}/(Q+1)` であり、出版された証明は `t < 1` をカバーしていない。

![Verification plot](verification.svg)

## 判定（Verdict）

- **判定:** `counterexample-proven`（`formal_status: lean4-verified`）
- **誤りの命題:** 半径 `1/t` の超球面上で対数の引数は `(Q+1)e^{-1/t}` より大きく、ゆえに対数はリプシッツ定数 `e^{1/t}/(Q+1)` を持つ。
- **修正版の正の命題:** 同じ球面上で引数の取り得る最小値は `(Q+1)e^{-1/t^2}`（`t<1` で主張値より真に小さい）。`t=0.5, Q=1` では許容域の対 `A = 2e^{-4} - 1/1000 < B = 2e^{-4}` が `|log A - log B| > (e^{2}/2)|A-B|` を満たし、主張されたリプシッツ定数では評価できない。有効な定数は `e^{1/t^2}/(Q+1)`。

## 再現と検証資料

- 再現スクリプト: [repro.py](repro.py)（Python 3 標準ライブラリのみ、決定的。浮動小数残差はすべて `1e-12` 未満で検証し `PASS (< 1e-12)` と印字）
- 実行出力: [output.txt](output.txt)（真の下限 `0.036631` < 主張下限 `0.270671`、違反比 `7.49x`、局所傾き `1/B = 27.299 > 3.694`）
- 実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
- **形式検証（Lean 4）:** [HardNegLipschitz.lean](../formal/lean/HardNegLipschitz.lean)
