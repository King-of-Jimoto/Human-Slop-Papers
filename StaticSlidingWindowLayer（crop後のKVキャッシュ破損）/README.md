# StaticSlidingWindowLayer（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**満杯後に `crop()` するとテンソル版 `cumulative_length` が古い値のまま残り、KVスロットが破損する。**

[参照実装](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/cache_utils.py#L547-L655) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | **`Critical`** | 未確認（未報告候補） | `external-data` | スクリプト中心 | `transformers==5.24.1` |
<!-- AUTO-CASE-META:END -->

Transformers 5.24.1 の `cache_utils.py:547-655`（`StaticSlidingWindowLayer`）は、満杯時・満杯化時の更新分岐で `cumulative_length_int` を更新する一方、テンソル版 `cumulative_length` を更新しない。最小構成（全層 sliding の Gemma3、`prefill 5 → append 5 → crop(-3) → 1-token forward`）では、`crop` 後に `cum_int=7` に対し `tensor=2` となる。

- `StaticCache` + rollback vs 全列一括: 最大絶対差 **`0.133611`**
- `DynamicCache` + rollback（対照）: `1.154840e-07`
- `StaticCache` rollback なし（対照）: `6.146729e-08`

調査時点で `StaticSlidingWindowLayer.crop` に一致する該当issueは未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** StaticSlidingWindowLayer.crop() after the window has filled restores the cache state of the shorter sequence.
- **修正・成立条件:** Every update branch must advance the tensor cumulative\_length together with cumulative\_length\_int; after crop they read 2 and 7 and the next logits differ by 0.134, whereas DynamicCache rollback matches within 1.2e-7.
- **数値確認:** After crop: cum\_int=7 vs tensor=2; StaticCache-rollback vs full max |logit gap| = 0.133611.
- **対照条件:** DynamicCache-rollback gives 1.154840e-7; StaticCache without crop gives 6.146729e-8.
- **データ整合性:** output.txt reports both internal cursor mismatch and matched DynamicCache/no-crop controls.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `transformers==5.24.1`（[出典](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/cache_utils.py#L547-L655)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
