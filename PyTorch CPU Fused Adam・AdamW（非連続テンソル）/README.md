# PyTorch CPU Fused Adam・AdamW

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**CPUの `fused=True` で非連続ビューを更新すると、親バッファの未対象要素まで無警告で破壊する。**

[実装の参照元](https://docs.pytorch.org/docs/stable/generated/torch.optim.AdamW.html) · [既報 #205497](https://github.com/pytorch/pytorch/issues/205497) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | **`Critical`** | 既報・関連Issueあり | `torch-cpu` | スクリプト中心 | `torch==2.15.0+cu132` |

> [!NOTE]
> **既報・関連 Issue あり:** このケースは上流リポジトリや先行議論で関連報告が確認されている既知の項目です。 関連リンク: [pytorch Issue #205497](https://github.com/pytorch/pytorch/issues/205497)
<!-- AUTO-CASE-META:END -->

CPU上のPyTorch 2.15.0で、`Adam` / `AdamW` に `fused=True` と stride-2 ビュー `big[::2]`（FP64）を渡して1ステップ実行すると、カーネルが連続メモリ前提で書き込む。

- 参照（loop経路）のビュー: `[0.0495, 0.249, 0.2485, 0.348, 0.5475, 0.547]`
- `fused=True` のビュー: `[0.0495, 0.149, 0.3485, 0.4, 0.5, 0.6]`
- `fused=True` の親バッファ: `[0.0495, 0.05, 0.149, -0.05, 0.3485, -0.05, 0.4, 0.0, 0.5, 0.0, 0.6]`

奇数スロット（更新対象外）が上書きされても例外や警告は出ない。連続テンソルでは loop / foreach / fused が一致する。既報 issue #205497（open）。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** torch.optim.Adam and AdamW with fused=True on CPU apply the same update as the loop path for any parameter layout and touch only the parameter's own elements.
- **修正・成立条件:** The CPU fused kernel must honor strides or reject non-contiguous parameters; on a stride-2 FP64 view it writes skipped parent slots and diverges from the loop path, which leaves those slots at zero.
- **数値確認:** On stride-2 FP64 view big\[::2\], fused yields \[0.0495, 0.149, 0.3485, 0.4, 0.5, 0.6\] vs reference \[0.0495, 0.249, 0.2485, 0.348, 0.5475, 0.547\] (max diff 0.10).
- **対照条件:** Loop and foreach paths produce identical correct updates and leave odd parent slots untouched.
- **データ整合性:** output.txt logs the full view and parent buffer after 1 step; odd slots clobbered = True.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `torch==2.15.0+cu132`（[出典](https://docs.pytorch.org/docs/stable/generated/torch.optim.AdamW.html)）
- **上流・先行議論:** [pytorch Issue #205497](https://github.com/pytorch/pytorch/issues/205497)

</details>
<!-- AUTO-CASE-DETAILS:END -->
