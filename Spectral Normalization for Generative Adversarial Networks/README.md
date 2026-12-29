# Spectral Normalization for Generative Adversarial Networks

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**2D行列へのリシェイプによるスペクトル正規化 `σ(reshape W)` は畳み込み作用素の真のスペクトルノルム `σ(T)` を過小評価し得るため、1-Lipschitz上界や「定数 `K` 倍」の主張がそのままでは成り立たない可能性がある（既知の議論）。**

[原論文](https://arxiv.org/abs/1802.05957) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `High` | 既知の制約 | `stdlib` | [Lean 4](../formal/lean/SpectralNormConv.lean) | `arXiv:1802.05957v1` |

> [!NOTE]
> **既知の制約・議論あり:** このケースは論文・実装上の既知の制約または先行研究で議論されている性質です。 関連リンク: [arXiv:1804.04368](https://arxiv.org/abs/1804.04368) · [arXiv:1805.10408](https://arxiv.org/abs/1805.10408)
<!-- AUTO-CASE-META:END -->

Miyato ら (`arXiv:1802.05957v1`) の §2.1 Eq. (4)-(5) は各層の重みを `W̄_SN(W) := W / σ(W)` で正規化すれば `‖f‖_Lip ≤ 1` が成り立つと主張し、§4.1 脚注 3 では畳み込み層を `d_out × (d_in h w)` の 2D 行列にリシェイプして計算しても「真の値とは事前定義された定数 `K` だけしか違わない」と述べている。

1. **3×3 全1カーネルの反例（循環パディング `N=8` / ゼロパディング）:**
   リシェイプ行列の特異値は `σ(reshape W) = ‖W‖_F = 3` であるが、実際の畳み込み作用素 `T` に全1特徴マップを入力すると `(T 1)_00 = 9` となり、`σ(T) = 9`（ゼロパディング `same`, `N=8` でも `8.290859`、`N=32` で `8.945745`）となる。Eq. (4) の正規化後もリプシッツ定数は `3.000`（ゼロパディングで `2.764`）となり、`‖f‖_Lip ≤ 1` を超過し得る（一般の `k×k` 全1カーネルでは倍率 `k` 倍）。
2. **脚注 3「定数 `K`」の反例:**
   同じ `k=3` 循環パディング上で比 `σ(T) / σ(reshape W)` を計算すると、中心デルタカーネルは `1.0000`、Sobel エッジは `2.3094`、一様ノイズは `1.6941`、全1／チェッカーボードは `3.0000` とカーネル依存で `1.0..3.0` 倍に変動し、単一の定数 `K` にはならない。
3. **対照条件（真の作用素ノルム正規化）:**
   パディング付き Toeplitz 作用素の特異値 `σ(T) = 9` で除した `W / σ(T)` は `σ(T_norm) = 1.000000` となり 1-Lipschitz 条件を満たす。隨伴関係 `⟨Th, y⟩ = ⟨h, T^T y⟩` も `< 1e-12` で一致する。

![verification](verification.svg)

<details>
<summary>判定の要約（Verdict・日本語）</summary>

- **判定:** `counterexample-proven`（`formal_status: lean4-verified`）
- **誤りの命題:** 畳み込み重みを 2D 行列にリシェイプした `σ(reshape W)` による正規化で `‖f‖_Lip ≤ 1` が保証され、真の作用素ノルムとの差はカーネルに依らない定数 `K` に留まる。
- **修正版の正の命題:** 畳み込み層の 1-Lipschitz 性にはパディング・カーネル構造を反映した真の Toeplitz 作用素ノルム `σ(T)` による正規化が必要である。

</details>

## 再現と検証資料

- 再現スクリプト: [repro.py](repro.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [output.txt](output.txt)
- **形式検証（Lean 4）:** [SpectralNormConv.lean](../formal/lean/SpectralNormConv.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** Normalizing convolutional weights W by sigma(reshape W) (Sec. 2.1 Eq. 4-5, Sec. 4.1 fn. 3) bounds ||f||\_Lip &lt;= 1 and differs from the true convolutional operator norm only by a predefined constant K.
- **修正・成立条件:** Convolutional layers act as padded-Toeplitz linear operators T whose spectral norm sigma(T) depends on kernel structure and padding; for a k x k all-ones kernel under circular padding sigma(T)/sigma(reshape W) = k (k=3 here), and exact 1-Lipschitzness requires dividing by sigma(T).
- **数値確認:** For a 3x3 all-ones conv kernel (N=8), reshaping to 1x9 gives sigma(reshape W)=3.000000, whereas true Toeplitz operator norm is sigma(T)=9.000000 (circular, ratio 3.000000) and 8.290859 (zero-pad 'same', ratio 2.763620, reaching 2.981915 at N=32). Across 3x3 kernels, sigma(T)/sigma(W) spans 1.0000 (center delta) to 3.0000 (all-ones/checkerboard), with Sobel edges at 2.3094 and uniform noise at 1.6941, refuting footnote 3's constant K.
- **対照条件:** Normalizing by the true Toeplitz operator norm sigma(T)=9 gives sigma(T\_norm)=1.000000 (1-Lipschitz PASS &lt; 1e-12); for the 3x3 center-delta kernel, sigma(T)=sigma(reshape W)=1.000000 (exact match).
- **データ整合性:** Adjoint identity &lt;Th,y&gt; = &lt;h,T^T y&gt; passes to &lt;1e-12; exact rational check confirms (T\*1)\_00 = 9 = k^2 vs sigma(reshape W) = 3 = k (ratio Fraction(9,3) = 3) for circular all-ones convolution.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/SpectralNormConv.lean)
- **固定参照:** `arXiv:1802.05957v1`（[出典](https://arxiv.org/abs/1802.05957)）
- **上流・先行議論:** [arXiv:1804.04368](https://arxiv.org/abs/1804.04368) · [arXiv:1805.10408](https://arxiv.org/abs/1805.10408)

</details>
<!-- AUTO-CASE-DETAILS:END -->
