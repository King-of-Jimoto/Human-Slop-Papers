# LongRoPE: Extending LLM Context Window Beyond 2 Million Tokens

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**§3.1 の NTK-aware 補間の定式化 `λ = s^i` は本来の指数 `s^{2i/(d-2)}` と異なり急増し得るため、論文自身の探索空間上限 `1.25·s` とも桁違いにずれる可能性がある。**

[原論文](https://arxiv.org/abs/2402.13753) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `High` | 数理的性質 | `stdlib` | [Lean 4](../formal/lean/LongRoPE.lean) | `arXiv:2402.13753v1` |
<!-- AUTO-CASE-META:END -->

Ding et al. (`arXiv:2402.13753v1`) §3.1 は既存の RoPE 補間手法を統一表記 `n / (λ_i · β^i)`（`β = θ^{2/d}`, Eq. (2) では `λ(β)^i = λ · β^i`）の下で整理する際、NTK-aware 補間の次元別スケール倍率を `λ = s^i` と記述している。LLaMA2-7B 設定（`d=128, θ=10000, n=4096, s=8`）で検証すると次のずれが観察される。

1. **NTK 式 `λ = s^i` の指数爆発:**
   本来の NTK-aware 基底変更（`b' = b · s^{d/(d-2)}`）による次元 `i` のスケール倍率は `s^{2i/(d-2)} ∈ [1, s]` である。これに対し §3.1 の `λ = s^i` は `i=2` で既に `8^2 = 64` となり、さらに `i=63` では `8^{63} = 7.8464e+56` へ発散する。これは真の NTK-aware 値 `8.0` および論文自身の探索空間上限 `1.25·s = 10.0` を **約 `9.8 × 10^{55}` 倍** 超過し、回転角を `6.028e-58 rad` へ潰してしまう。
2. **対照条件（正しい NTK-aware 式 `s^{2i/(d-2)}`）:**
   正しい NTK-aware 倍率 `λ_i = s^{2i/(d-2)}` を用いると、全次元 `i=0..63` で倍率は `[1.0, 8.0]` に収まり（`1.25·s = 10.0` 以下）、`i=63, n=4096` の回転角も非退化な `0.059125 rad` を保つ。

![verification](verification.svg)

<details>
<summary>判定の要約（Verdict・日本語）</summary>

- **判定:** `counterexample-proven`（`formal_status: lean4-verified`）
- **誤りの命題:** NTK-aware RoPE スケーリングの次元別再スケール倍率は `λ = s^i`（§3.1）である。
- **修正版の正の命題:** NTK-aware 基底変更による次元 `i` の再スケール倍率は `s^i` ではなく `s^{2i/(d-2)} ∈ [1, s]` であり、任意の `s > 1, i ≥ 2` で `s^i` は真の上端 `s` を超過する。

</details>

## 再現と検証資料

- 再現スクリプト: [repro.py](repro.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [output.txt](output.txt)（`i=63` で `8^63 = 7.8464e+56` vs `8.0`、角度 `6.028e-58 rad` vs `0.059125 rad`）
- **形式検証（Lean 4）:** [LongRoPE.lean](../formal/lean/LongRoPE.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** NTK-aware RoPE scaling rescales dimension i by lambda = s^i (Sec. 3.1).
- **修正・成立条件:** NTK-aware base scaling b' = b \* s^(d/(d-2)) rescales dimension i by s^(2i/(d-2)) in \[1, s\] rather than s^i; for any s &gt; 1 and i &gt;= 2, s^i strictly exceeds the true upper endpoint s (and exceeds LongRoPE's own search cap 1.25\*s = 10 at s=8).
- **数値確認:** In Sec. 3.1 at LLaMA2-7B (d=128, n=4096, s=8), LongRoPE's claimed NTK-aware rescale factor lambda=s^i gives 8^2 = 64 already at i=2 and 8^63 = 7.8464e+56 at i=63, vs true NTK-aware s^(2i/(d-2)) = 8.0 and LongRoPE's own search cap 1.25\*s = 10.0 (9.808e+55x excess).
- **対照条件:** True NTK-aware base scaling b' = b \* s^(d/(d-2)) gives per-dimension factor s^(2i/(d-2)) in \[1.0, 8.0\] &lt;= 10.0 across all i in 0..63, yielding non-degenerate angle 0.059125 rad at i=63, n=4096 (vs 6.028e-58 rad under lambda=s^i).
- **データ整合性:** Exact ratio identity (s^i / s^(2i/(d-2))) == s^(i\*(d-4)/(d-2)) verified across all i in 0..63 to max relative error 0.00e+00, with exact boundary values 1.0 at i=0 and 8.0 at i=63.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/LongRoPE.lean)
- **固定参照:** `arXiv:2402.13753v1`（[出典](https://arxiv.org/abs/2402.13753)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
