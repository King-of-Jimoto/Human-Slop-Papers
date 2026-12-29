# Stay on topic with Classifier-Free Guidance（CFG）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**連続出力用のCFG恒等式をトークン列に拡張したEq.(6)は、逐次正規化定数が前置に依存するため成り立たない。**

[原論文](https://arxiv.org/abs/2306.17806) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `High` | 数理的性質 | `stdlib` | [Lean 4](../formal/lean/LLMCFG.lean) | `arXiv:2306.17806v1; Sec.2.2 Eq.(6)` |
<!-- AUTO-CASE-META:END -->

論文のSec.2.2 Eq.(6)は、言語モデルへのCFG適用においてサンプリング確率が系列レベルのティルト

`P^(w|c) ∝ p(w|c)^γ / p(w)^(γ-1)`

に比例すると主張する。しかし自己回帰デコーディングでは各ステップで

`r_i(v) = p(v|w_{<i}, c)^γ / p(v|w_{<i})^(γ-1)`

を正規化して使うため、分母 `Z_i(w_{<i})` が**前置に依存**する。比例定数は系列ごとに `1/∏_i Z_i(prefix_i)` となり、単一の定数にはならない。

`γ=2` の2トークン二元モデル（完全な有理数演算）では、`P^(w|c)/tilt(w)` は `aa, ab` で `225/2482`、`ba, bb` で `25/34` の2値をとり、**8.11倍（=73/9、前置'a'の正規化定数そのもの）の乖離**が生じる。さらに別のモデルでは Eq.(6) は `bb > ab` と順位付けするのに、実際のサンプリングは `ab（0.490）> bb（0.2996）` となり**順位が反転**する。

対照的に `γ=0` と `γ=1` では全ステップで `Z_i = 1` となり、恒等式は厳密に成立する（誤差0）。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/LLMCFG.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** For token sequences, autoregressive CFG sampling satisfies P^(w|c) proportional to p(w|c)^gamma / p(w)^(gamma-1) (Eq. 6), because the per-step normalisation can be absorbed into one sequence-level constant.
- **修正・成立条件:** The per-step renormaliser Z\_i depends on the prefix w\_{&lt;i}, so the constant of proportionality is sequence-dependent: at gamma=2 it spans 8.11x across sequences and even reverses the ranking of ab vs bb. The identity is exact only at the endpoints gamma=0 and gamma=1.
- **数値確認:** At gamma=2 the sampled-to-tilt ratio takes two distinct exact values 225/2482 and 25/34 (spread 73/9 = 8.11x), so no single proportionality constant exists; Eq.(6) understates P^(ba)/P^(aa) by 8.11x.
- **対照条件:** At gamma=0 and gamma=1 every per-step renormaliser Z\_i equals 1 and the identity is exact (max |cfg - tilt| = 0 in exact rational arithmetic) for both counterexample models.
- **データ整合性:** All probabilities are exact rationals; asserted identities include ratio(aa)=225/2482, ratio(ba)=25/34, tilt(bb)=81/28 &gt; tilt(ab)=7/12 while cfg(ab)=49/100 &gt; cfg(bb)=2187/7300.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/LLMCFG.lean)
- **固定参照:** `arXiv:2306.17806v1; Sec.2.2 Eq.(6)`（[出典](https://arxiv.org/abs/2306.17806)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
