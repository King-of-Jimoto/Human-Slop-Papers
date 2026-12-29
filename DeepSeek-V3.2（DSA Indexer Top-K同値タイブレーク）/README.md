# DeepSeek-V3.2（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**DSA indexerの `F.relu` と `topk` タイブレークにより、キャッシュ・チャンク分割で出力が変わる。**

[参照実装](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/models/deepseek_v32/modeling_deepseek_v32.py#L236-L269) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `Medium` | 未確認（未報告候補） | `external-data` | スクリプト中心 | `transformers==5.24.1` |
<!-- AUTO-CASE-META:END -->

Transformers 5.24.1 の `models/deepseek_v32/modeling_deepseek_v32.py:236-269` は indexer スコアに `F.relu` を適用し、因果マスクとして `finfo.min` を加算して `torch.topk` を取る。ゼロ値が多発するためタイブレークが系列長に依存し、同一プレフィックスでも選択される鍵集合が変わりうる。

最小構成（CPU FP32、`L=16`）での最大絶対差：

- 全列一括 vs 1トークン逐次キャッシュ: **`6.080e-02`**
- 全列一括 vs 2トークン分割（`L=16`）: **`6.080e-02`**
- 全列一括 vs 3トークン分割（`L=15`）: **`6.124e-02`**
- `index_topk=999`（打ち切り無効の対照、同じキャッシュ・分割条件）: `8.941e-08` / `7.451e-08` / `8.941e-08`

同長系列同士の末尾改変テストでは本構成の12シードとも `≤8.94e-08` に収まったが、系列長が異なる prefix 切り詰め・キャッシュ分割条件で乖離が現れる。最終マスク自体は因果部分集合に留まる。調査時点で該当issueは未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** DeepSeek-V3.2 logits for a given prefix do not depend on how it is fed: one pass, token-by-token cached decoding and chunked cached decoding agree.
- **修正・成立条件:** The DSA indexer must select the same top-k keys for a prefix however it is chunked (for example by a deterministic tie-break over the zero scores left by ReLU); with truncation disabled (index\_topk=999) cached and chunked paths match the full forward within 1e-6.
- **数値確認:** Full vs 1-tok cache (L=16): 6.080e-2; chunk2 (L=16): 6.080e-2; chunk3 (L=15): 6.124e-2.
- **対照条件:** With index\_topk=999 (truncation disabled) the same cached and chunked comparisons stay below 1e-6 (8.9e-8, 7.5e-8, 8.9e-8).
- **データ整合性:** output.txt logs 12 same-length seeds, the cache, chunk2 and chunk3 comparisons, and their matched no-truncation control.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `transformers==5.24.1`（[出典](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/models/deepseek_v32/modeling_deepseek_v32.py#L236-L269)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
