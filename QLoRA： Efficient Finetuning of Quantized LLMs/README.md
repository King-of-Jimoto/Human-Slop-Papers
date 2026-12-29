# QLoRA: Efficient Finetuning of Quantized LLMs

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**§3 の NF4 定義式は `i=0` で `Q_X(0) = -∞` となり、さらに印刷された NF4 表では等占有ビン性（6.20 倍差）と情報理論的（MSE）最適性も成り立たない。**

[原論文](https://arxiv.org/abs/2305.14314) · [QLoRA Issue #94](https://github.com/artidoro/qlora/issues/94) · [Yoshida (2023)](https://arxiv.org/abs/2306.06965) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `High` | 既知の制約 | `stdlib` | [Lean 4](../formal/lean/QLoRANF4.lean) | `arXiv:2305.14314v1` |

> [!NOTE]
> **既知の制約・議論あり:** このケースは論文・実装上の既知の制約または先行研究で議論されている性質です。 関連リンク: [qlora Issue #94](https://github.com/artidoro/qlora/issues/94) · [arXiv:2306.06965](https://arxiv.org/abs/2306.06965)
<!-- AUTO-CASE-META:END -->

QLoRA (`arXiv:2305.14314v1`) §3 は 4-bit NormalFloat (NF4) を `q_i = 0.5*(Q_X(i/(2^k+1)) + Q_X((i+1)/(2^k+1)))`（`2^k+1 = 17`）と記した上で（厳密な 0 を確保するために Eq. (4) 直後で負側 7 点・正側 8 点に分ける非対称構成を明記している）、標準正規重み `N(0,1)` に対して各量子化ビンの期待占有数が均等であり「情報理論的に最適（information theoretically optimal）」であると主張する。しかし次の 3 点が確認される。

1. **定義式の境界発散（`Q_X(0) = -∞`）:**
   Eq. (4) の定義式を `i=0` にそのまま適用すると `q_0 = 0.5*(Q_X(0) + Q_X(1/17)) = -∞` となり、有限の量子化代表値を与えない。なお Appendix E の非対称な NF4 表自体は、論文が Eq. (4) 直後で明記した非対称構成（`bitsandbytes` `create_normal_map(offset=0.9677083)`：負側 7 点・0・正側 8 点を分位点サンプルし `ppf(0.9677083) = 1.848131` で正規化）と最大誤差 `1.08e-07` で一致する。
2. **均等ビン占有とのずれ:**
   印刷された NF4 の最近傍量子化境界で `N(0,1)` の確率質量を積分すると、最小ビン `0.03199`（bin 8）から最大ビン `0.19819`（bin 0）まで **6.20 倍** の偏りがあり、均等占有 `1/16 = 0.06250` にはならない。
3. **MSE 最適性の反証（対照条件: Lloyd-Max）:**
   16 レベル正規分布の最小二乗誤差（MSE）最適量子化器である Lloyd-Max（各ビン重心 `E[X | bin_j]` を満たす）の期待二乗誤差は `D = 0.009501` である。これに対し `[-1, 1]` 正規化 NF4 は `D = 0.152426`、非正規化スケーリング済み `NF4 * ppf(0.9677083)` でも `D = 0.023829`（Lloyd-Max より 2.51 倍、**MSE 150.8%（約 151%）増**；逆に Lloyd-Max は scaled NF4 より **60.1% 低い**）となる。

![verification](verification.svg)

<details>
<summary>判定の要約（Verdict・日本語）</summary>

- **判定:** `counterexample-proven`（`formal_status: lean4-verified`）
- **誤りの命題:** §3 の NF4 定義式は全 `i` で有限代表値を定め、NF4 は `N(0,1)` において各量子化ビンが均等占有となり情報理論的（MSE）に最適である。
- **修正版の正の命題:** 定義式は `i=0` で `Q_X(0) = -∞` となり（実際の表は Eq. 4 直後で明記された非対称構成 `offset=0.9677083` に対応）、印刷された NF4 は最近傍ボロノイ占有を均等化せず（6.20 倍差）、MSE 最適には各ビンの条件付き期待値を代表点とする Lloyd-Max 量子化が必要である（scaled NF4 の MSE は Lloyd-Max より約 151% 高く、Lloyd-Max は 60.1% 低い）。

</details>

## 再現と検証資料

- 再現スクリプト: [repro.py](repro.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [output.txt](output.txt)（`q_0 = -inf`、`6.20x` ビン占有比、`D_NF4 = 0.152426` / `0.023829` 対 `D_LloydMax = 0.009501`）
- **形式検証（Lean 4）:** [QLoRANF4.lean](../formal/lean/QLoRANF4.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** Eq. (4) defines a finite NF4 codebook at every index, NF4 yields equal expected bin occupancy under N(0,1), and NF4 is information-theoretically MSE-optimal for zero-centered normally distributed weights.
- **修正・成立条件:** Eq. (4) yields Q\_X(0) = -inf at i=0 (while the asymmetric printed table matches the paper's explicit asymmetric construction after Eq. 4 via offset=0.9677083). Nearest-value Voronoi occupancy of NF4 is unequal (6.20x imbalance), and scaled NF4 incurs \~151% (150.8%) higher MSE than centroid-satisfying 16-level Gaussian Lloyd-Max quantization (Lloyd-Max MSE is 60.1% lower).
- **数値確認:** Paper Eq. (4) q\_i=0.5\*(Q(i/17)+Q((i+1)/17)) gives q\_0=-inf at i=0. Nearest-value bin occupancy of printed NF4 under N(0,1) spans 0.03199..0.19819 (6.20x ratio vs 1/16=0.0625). MSE under N(0,1) is 0.152426 (\[-1,1\] NF4) and 0.023829 (NF4 \* ppf(0.9677083)) vs Lloyd-Max 0.009501 (scaled NF4 MSE is 150.8% higher than Lloyd-Max).
- **対照条件:** 16-level Gaussian Lloyd-Max quantizer (exact centroid condition, max centroid residual 2.31e-14) achieves D=0.009501 (60.1% lower MSE than scaled NF4, equivalently scaled NF4 is 150.8% higher; and 93.8% lower than \[-1,1\] NF4).
- **データ整合性:** bitsandbytes create\_normal\_map(offset=0.9677083) following the paper's explicit asymmetric zero-preserving construction reproduces all 16 printed NF4 values to max abs err 1.08e-07; bin masses sum to 1.000000000000.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/QLoRANF4.lean)
- **固定参照:** `arXiv:2305.14314v1`（[出典](https://arxiv.org/abs/2305.14314)）
- **上流・先行議論:** [qlora Issue #94](https://github.com/artidoro/qlora/issues/94) · [arXiv:2306.06965](https://arxiv.org/abs/2306.06965)

</details>
<!-- AUTO-CASE-DETAILS:END -->
