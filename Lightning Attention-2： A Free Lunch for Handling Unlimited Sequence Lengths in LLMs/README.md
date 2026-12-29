# Lightning Attention-2: A Free Lunch for Handling Unlimited Sequence Lengths in LLMs

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Eq.(9) の `Λ = diag{1, ..., λ^{B−1}}` は Algorithm 1 の `diag{λ, ..., λ^B}` と食い違う可能性があり、印刷どおりでは順伝播出力が `[1, 3/2, 5/2, 9/4]` と Eq.(3) の `[1, 3/2, 7/4, 15/8]` からずれ（位置 3 で `5/2` vs `7/4`）、逆伝播 Eq.(16)/(18) の指数 `λ^{tB+r−s}` も `9/8` と第 1 行 `15/8` で一致しない可能性がある。**

[原論文](https://arxiv.org/abs/2401.04658) (arXiv:2401.04658v2, Eq.(7)-(9), Eq.(16)/(18)) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | **`Critical`** | 数理的性質 | `stdlib` | [Lean 4](../formal/lean/LightningAttention2.lean) | `arXiv:2401.04658v2, Eq.(7)-(9) and Eq.(16)/(18)` |
<!-- AUTO-CASE-META:END -->

`λ = 1/2, B = 2, n = 4, q = k = v = 1`（有理数の厳密計算）で検証する。

**(1) 順伝播 — Λ の 2 つの食い違う定義候補。** Eq.(3) の基準値は `o_t = Σ_{s≤t} λ^{t−s}` で `[1, 3/2, 7/4, 15/8]`。Eq.(7) のスカラー tiling（`o_{tB+r} = intra + λ^r · q · KV_{(t−1)B}`）はこれと一致する。一方、Eq.(9) はブロック間減衰を `Λ = diag{1, ..., λ^{B−1}}`（対角成分 `λ^{r−1}`）と印刷し、Algorithm 1 は `Λ = diag{λ, ..., λ^B}`（対角成分 `λ^r`）としており、同じ論文の中で対角成分が一致しない（`B = 2` の成分は `1/2` vs `1/4`）。印刷された Eq.(9) の Λ を Eq.(8) の分割に使うと出力は `[1, 3/2, 5/2, 9/4]` となり、位置 3 で `5/2 ≠ 7/4`。Algorithm 1 の Λ 側が Eq.(7)（ひいては Eq.(3)）と一致する。

**(2) 逆伝播 — 指数 `λ^{tB+r−s}` のずれ候補。** Eq.(16) の第 1 行自身は位置 1 の勾配を `dk_1 = Σ_{s=1}^{4} λ^{s−1} = 15/8` と与える（順伝播の `kv 3` に一致する幾何級数）。しかし第 2 行の印刷されたブロック内/ブロック間の分割は指数 `λ^{tB+r−s}` を使っており、`intra Σ_{s=1}^{2} λ^{B+1−s} = 3/4` と `λ^{B−1} · dKV_1 = (1/2)(1/2 + 1/4) = 3/8` の合計 `9/8` となり、**第 1 行の `15/8` と一致しない可能性がある**。整合する指数候補は `λ^{s−(t−1)B−r}` であり、Eq.(18)（`dV` 側）にも同様の指数表記がある。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/LightningAttention2.lean) — `λ^{B−1} ≠ λ^B`（2 つの Λ 定義の不一致）、Eq.(7) と Algorithm 1 の Λ が 4 位置すべてで Eq.(3) に一致すること（対照条件）、印刷 Λ での `5/2 ≠ 7/4` と `9/4 ≠ 15/8`、逆伝播の `9/8 ≠ 15/8` と `dk_1 = kv 3` を検証。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** Eq.(9) defines the inter-block decay matrix as Lambda = diag{1, ..., lambda^{B-1}} while Algorithm 1 uses Lambda = diag{lambda, ..., lambda^B}; and the backward passes Eq.(16)/(18) split the intra-block/inter-block gradient terms using the exponent lambda^{tB+r-s} on the decay factor.
- **修正・成立条件:** Only Algorithm 1's Lambda is consistent with the paper's own Eq.(7): with Eq.(9)'s printed Lambda the output becomes \[1, 3/2, 5/2, 9/4\] instead of \[1, 3/2, 7/4, 15/8\] (5/2 vs 7/4 at position 3). In Eq.(16)/(18) the exponent must be lambda^{s-(t-1)B-r}, not lambda^{tB+r-s}: the printed split yields dk\_1 = 9/8 while line 1 of Eq.(16) itself gives 15/8 = sum\_s lambda^{s-1}.
- **数値確認:** lambda=1/2, B=2, n=4, q=k=v=1 (exact Fractions): Eq.(3)/Eq.(7) give o = \[1, 3/2, 7/4, 15/8\]; the Eq.(8) split with Eq.(9)'s Lambda = diag{1,...,lambda^{B-1}} gives \[1, 3/2, 5/2, 9/4\], i.e. 5/2 vs 7/4 at position 3. Backward: Eq.(16) line 1 gives dk\_1 = 15/8, the printed line-2 split with exponent lambda^{tB+r-s} gives 3/4 + 3/8 = 9/8.
- **対照条件:** The same forward split with Algorithm 1's Lambda = diag{lambda,...,lambda^B} reproduces Eq.(3) exactly (\[1, 3/2, 7/4, 15/8\]), isolating the wrong Lambda exponent as the defect.
- **データ整合性:** Exact Fraction arithmetic; the two Lambda definitions printed in the paper (Eq.(9): diag{1,...,lambda^{B-1}} = 1/2 at entry B=2 vs Algorithm 1: lambda^B = 1/4) differ at every diagonal entry; Eq.(16) line 2 disagrees with the paper's own line 1 at the same position (9/8 vs 15/8).
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/LightningAttention2.lean)
- **固定参照:** `arXiv:2401.04658v2, Eq.(7)-(9) and Eq.(16)/(18)`（[出典](https://arxiv.org/abs/2401.04658)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
