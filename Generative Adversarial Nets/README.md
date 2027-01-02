# Generative Adversarial Nets

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Algorithm 1のノイズ事前分布「p_g(z)」は§3の定義（p_z(z)）と食い違う可能性がある。**

[原論文](https://arxiv.org/abs/1406.2661) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:1406.2661v1` |
<!-- AUTO-CASE-META:END -->

Goodfellow et al. (`arXiv:1406.2661v1`) Algorithm 1 は2箇所でノイズ標本を "noise prior $p_g(\mathbf{z})$" から引くと書く。

1. **数値・記号反例:** §3 は入力ノイズの事前分布を $p_{\mathbf{z}}(\mathbf{z})$、$p_g$ をデータ空間上の生成分布と定義し、§4 も $p_g$ を $\mathbf{z}\sim p_{\mathbf{z}}$ に対する $G(\mathbf{z})$ の分布と定義する。したがって Algorithm 1 の $p_g(\mathbf{z})$ は記号の誤りである。あわせて Table 1 は TFD で Stacked CAE 2110 と Adversarial nets 2057 の両方を太字にしているが、対数尤度は大きい方が良く、列最大は2110のみである。
2. **対照条件:** Eq. (1) は $\mathbb{E}_{\mathbf{z}\sim p_{\mathbf{z}}}$ と正しく書かれ、Table 1 の MNIST 列は最大値225のみが太字である。
3. **修正:** Algorithm 1 の2箇所は $p_{\mathbf{z}}(\mathbf{z})$。既報 errata は見つからなかった。

![Verification plot](verification.svg)

## 範囲と限界

印刷された数値・主張の内部不整合として記録し、実装や実験結果への影響は主張しない。不正の主張もしない。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Algorithm 1 of arXiv:1406.2661v1: sample noise samples from noise prior p\_g(z) (twice); Table 1 bolds Adversarial nets 2057 on TFD alongside the higher Stacked CAE 2110.
- **修正・成立条件:** The noise prior is p\_z(z) as defined in Section 3 and used in Eq. (1); p\_g is the distribution of G(z) over data space. On TFD the maximum in Table 1 is Stacked CAE 2110, so 2057 is not a column best. No author errata found. Formalization is out of scope because this is notation/table checking.
- **数値確認:** Algorithm 1 samples noise z from 'noise prior p\_g(z)' twice. Section 3 defines p\_z(z) as the prior on input noise and p\_g as the generator distribution over data x; Section 4 likewise defines p\_g as the distribution of G(z) for z\~p\_z. So p\_g(z) in Algorithm 1 is the wrong symbol (and, read literally, a density over data space evaluated at a noise vector). Table 1 also bolds both Stacked CAE 2110 and Adversarial nets 2057 on TFD although higher log-likelihood is better and only 2110 is the maximum.
- **対照条件:** Eq. (1) uses E\_{z\~p\_z} correctly, and the MNIST column of Table 1 bolds only the maximum (225).
- **データ整合性:** Symbol definitions cross-checked between Section 3, Eq. (1), Section 4 and Algorithm 1; Table 1 maxima recomputed per column.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:1406.2661v1`（[出典](https://arxiv.org/abs/1406.2661)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
