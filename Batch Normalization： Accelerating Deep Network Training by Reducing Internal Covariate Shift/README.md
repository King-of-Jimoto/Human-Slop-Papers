# Batch Normalization: Accelerating Deep Network Training by Reducing Internal Covariate Shift

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Algorithm 1 が分母に `ε > 0` を加えるため、§3.1 の `γ = √Var[x], β = E[x]` では恒等写像を復元できない。**

[原論文](https://arxiv.org/abs/1502.03167) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `Low` | 数理的性質 | `stdlib` | [Lean 4](../formal/lean/BatchNormIdentity.lean) | `arXiv:1502.03167v3` |
<!-- AUTO-CASE-META:END -->

Ioffe & Szegedy (`arXiv:1502.03167v3`) の §3.1 は、学習可能パラメータを `γ^(k) = √Var[x^(k)]`、`β^(k) = E[x^(k)]` と設定すれば元の活性化を復元できる（恒等変換を表現できる）と述べている。しかし実際の Algorithm 1（3-4行目）は安定化定数 `ε > 0`（通常 `10^{-5}`）を含む `x̂_i = (x_i - μ_B) / √(σ_B^2 + ε)` を計算する。

1. **微小分散バッチ（Case A, `x = [-1.5e-4, -0.5e-4, 0.5e-4, 1.5e-4]`, `Var = 1.25×10^{-8}`, `ε = 10^{-5}`）:**
   論文通りの `γ = √Var = 1.118034×10^{-4}`, `β = 0` を代入すると、出力は `y_i = μ + √(Var/(Var+ε)) (x_i - μ) = 0.035333 x_i` となり、信号の `96.4667%` が減衰する（`max |y - x| = 1.447000×10^{-4}`）。正規化後の分散 `(1/m)∑ x̂_i^2` も `1` ではなく有理数値 `1/801 = 1.248439×10^{-3}` に留まる。
2. **分散スイープ:**
   `Var ≤ ε` の領域ではゲイン `√(Var/(Var+ε))` が `1/√2 = 0.707107` 以下となり、`Var = 10^{-10}` では `99.68%` が失われる。
3. **対照条件（正しい恒等パラメータ・高分散極限）:**
   同じ Case A で `γ = √(Var[x] + ε) = 3.164253×10^{-3}` を用いると誤差 `< 1e-12` で完全な恒等写像 `y = x` が復元される。また `Var = 1.25 ≫ ε`（Case C）ではゲイン `0.999996` となり近似的に恒等写像へ近づく。

![verification](verification.svg)

<details>
<summary>判定の要約（Verdict・日本語）</summary>

- **判定:** `counterexample-proven`（`formal_status: lean4-verified`）
- **誤りの命題:** Algorithm 1（`ε > 0`）の下で `γ = √Var[x]`, `β = E[x]` と置けば元の活性化 `y = x` を復元できる。
- **修正版の正の命題:** `Var > 0` かつ `ε > 0` では `γ = √Var[x]` は必ず非定数バッチを減衰させ、厳密な恒等変換の復元には `γ = √(Var[x] + ε)`, `β = E[x]` が必要十分である。

</details>

## 再現と検証資料

- 再現スクリプト: [repro.py](repro.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [output.txt](output.txt)
- **形式検証（Lean 4）:** [BatchNormIdentity.lean](../formal/lean/BatchNormIdentity.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** Under Algorithm 1 with numerical-stability constant eps &gt; 0, setting gamma^(k) = sqrt(Var\[x^(k)\]) and beta^(k) = E\[x^(k)\] (Sec. 3.1) recovers the original activations y = x and yields unit normalized variance.
- **修正・成立条件:** Because Algorithm 1 normalizes by sqrt(Var\[x\] + eps), setting gamma = sqrt(Var\[x\]) attenuates non-constant activations by sqrt(Var/(Var+eps)) &lt; 1; exact identity y = x holds if and only if gamma = sqrt(Var\[x\] + eps).
- **数値確認:** With eps=1e-5 in Algorithm 1 and Case A \[-1.5e-4, -0.5e-4, 0.5e-4, 1.5e-4\] (Var=1.25e-8), setting the paper's gamma=sqrt(Var)=1.118034e-4 and beta=0 yields gain sqrt(Var/(Var+eps))=0.035333 (96.4667% relative attenuation, max |y-x|=1.447000e-4) and normalized variance (1/m) sum xhat^2 = 1.248439e-3 (claimed 1.0).
- **対照条件:** Setting gamma=sqrt(Var+eps)=3.164253e-3 on the identical Case A batch recovers exact identity (max |y-x| &lt; 1e-12); in Case C (Var=1.25 &gt;&gt; eps=1e-5), the paper's formula has gain 0.999996.
- **データ整合性:** Exact rational check on Case A verifies mu=0, Var=1/80000000, and Var/(Var+eps)=1/801 &lt; 1 identically.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/BatchNormIdentity.lean)
- **固定参照:** `arXiv:1502.03167v3`（[出典](https://arxiv.org/abs/1502.03167)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
