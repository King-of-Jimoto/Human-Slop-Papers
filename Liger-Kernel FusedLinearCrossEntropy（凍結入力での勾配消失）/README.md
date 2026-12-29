# Liger-Kernel FusedLinearCrossEntropy（凍結入力での勾配消失）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`grad_weight` / `grad_bias` が `weight.requires_grad` ではなく `_input.requires_grad` でゲートされ、凍結特徴上のヘッド学習で勾配が `None` になる。**

[参照実装](https://github.com/linkedin/Liger-Kernel/blob/b8acbbef029e0ee1de00a2b04c4c858d924387cf/src/liger_kernel/ops/fused_linear_cross_entropy.py#L89-L124) · [既報 #1644](https://github.com/linkedin/Liger-Kernel/issues/1644) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | **`Critical`** | 既報・関連Issueあり | `stdlib` | スクリプト中心 | `linkedin/Liger-Kernel@b8acbbef029e0ee1de00a2b04c4c858d924387cf` |

> [!NOTE]
> **既報・関連 Issue あり:** このケースは上流リポジトリや先行議論で関連報告が確認されている既知の項目です。 関連リンク: [Liger-Kernel Issue #1644](https://github.com/linkedin/Liger-Kernel/issues/1644)
<!-- AUTO-CASE-META:END -->

`linkedin/Liger-Kernel`（commit `b8acbbef`）の `ops/fused_linear_cross_entropy.py:89-90, 114-124` は、`input_requires_grad` が `False` のとき `weight.requires_grad=True` でも `grad_weight = None`、`grad_bias = None` を無警告で返す。

`repro.py`（勾配ゲートの純Pythonミラー、2入力・3クラス・2トークン）の出力：

- 凍結入力（`input.requires_grad=False`、`weight.requires_grad=True`）: 損失 `1.28190435`、**`grad_weight=None`**、`grad_bias=None`
- 通常入力（対照）: 同じ損失で、参照の `grad_weight`（最大絶対値 `0.79018209`）・`grad_bias` と一致
- 通常入力・凍結ヘッド: `grad_weight=None`、`grad_bias` は計算される

この再現は Triton カーネル自体を実行しない。

既報 issue `#1644`（open）。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py)（ロジック最小反例） · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Liger-Kernel FusedLinearCrossEntropy produces weight and bias gradients whenever those parameters require grad, regardless of whether the input requires grad.
- **修正・成立条件:** grad\_weight and grad\_bias must be allocated and accumulated according to the parameters' own requires\_grad; gating them on input\_requires\_grad returns None for a head trained on frozen features.
- **数値確認:** Tiny 2-in/3-class case (loss 1.28190435): reference max |grad\_weight| 0.79018209, but with a frozen input the mirrored gate returns grad\_weight=None and grad\_bias=None.
- **対照条件:** With input\_requires\_grad=True the mirrored backward equals the reference grad\_weight and grad\_bias; the reference is checked against central differences.
- **データ整合性:** Pure-Python mirror of fused\_linear\_cross\_entropy.py:89-90,114-124; output.txt holds the loss and all gradients.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `linkedin/Liger-Kernel@b8acbbef029e0ee1de00a2b04c4c858d924387cf`（[出典](https://github.com/linkedin/Liger-Kernel/blob/b8acbbef029e0ee1de00a2b04c4c858d924387cf/src/liger_kernel/ops/fused_linear_cross_entropy.py#L89-L124)）
- **上流・先行議論:** [Liger-Kernel Issue #1644](https://github.com/linkedin/Liger-Kernel/issues/1644)

</details>
<!-- AUTO-CASE-DETAILS:END -->
