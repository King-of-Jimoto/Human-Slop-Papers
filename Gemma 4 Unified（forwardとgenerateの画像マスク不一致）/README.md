# Gemma 4 Unified（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`forward()` が汎用マスク生成関数を呼ぶため、`full_attention` 層の画像ブロックで未来トークン参照が起き `generate()` とマスク・ロジットが乖離する。**

[参照実装](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/models/gemma4_unified/modeling_gemma4_unified.py#L1181) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | **`Critical`** | 未確認（未報告候補） | `external-data` | スクリプト中心 | `transformers==5.24.1` |
<!-- AUTO-CASE-META:END -->

Transformers 5.24.1 の `models/gemma4_unified/modeling_gemma4_unified.py:1181` は `block_sequence_ids` を汎用ヘルパー `create_masks_for_generate` に渡している。兄弟の `gemma3` / `gemma4` は専用の `create_masks_for_vision_model` を呼ぶが、`gemma4_unified` だけが汎用ヘルパーを使うため、`full_attention` 層で画像ブロック内が双方向化する（画像ブロックが `sliding_window` より大きい条件では `sliding_attention` 側でも窓外参照になりうる）。

最小構成（`use_bidirectional_attention="vision"`、`sliding_window=4`、`S=8`）では、`full_attention` の 6/64 エントリ（`query=1 → key=2` の未来方向を含む）が `generate` 側マスクより広く許可され、ロジット最大差は `1.211e-02`（スケール `2.938e-01`）となる（この `S=8` 構成では `sliding_attention` の差分は 0/64）。調査時点で値乖離の該当issueは未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Gemma4UnifiedModel.forward builds the same vision attention mask as generate().
- **修正・成立条件:** forward() should compose masks with create\_masks\_for\_vision\_model so full-attention layers stay causal; the generic create\_masks\_for\_generate allows 6 of 64 full\_attention entries (e.g. query 1 -&gt; key 2) that generate() forbids.
- **数値確認:** At S=8 (4-token image block), 6/64 full\_attention entries allow future tokens forbidden by generate(); e.g. query 1 -&gt; key 2.
- **対照条件:** create\_masks\_for\_vision\_model (used by gemma3/gemma4 and generate()) forbids those entries.
- **データ整合性:** output.txt compares the exact boolean masks produced by forward() vs generate() helpers.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `transformers==5.24.1`（[出典](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/models/gemma4_unified/modeling_gemma4_unified.py#L1181)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
