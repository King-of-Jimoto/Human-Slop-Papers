# Phi-4-multimodal（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**音声エンコーダが bool マスクを `masked_fill` せず加算するため、注意質量の半分超が禁止キーへ漏れる。**

[参照実装](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/models/phi4_multimodal/modeling_phi4_multimodal.py#L1029) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | **`Critical`** | 未確認（未報告候補） | `external-data` | スクリプト中心 | `transformers==5.24.1` |
<!-- AUTO-CASE-META:END -->

Transformers 5.24.1 の `models/phi4_multimodal/modeling_phi4_multimodal.py:1029` は `attention_mask = hs_mask.unsqueeze(1) + relative_attention_bias` を計算している。`hs_mask` は `torch.bool` であり、`masked_fill(~hs_mask, finfo.min)` が存在しないため、許可キーに `+1.0`、禁止キーに `+0.0` のバイアスが掛かるだけになる。

最小構成（3シード、`T_sub=16` 中 4 キーのみ許可）の実測：

- 禁止キーへ落ちる注意質量: **`0.5282` / `0.5249` / `0.5261`**（正: `0.0000`）
- パディング領域のみ変更したときの有効フレーム変化比: 出力スケール比 **`4.627`**（seed 0）

調査時点で該当issueは未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Phi-4-multimodal's audio encoder gives zero attention weight to keys that its boolean mask disallows.
- **修正・成立条件:** The mask must be applied with masked\_fill(\~mask, finfo.min) before softmax; adding the bool tensor to the relative bias only offsets allowed keys by +1 and leaves about 0.53 of the attention mass on disallowed keys.
- **数値確認:** Attention mass on disallowed keys (4/16 allowed): 0.5282, 0.5249, 0.5261 across seeds 0..2; pad-only change moves valid frames by 4.627x output scale.
- **対照条件:** Correct masked\_fill(-inf) reference places 0.0000 mass on disallowed keys.
- **データ整合性:** output.txt logs 3 seeds of disallowed mass plus batch padding leakage ratios.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `transformers==5.24.1`（[出典](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/models/phi4_multimodal/modeling_phi4_multimodal.py#L1029)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
