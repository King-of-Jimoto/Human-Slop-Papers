# On the difficulty of training Recurrent Neural Networks

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**同じ勾配が分割方法によって全消失する。**

[実装の境界条件の参照元](https://arxiv.org/abs/1211.5063) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数値計算 (`numerics`) | `High` | 既報・関連Issueあり | `torch-cpu` | [Lean 4](../formal/lean/GradientClipping.lean) · [Z3](../formal/z3/verify_all.py) | `torch==2.15.0+cu132` |

> [!NOTE]
> **既報・関連 Issue あり:** このケースは上流リポジトリや先行議論で関連報告が確認されている既知の項目です。 関連リンク: [pytorch Issue #169237](https://github.com/pytorch/pytorch/issues/169237) · [pytorch Issue #193006](https://github.com/pytorch/pytorch/issues/193006)
<!-- AUTO-CASE-META:END -->

論文で扱われるノルムクリッピングのPyTorch実装例。全要素が15.96875の4096²個のFP16勾配を、1枚または4枚に分けて全体に1回だけしきい値1を適用する。正確なノルム65408はFP16の範囲内。

CPU 8スレッドの記録では1枚だとノルムが無限大になり更新がゼロ、4枚だと非ゼロ。総和の順序やカーネルに依存する。別形状・スレッド数の対照も添付した。[数値精度の注意点](https://docs.pytorch.org/docs/stable/notes/numerical_accuracy.html)

## 検証資料

[matrix.py](matrix.py) · [matrix.json](matrix.json) · [half.py](half.py) · [half.json](half.json) · [threads.py](threads.py) · [threads.json](threads.json)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

## Gradient Clipping と中間値のオーバーフロー

[別の検算](verify.py)では同じ値を512個持つ勾配と、値が1の勾配をまとめてクリップする。FP32で各値が10¹⁸なら真のノルムは約2.26 × 10¹⁹で表現可能だが、二乗和は約5.12 × 10³⁸となりFP32の最大値を超える。この実行では報告ノルムが無限大となり、小さな勾配も同時に消えた。

[全出力](result.json)にはFP32、BF16、FP64とforeachの両設定を含めた。これは極端に大きい入力を使った別の例。先のFP16分割例でどの中間演算があふれたかを特定するものではない。

![Verification plot](verification.svg)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数値境界の挙動候補（`numeric-boundary-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** A gradient whose exact L2 norm fits in FP16 cannot overflow intermediate sum-of-squares.
- **修正・成立条件:** Max-abs rescaling keeps normalized element squares bounded by 1.
- **数値確認:** For constant FP16 4096x4096 gradient (exact norm 65,408, finite in FP16), 1-chunk clipping reports inf and leaves 0/16,777,216 nonzero at 8 threads; 1024x1024 1-chunk reports inf only at 1 thread (survives at 2/4/8 threads).
- **対照条件:** Splitting the identical tensor into 4 chunks (or checking FP64 double\_norm=65,408 in threads.json) keeps 16,777,216/16,777,216 (100%) nonzero.
- **データ整合性:** matrix.json, threads.json, half.json, and result.json record cross-thread, cross-dtype, and foreach comparisons with exact FP64 norms.
- **再現コマンド:** `python3 matrix.py` / 比較基準: `matrix.json`
- **形式検証:** [Lean 4](../formal/lean/GradientClipping.lean) · [Z3](../formal/z3/verify_all.py)
- **固定参照:** `torch==2.15.0+cu132`（[出典](https://arxiv.org/abs/1211.5063)）
- **上流・先行議論:** [pytorch Issue #169237](https://github.com/pytorch/pytorch/issues/169237) · [pytorch Issue #193006](https://github.com/pytorch/pytorch/issues/193006)

</details>
<!-- AUTO-CASE-DETAILS:END -->
