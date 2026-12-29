# Transformers DynamicSlidingWindowLayer（sliding_window=1での無制限膨張）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`[-self.sliding_window + 1 :]` が `[0:]` となり切り詰めが一切効かず、キャッシュが `1→2→3→4` と膨張してマスク長 `1` と食い違う。**

[実装の参照元](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/cache_utils.py#L246) · [一覧](../README.md)

Transformers 5.24.1 の `cache_utils.py:246-247,301-302` は、スライディングウィンドウの切り詰めを `[-self.sliding_window + 1 :]` で実装している。

- **`sliding_window=1`**: `-1 + 1 == 0` となりスライス `[0:]` が全トークンを保持するため、4ステップで返却 KV 長が **`1 → 2 → 3 → 4`** と膨張する一方、`get_mask_sizes()` は **`kv_length=1`** を返し続け、マスク形状と KV テンソル長が食い違う可能性がある。
- **対照（`sliding_window=2`）**: `[-1:]` が正常に機能し、返却 KV 長・マスク長ともに `2` で上限維持される。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
