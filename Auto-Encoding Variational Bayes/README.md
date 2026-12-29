# Auto-Encoding Variational Bayes

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**arXiv:1312.6114v1 のベルヌーイ・デコーダの式には、`y = exp(...)` が確率の範囲外になり得る点（`log(1-y)` が未定義になり得る）と、`-(1-x_i)log(1-y_i)` の符号反転により「対数尤度」が正になり得る点（x=0, y=1/4 で +0.2877 = log(4/3)）がある（後版で修正済）。**

[原論文](https://arxiv.org/abs/1312.6114) · [最新版 (v11)](https://arxiv.org/abs/1312.6114v11) · [一覧](../README.md)

VAE 論文（`arXiv:1312.6114v1`）のデコーダ例は次式を提示している（v4 まで同一）:

```
log p(x|z) = sum_i [ x_i log y_i - (1-x_i) · log(1-y_i) ]
where       y = exp(W2 tanh(W1 z + b1) + b2)
```

1. **ドメイン欠陥 (A):** `y = exp(...)` は非有界で、通常のパラメータ点（z=0.5, W1=1, b1=0, W2=1, b2=1）で `y = 4.315086 > 1`。ベルヌーイ確率ではなく `log(1-y)` は未定義（`math.log` は ValueError）。
2. **符号欠陥 (B):** 有効な `y ∈ (0,1)` でも `-` 符号が第2項を反転させる。x=0, y=1/4 では `-log(3/4) = +0.287682 > 0`、暗黙の「確率」は `exp(v1) = 4/3 > 1`。D=3 のベクトル例 x=(0,1,0), y=(1/2,3/4,1/2) では合計 `+log(3) = +1.098612`。
3. **上游修正:** arXiv v5 が `y = f_sigma(...)`（sigmoid）で A を、v6 が `+` 符号で B を修正し、v11 の Appendix C.1（Bernoulli MLP as decoder）に両修正が揃う。

![Verification plot](verification.svg)

## 判定（Verdict）

- **判定:** `counterexample-proven`（`formal_status: lean4-verified`）
- **誤りの命題:** v1 のデコーダ例の式は「z から計算された確率を持つ多変量ベルヌーイの対数尤度」である。
- **修正版の正の命題:** sigmoid 出力と `+` 符号（v5/v6 以降、v11 App. C.1）は真の log-pmf であり、常に 0 以下になる。Lean 証明は順序論的抽象（`IsExpLike`: 広義単調増加かつ `e 0 = 1`、`IsLogLike`: 広義単調増加かつ `f 1 = 0`）で両欠陥を証明し、witness により非自明性も保証する。

## 再現と検証資料

- 再現スクリプト: [repro.py](repro.py)（Python 3 標準ライブラリのみ、決定的、全残差評価は `< 1e-12` で PASS 表示）
- 実行出力: [output.txt](output.txt)（`y = 4.315086 > 1`、`+0.287682`、`+1.098612`、制御条件は全て負）
- 実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
- **形式検証（Lean 4）:** [VAEBernoulliEq.lean](../formal/lean/VAEBernoulliEq.lean)
