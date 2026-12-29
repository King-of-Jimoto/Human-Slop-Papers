# Extending Context Window of Large Language Models via Position Interpolation

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Theorem 2.1（補間誤差上界）の証明は Appendix A の逆向き不等式 `c^x ≤ 1 + x ln c` に依存しており、LLaMA-7B 設定の中点 `s=0.5` で上界違反が生じる。**

[原論文](https://arxiv.org/abs/2306.15595) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `High` | 数理的性質 | `stdlib` | [Lean 4](../formal/lean/PositionInterpolation.lean) | `arXiv:2306.15595v2` |
<!-- AUTO-CASE-META:END -->

Chen et al. (`arXiv:2306.15595v2`) の Theorem 2.1 は、RoPE 注意スコア `a(s) = Re[Σ_j h_j e^{i s θ_j}]`（`θ_j = c^{-2j/d}`）の区間 `[s_1, s_2]` における線形補間誤差を `|a(s) - a_linear(s)| ≤ d · max_j |h_j| · (s - s_1)(s_2 - s) / (8 ln c)` と評価する。

1. **Appendix A の逆向き不等式:**
   証明中で `x < 0, c > 1` に対し `c^x ≤ 1 + x ln c`（具体的には `c^{-4/d} ≤ 1 - (4/d) ln c`）と置いているが、指数関数の凸性 `e^u ≥ 1 + u`（`u ≠ 0` で厳密不等式）により、実際には逆の `c^x > 1 + x ln c` が成り立つ。`d=128, c=10000` では `c^{-4/d} = 0.749894 > 0.712177 = 1 - (4/d) ln c` となり、`1/(1 - c^{-4/d}) = 3.9983 > 3.4744 = d/(4 ln c)` へと逆転する。
2. **中点 `s=0.5` での反例（実現可能な実ベクトル `q, k ∈ R^{128}`）:**
   `h_j = e^{-i s θ_j}`（`max_j |h_j| = 1`、実クエリ・キー `q, k` から構成可能）を `s_1 = 0, s_2 = 1, s = 0.5` に取ると、LLaMA-7B 設定（`d=128, c=10000`）で真の誤差 `|a(0.5) - a_linear(0.5)| = 0.493875665` が論文の上界 `0.434294482` を **1.1372 倍** 上回る。違反は `d = 32`（1.657 倍）、`64`（1.298 倍）、`128`（1.137 倍）、`256`（1.062 倍）すべてで発生する。
3. **対照条件（修正された上界）:**
   偽の線形近似を行わず等比級数の分母 `1 - c^{-4/d}` をそのまま残した `max_j |h_j| · (s - s_1)(s_2 - s) / (2(1 - c^{-4/d}))` は、`d=128` で `0.499788508 ≥ 0.493875665` を満たし、全次元 `d` で成立する。

![verification](verification.svg)

<details>
<summary>判定の要約（Verdict・日本語）</summary>

- **判定:** `counterexample-proven`（`formal_status: lean4-verified`）
- **誤りの命題:** `x < 0, c > 1` で `c^x ≤ 1 + x ln c` が成り立ち、Theorem 2.1 の上界 `d · max_j |h_j| · (s-s_1)(s_2-s)/(8 ln c)` が全ての補間点で成立する。
- **修正版の正の命題:** すべての `x ≠ 0, c > 1` で `c^x > 1 + x ln c` であり、幾何級数和の分母を保った上界 `max_j |h_j| · (s-s_1)(s_2-s)/(2(1 - c^{-4/d}))` が正しく成り立つ。

</details>

## 再現と検証資料

- 再現スクリプト: [repro.py](repro.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [output.txt](output.txt)（`LHS=0.493875665 > RHS=0.434294482`、`corrected_RHS=0.499788508`）
- **形式検証（Lean 4）:** [PositionInterpolation.lean](../formal/lean/PositionInterpolation.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** For x &lt; 0 and c &gt; 1, c^x &lt;= 1 + x\*ln(c) (Appendix A), yielding the Theorem 2.1 interpolation error bound |a(s) - a\_linear(s)| &lt;= d \* max\_j|h\_j| \* (s-s1)\*(s2-s) / (8 \* ln c).
- **修正・成立条件:** By convexity of exp, c^x &gt; 1 + x\*ln(c) for all x != 0 and c &gt; 1 (at d=128, c=10000: 10000^(-4/d)=0.749894 &gt; 0.712177); keeping the exact geometric sum denominator 1 - c^(-4/d) yields the valid bound max\_j|h\_j| \* (s-s1)\*(s2-s) / (2 \* (1 - c^(-4/d))).
- **数値確認:** At LLaMA-7B setting (d=128, c=10000) and midpoint s=0.5 between s1=0, s2=1 with max|h\_j|=1, true interpolation error |a(0.5)-a\_linear(0.5)| = 0.493875665 exceeds Theorem 2.1 claimed bound d\*max|h|\*(s-s1)\*(s2-s)/(8\*ln c) = 0.434294482 (1.1372x). Violations hold across d=32 (1.657x), 64 (1.298x), 128 (1.137x), and 256 (1.062x).
- **対照条件:** Replacing the reversed Appendix A approximation with the exact un-approximated geometric sum bound (s-s1)\*(s2-s)/(2\*(1-c^(-4/d))) gives 0.499788508 &gt;= 0.493875665 at d=128 and holds across all d in {32,64,128,256}.
- **データ整合性:** Closed-form sum\_j(1-cos(theta\_j/2)) matches a(0.5)-a\_linear(0.5) to 2.11e-15, and explicit real query/key vectors q, k in R^128 reproduce all RoPE scores at s=0, 0.5, 1 to 7.11e-15.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/PositionInterpolation.lean)
- **固定参照:** `arXiv:2306.15595v2`（[出典](https://arxiv.org/abs/2306.15595)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
