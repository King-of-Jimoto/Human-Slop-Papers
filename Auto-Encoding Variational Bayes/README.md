# Auto-Encoding Variational Bayes

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**arXiv:1312.6114v1 のベルヌーイ・デコーダの式には、`y = exp(...)` が確率の範囲外になり得る点（`log(1-y)` が未定義になり得る）と、`-(1-x_i)log(1-y_i)` の符号反転により「対数尤度」が正になり得る点（x=0, y=1/4 で +0.2877 = log(4/3)）がある（後版で修正済）。**

[原論文](https://arxiv.org/abs/1312.6114) · [最新版 (v11)](https://arxiv.org/abs/1312.6114v11) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `High` | 後版で修正済 | `stdlib` | [Lean 4](../formal/lean/VAEBernoulliEq.lean) | `arXiv:1312.6114v1` |

> [!NOTE]
> **後版で修正済:** このケースは後続バージョンで修正または条件が補完されています（記録は対象版時点の検証です）。 関連リンク: [arXiv:1312.6114v11](https://arxiv.org/abs/1312.6114v11)
<!-- AUTO-CASE-META:END -->

VAE 論文（`arXiv:1312.6114v1`）のデコーダ例は次式を提示している（v4 まで同一）:

```
log p(x|z) = sum_i [ x_i log y_i - (1-x_i) · log(1-y_i) ]
where       y = exp(W2 tanh(W1 z + b1) + b2)
```

1. **ドメイン欠陥 (A):** `y = exp(...)` は非有界で、通常のパラメータ点（z=0.5, W1=1, b1=0, W2=1, b2=1）で `y = 4.315086 > 1`。ベルヌーイ確率ではなく `log(1-y)` は未定義（`math.log` は ValueError）。
2. **符号欠陥 (B):** 有効な `y ∈ (0,1)` でも `-` 符号が第2項を反転させる。x=0, y=1/4 では `-log(3/4) = +0.287682 > 0`、暗黙の「確率」は `exp(v1) = 4/3 > 1`。D=3 のベクトル例 x=(0,1,0), y=(1/2,3/4,1/2) では合計 `+log(3) = +1.098612`。
3. **上游修正:** arXiv v5 が `y = f_sigma(...)`（sigmoid）で A を、v6 が `+` 符号で B を修正し、v11 の Appendix C.1（Bernoulli MLP as decoder）に両修正が揃う。

![Verification plot](verification.svg)

<details>
<summary>判定の要約（Verdict・日本語）</summary>

- **判定:** `counterexample-proven`（`formal_status: lean4-verified`）
- **誤りの命題:** v1 のデコーダ例の式は「z から計算された確率を持つ多変量ベルヌーイの対数尤度」である。
- **修正版の正の命題:** sigmoid 出力と `+` 符号（v5/v6 以降、v11 App. C.1）は真の log-pmf であり、常に 0 以下になる。Lean 証明は順序論的抽象（`IsExpLike`: 広義単調増加かつ `e 0 = 1`、`IsLogLike`: 広義単調増加かつ `f 1 = 0`）で両欠陥を証明し、witness により非自明性も保証する。

</details>

## 再現と検証資料

- 再現スクリプト: [repro.py](repro.py)（Python 3 標準ライブラリのみ、決定的、全残差評価は `< 1e-12` で PASS 表示）
- 実行出力: [output.txt](output.txt)（`y = 4.315086 > 1`、`+0.287682`、`+1.098612`、制御条件は全て負）
- 実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
- **形式検証（Lean 4）:** [VAEBernoulliEq.lean](../formal/lean/VAEBernoulliEq.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** In arXiv:1312.6114v1's Bernoulli decoder example, log p(x|z) = sum\_i \[x\_i log y\_i - (1-x\_i) log(1-y\_i)\] with y = exp(W2 tanh(W1 z + b1) + b2) is the log-likelihood of a multivariate Bernoulli with probabilities computed from z.
- **修正・成立条件:** The v1 formula is doubly broken: y = exp(...) exceeds 1 at ordinary parameter points (log(1-y) undefined), and the '-' sign inverts the second term so the value can be positive (at x=0, y=1/4 it equals +log(4/3)&gt;0, an implied probability of 4/3). The corrected form y = sigmoid(...), x\_i log y\_i + (1-x\_i) log(1-y\_i) (arXiv v5/v6, Appendix C.1 of v11) is a genuine log-pmf, always non-positive.
- **数値確認:** At the ordinary parameter point z=0.5, W1=1, b1=0, W2=1, b2=1 the v1 decoder prints y=exp(pre)=4.315086&gt;1, so y is not a Bernoulli probability and log(1-y) raises ValueError; at x=0, y=1/4 the v1 formula gives -log(3/4)=+0.287682&gt;0 (implied pmf exp(v1)=4/3&gt;1) while the true log-pmf is log(3/4)=-0.287682; the D=3 vector example x=(0,1,0), y=(1/2,3/4,1/2) gives v1 total +log(3)=+1.098612 vs true log(3/16)=-1.673976.
- **対照条件:** The corrected equation of arXiv v6+ (sigmoid output y in (0,1), '+' sign) is verified on 40 (x,y) grid points plus the sigmoid value at the same pre-activation: log p(x|z) is strictly negative at both x=0 and x=1, and the exact algebraic identity v1-true=-2(1-x)log(1-y) holds to &lt;1e-12 everywhere on the grid.
- **データ整合性:** All tolerance asserts use exact thresholds (&lt;1e-12, printed as PASS (&lt; 1e-12)); the sign inversion v1=-true at x=0, the coincidence v1=true at x=1, and the identity v1-true=-2(1-x)log(1-y) are checked on 20 distinct y=k/21 values for x in {0,1}; version history verified by TeX diff: v1-v4 carry both defects, v5 fixes exp-&gt;sigmoid, v6 fixes the sign, v11 Appendix C.1 carries both fixes.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/VAEBernoulliEq.lean)
- **固定参照:** `arXiv:1312.6114v1`（[出典](https://arxiv.org/abs/1312.6114)）
- **上流・先行議論:** [arXiv:1312.6114v11](https://arxiv.org/abs/1312.6114v11)

</details>
<!-- AUTO-CASE-DETAILS:END -->
