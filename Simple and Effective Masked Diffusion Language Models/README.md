# Simple and Effective Masked Diffusion Language Models

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**MDLM v1 の §6 CTMC レート行列 `R_t = α'_t (1 m^T - I)` は非対角要素が負で正規化因子 `1/α_t` も欠落しており、Eq. (2) の順過程と一致しない。**

[原論文](https://arxiv.org/abs/2406.07524) · [v2修正版](https://arxiv.org/abs/2406.07524v2) · [一覧](../README.md)

Sahoo ら (`arXiv:2406.07524v1`) の §6 は、順過程 `q(z_t | x) = Cat(α_t x + (1 - α_t) m)` が CTMC と整合し、実効レート行列 `R_t = α'_t (1 m^T - I)` に対応すると述べる。しかし単調減少スケジュール（例: `α(t) = 1 - t`, `α'(t) = -1`）では以下のずれが生じ得る。

1. **負の遷移レートとハザードの欠落:**
   `R_t = α'_t (1 m^T - I)` の token→mask 成分は `α'_t = -1 < 0`（対角成分 `-α'_t = +1 > 0`）であり、CTMC 生成作用素の符号条件を満たさない。実際に Euler 積分すると `t=0.5` で `P(masked) = -0.648701` となる。符号を反転してハザード `-α'_t = 1` として積分しても `P(masked at t) = 1 - e^{-t}` となり、`t=0.5` で `0.393469`（真値 `0.500000`）、`t=0.9` で `0.5934`（真値 `0.9000`、誤差 `0.3066`）と大きく乖離する。
2. **対照条件（v2 での修正行列 `(α'_t / α_t)(I - 1 m^T)` と離散 Eq. (2) 連鎖）:**
   Eq. (2) の遷移確率 `α_t / α_s` から導かれる正しい CTMC 生成作用素は `R_t = (α'_t / α_t)(I - 1 m^T)`（token→mask ハザード `-α'_t / α_t = 1/(1-t) ≥ 0`、`R_v1 = -α_t R_v2`）であり、v2 で修正された。Euler 積分（`M=10000`）で `0.500013`、離散 Eq. (2) 連鎖で厳密に `0.500000`（`PASS < 1e-12`）を再現する。

![verification](verification.svg)

## 判定（Verdict）

- **判定:** `counterexample-proven`（`formal_status: lean4-verified`）
- **誤りの命題:** `q(z_t|x) = Cat(α_t x + (1-α_t) m)` の CTMC レート行列は `R_t = α'_t (1 m^T - I)` で与えられる（v1 §6）。
- **修正版の正の命題:** 正しい CTMC 生成作用素は `R_t = (α'_t / α_t)(I - 1 m^T)`（ハザード `-α'_t / α_t`）であり、v1 の行列は `-α_t` 倍だけ符号と大きさが異なる。

## 再現と検証資料

- 再現スクリプト: [repro.py](repro.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [output.txt](output.txt)
- **形式検証（Lean 4）:** [MDLMRateMatrix.lean](../formal/lean/MDLMRateMatrix.lean)
