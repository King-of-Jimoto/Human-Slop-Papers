# PyTorch MultiheadAttention

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`need_weights` フラグを切り替えるだけで、全マスク行の出力が `NaN` と `0.0` に反転する。**

[実装の参照元](https://docs.pytorch.org/docs/stable/generated/torch.nn.MultiheadAttention.html) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | **`Critical`** | 未確認（未報告候補） | `torch-cpu` | スクリプト中心 | `torch==2.15.0+cu132` |
<!-- AUTO-CASE-META:END -->

CPU上の PyTorch 2.15.0（`nn.MultiheadAttention`、FP64）で、同一モジュール・同一入力・同一マスク（行2を全遮蔽）のまま `need_weights` のみを変えると、戻り値だけでなく出力テンソルの NaN 挙動が変わる。

- `need_weights=True`（slow経路）: 行2がすべて `NaN`（全 `-inf` の softmax）
- `need_weights=False`（SDPA経路）: 行2がすべて `0.0`（float `-inf` マスク時。bool マスクは `torch.no_grad()` で fast path に入り挙動が変わる場合がある）
- 非マスク行（0, 1, 3, 4, 5）は両者で一致する。

調査時点で docstring にこの `need_weights` 依存の NaN↔0 反転に関する記述は確認されなかった。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** need\_weights in nn.MultiheadAttention only controls whether attention weights are returned and does not change the output, including fully masked rows.
- **修正・成立条件:** Both paths must apply one rule to fully masked query rows; with a float -inf mask need\_weights=True returns NaN and need\_weights=False returns 0.0, while unmasked rows agree within 1e-12.
- **数値確認:** With float -inf mask: need\_weights=True yields row2 all-NaN=True; need\_weights=False yields row2 all-0.0=True (bool mask: True-&gt;True, False-&gt;False).
- **対照条件:** Unmasked rows (0,1,3,4,5) match between need\_weights=True and False within 1e-12.
- **データ整合性:** output.txt records both bool and float -inf masks on identical FP64 module, inputs, and seed.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `torch==2.15.0+cu132`（[出典](https://docs.pytorch.org/docs/stable/generated/torch.nn.MultiheadAttention.html)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
