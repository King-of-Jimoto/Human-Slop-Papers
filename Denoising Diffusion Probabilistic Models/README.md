# Denoising Diffusion Probabilistic Models

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**§4.4 の補間式 `xbar_t = (1-lambda) x_0 + lambda x'_0` は添字が誤りで、正しくは潜在変数同士の `x_t, x'_t` の補間である可能性がある。**

[原論文](https://arxiv.org/abs/2006.11239) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `Medium` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:2006.11239v2` |
<!-- AUTO-CASE-META:END -->

Ho et al. (`arXiv:2006.11239v2`) §4.4 は潜在変数を `x_t, x'_t` と置いたうえで、補間した潜在変数を

`xbar_t = (1-lambda) x_0 + lambda x'_0`

と書く。これは時刻 `t` にも、`q` で加えたノイズにも依存しない画素空間補間になっている。

1. **数値反例:** §4 の設定（`T=1000`、beta は 1e-4 から 0.02 への線形）では `abar_500 = 0.07858724`、`abar_1000 = 4.04e-5`。真の潜在変数は `t=1000` で元画像を係数 `sqrt(abar_1000) = 0.00635` でしか含まないが、印刷式では係数が 1 のまま（約157倍）。Appendix D の「1000ステップ後には元情報が失われる」という説明とも矛盾する。
2. **分散の不一致:** §4.4 の実験条件 `t=500, lambda=0.5`、1座標で `x_0=1, x'_0=-1` とすると印刷式は決定的に 0 だが、潜在補間（同じノイズを固定）では分散 `1-abar_500 = 0.9214` になる。
3. **対照条件:** `t=0` では `abar_0 = 1` で両式は一致する。周辺文・Fig. 8・Appendix D はいずれも「ノイズを加えた潜在変数の補間」を意図しており、修正後の添字と一致する。

![Verification plot](verification.svg)

## 範囲と限界

式のタイプミス指摘であり、実装や実験結果への影響は主張しない。既報・errata は検索で見つからなかった。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** In arXiv:2006.11239v2 Section 4.4, the linearly interpolated latent is xbar\_t = (1-lambda) x\_0 + lambda x'\_0.
- **修正・成立条件:** The interpolated latent is xbar\_t = (1-lambda) x\_t + lambda x'\_t, interpolating the noised latents defined in the same paragraph. Formalization is out of scope: this is an index typo checkable by schedule arithmetic.
- **数値確認:** Section 4.4 defines the interpolated latent as xbar\_t = (1-lambda) x\_0 + lambda x'\_0, which does not depend on t or on the noise added by q. With the Section 4 schedule (T=1000, beta 1e-4 to 0.02), abar\_500 = 0.07858724 and abar\_1000 = 4.04e-5, so a true latent at t=1000 carries the source image with coefficient sqrt(abar\_1000) = 0.00635, while the printed formula keeps coefficient 1 (about 157x larger). At t=500, lambda=0.5, x\_0=1, x'\_0=-1, the printed formula gives 0 deterministically, while latent interpolation has variance 1-abar\_500 = 0.9214 (shared noise).
- **対照条件:** At t=0, abar\_0 = 1 and both formulas coincide. The surrounding text, Figure 8, and Appendix D all describe interpolating noised latents, matching the corrected indices.
- **データ整合性:** Stdlib recomputation of abar\_t from the printed linear beta schedule; endpoint conventions shift abar\_500 only in the third decimal and do not affect the conclusion.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:2006.11239v2`（[出典](https://arxiv.org/abs/2006.11239)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
