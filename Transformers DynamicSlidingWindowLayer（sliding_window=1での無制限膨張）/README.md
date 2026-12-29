# Transformers DynamicSlidingWindowLayer（sliding_window=1での無制限膨張）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`[-self.sliding_window + 1 :]` が `[0:]` となり切り詰めが一切効かず、キャッシュが `1→2→3→4` と膨張してマスク長 `1` と食い違う。**

[実装の参照元](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/cache_utils.py#L246) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `Medium` | 未確認（未報告候補） | `external-data` | スクリプト中心 | `transformers==5.24.1` |
<!-- AUTO-CASE-META:END -->

Transformers 5.24.1 の `cache_utils.py:246-247,301-302` は、スライディングウィンドウの切り詰めを `[-self.sliding_window + 1 :]` で実装している。

- **`sliding_window=1`**: `-1 + 1 == 0` となりスライス `[0:]` が全トークンを保持するため、4ステップで返却 KV 長が **`1 → 2 → 3 → 4`** と膨張する一方、`get_mask_sizes()` は **`kv_length=1`** を返し続け、マスク形状と KV テンソル長が食い違う可能性がある。
- **対照（`sliding_window=2`）**: `[-1:]` が正常に機能し、返却 KV 長・マスク長ともに `2` で上限維持される。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** DynamicSlidingWindowLayer(sliding\_window=W) keeps cached KV length bounded to &lt;= W-1 between updates and consistent with get\_mask\_sizes() for all W &gt;= 1.
- **修正・成立条件:** cache\_utils.py:246,301 must handle sliding\_window=1 explicitly (keeping 0 cached tokens before appending the new token); slicing \[-W+1:\] evaluates to \[0:\], causing unbounded cache growth (1-&gt;2-&gt;3-&gt;4) while get\_mask\_sizes() reports kv\_length=1.
- **数値確認:** DynamicSlidingWindowLayer(sliding\_window=1) yields (returned\_kv, mask\_kv\_len)=\[(1,1),(2,1),(3,1),(4,1)\] over 4 decode steps.
- **対照条件:** DynamicSlidingWindowLayer(sliding\_window=2) stays bounded at \[(1,1),(2,2),(2,2),(2,2)\].
- **データ整合性:** output.txt records exact (returned\_kv, mask\_kv\_len) traces for sw=1 and sw=2 over 4 steps.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `transformers==5.24.1`（[出典](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/cache_utils.py#L246)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
