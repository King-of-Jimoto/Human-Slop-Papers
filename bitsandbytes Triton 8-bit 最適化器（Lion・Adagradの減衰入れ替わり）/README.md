# bitsandbytes Triton 8-bit 最適化器

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`OPTIMIZER_ID == 2` の誤記により、LionとAdagradの重み減衰が入れ替わる。**

[対象コード](https://github.com/bitsandbytes-foundation/bitsandbytes/blob/43bbf8bdef94f0120dba1a7180fd4baa9e077f04/bitsandbytes/backends/triton/kernels_optim.py#L948-L953) · [CUDA参照](https://github.com/bitsandbytes-foundation/bitsandbytes/blob/43bbf8bdef94f0120dba1a7180fd4baa9e077f04/csrc/kernels.cu#L1216-L1225) · [関連 #1992](https://github.com/bitsandbytes-foundation/bitsandbytes/issues/1992) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | **`Critical`** | 未確認（未報告候補） | `stdlib` | [Lean 4](../formal/lean/BitsAndBytesOptID.lean) | `bitsandbytes@43bbf8bdef94f0120dba1a7180fd4baa9e077f04` |
<!-- AUTO-CASE-META:END -->

`kernels_optim.py`（commit `43bbf8b`）では `ADAGRAD = 2`、`LION = 4` と定義されているが、8-bit blockwise Tritonカーネルの949行目は `# LION` のコメント付きで `OPTIMIZER_ID == 2` を判定している。

結果として Lion には coupled（L2）減衰、Adagrad には decoupled 減衰が適用される。`p0=0.05, g0=-0.004, lr=1e-3, wd=0.1` の最小反例では、Lionの更新が参照 `+9.95e-4` に対して `-1.00e-3` と反転する。

別途 `TRITON_INTERPRET=1` による実カーネル実行でも 512/512 座標の反転、10ステップで相対 `6.6%` の乖離を確認した。

既報 #1992（closed）は32-bit経路の修正に留まり、8-bit Tritonカーネル側の Adagrad 入れ替わりは調査時点で未報告。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py)（ロジック最小反例） · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/BitsAndBytesOptID.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** The bitsandbytes Triton 8-bit blockwise optimizer applies the same weight-decay mode as the CUDA reference: decoupled for Lion and coupled (L2) for Adagrad.
- **修正・成立条件:** The decoupled-decay branch must test OPTIMIZER\_ID == LION (4), not 2 (ADAGRAD); with ID 2 Lion receives L2 decay and its first-step update flips sign relative to the CUDA reference.
- **数値確認:** Lion p0=0.05, g0=-0.004, lr=1e-3, wd=0.1: buggy 8-bit delta=-1.000e-3 vs CUDA decoupled ref delta=+9.950e-4 (gap 1.995e-3).
- **対照条件:** Adagrad is mirrored: Triton 8-bit applies decoupled decay while CUDA reference applies coupled decay.
- **データ整合性:** Logic mirror matches pinned kernels\_optim.py:948-953 and csrc/kernels.cu:1216-1225; sign flip asserted.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/BitsAndBytesOptID.lean)
- **固定参照:** `bitsandbytes@43bbf8bdef94f0120dba1a7180fd4baa9e077f04`（[出典](https://github.com/bitsandbytes-foundation/bitsandbytes/blob/43bbf8bdef94f0120dba1a7180fd4baa9e077f04/bitsandbytes/backends/triton/kernels_optim.py)）
- **上流・先行議論:** [bitsandbytes Issue #1992](https://github.com/bitsandbytes-foundation/bitsandbytes/issues/1992)

</details>
<!-- AUTO-CASE-DETAILS:END -->
