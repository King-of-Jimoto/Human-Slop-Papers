# Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**全位置を隠した行でマスク対象の値が出力に影響する。**

[実装の境界条件の参照元](https://arxiv.org/abs/1910.10683) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `Medium` | 既知の制約 | `external-data` | [Lean 4](../formal/lean/T5AllMasked.lean) · [Z3](../formal/z3/verify_all.py) | `google-t5/t5-small@df1b051c49625cf57a3d0d8d3863ed4d13564fe4` |

> [!NOTE]
> **既知の制約・議論あり:** このケースは論文・実装上の既知の制約または先行研究で議論されている性質です。
<!-- AUTO-CASE-META:END -->

[t5-small](https://huggingface.co/google-t5/t5-small/tree/df1b051c49625cf57a3d0d8d3863ed4d13564fe4)で入力を[1,2,3]から[1,9,12]に変えた。マスク[0,0,0]ではeagerとSDPAの両方で先頭出力の最大ロジット差が約17.1。eagerの先頭ヘッドの注意は均等だった。

[1,0,0]なら差はゼロ。SDPAで全要素が有限最小値の行を負の無限大に置き換えた対照でも差は消えた。全位置を隠したsoftmaxには通常の確率分布としての一意な答えがない。通常のパディング全般には適用できない。

モデルのconfig.jsonとmodel.safetensorsを同じ場所に用意し、pretrained.py と control.py を別プロセスで実行する。

## 検証資料

[pretrained.py](pretrained.py) · [results.jsonl](results.jsonl) · [control.py](control.py) · [control.jsonl](control.jsonl)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

![Verification plot](verification.svg)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** A fully masked attention row with finite-floor mask is independent of masked token values.
- **修正・成立条件:** Explicitly zeroing fully masked rows (or -inf masking with an unmasked token) removes dependence.
- **数値確認:** Under mask=\[0,0,0\], changing masked inputs \[1,2,3\]-&gt;\[1,9,12\] shifts t5-small logits by 17.1009 (eager) and 17.1009 (SDPA).
- **対照条件:** Mask=\[1,0,0\] gives max\_difference=0.0; SDPA control replacing finite-min rows with -inf also gives max\_difference=0.0.
- **データ整合性:** results.jsonl and control.jsonl record matching torch/transformers versions with distinct eager vs SDPA outputs and non-empty top-token checks.
- **再現コマンド:** Requires t5-small config.json and model.safetensors plus transformers==5.24.1.
- **形式検証:** [Lean 4](../formal/lean/T5AllMasked.lean) · [Z3](../formal/z3/verify_all.py)
- **固定参照:** `google-t5/t5-small@df1b051c49625cf57a3d0d8d3863ed4d13564fe4`（[出典](https://arxiv.org/abs/1910.10683)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
