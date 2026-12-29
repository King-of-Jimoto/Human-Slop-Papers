# Representation Learning with Contrastive Predictive Coding

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**v1付録A.1の根拠文「p(x_{t+k}|c_t) >= p(x_{t+k})（x_{t+k} と c_t を同時分布からサンプルするとき）」は点毎には一般に成り立たない可能性があり、正の確率の事象で反例が生じ得る（後版で改訂）。**

[原論文](https://arxiv.org/abs/1807.03748) · [一覧](../README.md)

van den Oord et al.（`arXiv:1807.03748v1`）付録A.1は、InfoNCE下界 `I(x;c) >= log(N) - L_N^opt` の導出における `>=` ステップを、

> Equation (12) holds because log(1+ak) >= log(a(k+1)) for k>0 when 0<a<=1 and because **p(x_{t+k}|c_t) >= p(x_{t+k}) when x_{t+k} and c_t are sampled from their joint distribution.**

と正当化している。しかしこの点毎の不等式は一般には成り立たない可能性がある（後版で表現が改められている）。

1. **最小反例（noisy copyチャネル）:** `X ~ Bernoulli(1/2)`、`p(c=x)=9/10` のチャネルで結合分布を作ると、事象 `(x=1, c=0)` の確率は `1/20 > 0` であるのに `p(x=1|c=0) = (1/20)/(1/2) = 1/10 < 1/2 = p(x=1)` となる。主張はサンプルされ得る結果（結合確率が正）で破れ、その事象確率は両フリップ込みで `1/10` に達する。
2. **対照条件:** チャネル雑音が `0`（完全コピー）なら、正の確率を持つすべての結果で `p(x|c) ∈ {0,1} >= p(x) = 1/2` が成立する。不一致は有限のノイズに由来し、「同時分布からサンプル」という前提だけでは一般には成立しない可能性を示す。
3. **v2での無言の削除:** `arXiv:1807.03748v2` はこの文を本文から静かに削除した（TeXソースではコメントとして残存）。一方で最終下界 `I(x;c) >= log(N) - L_N^opt` 自体は真であり（Poole et al., `arXiv:1905.06922` eq. (15) が不要な近似なしで証明）、誤っていたのはv1の正当化文である。

![Verification plot](verification.svg)

## 判定（Verdict）

- **判定:** `counterexample-proven`（`formal_status: lean4-verified`）
- **誤りの命題:** 同時分布からサンプルされた `(x_{t+k}, c_t)` に対し `p(x_{t+k}|c_t) >= p(x_{t+k})` が点毎に成立する。
- **修正版の正の命題:** 一般の同時分布では `E[p(x|c)/p(x)] = 1` が期待値レベルで成立するのみで、点毎の不等式は偽。上記の反例では `p(x=1|c=0) = 1/10 < 1/2` が確率 `1/20 > 0` の事象で起こる（違反事象の合計確率 `1/10`）。v1の `>=` ステップにはこの根拠が使えず、最終下界の正当な証明は Poole et al. による。

## 再現と検証資料

- 再現スクリプト: [repro.py](repro.py)（Python 3 標準ライブラリのみ、`fractions.Fraction` の厳密計算で決定的）
- 実行出力: [output.txt](output.txt)（`p(x=1|c=0) = 1/10 < 1/2`、違反事象確率 `1/10`、完全コピーチャネルの対照）
- 実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
- **形式検証（Lean 4）:** [CPCInfoNCE.lean](../formal/lean/CPCInfoNCE.lean)
