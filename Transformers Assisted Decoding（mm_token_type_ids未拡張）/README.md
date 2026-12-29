# Transformers Assisted Decoding（`mm_token_type_ids` 未拡張）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`_prepare_token_type_ids()` が `mm_token_type_ids` と `moe_mm_token_type_ids` を拡張せず、マルチモーダル assisted decoding で形状不一致が起きる。**

[参照実装](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/generation/candidate_generator.py#L1744) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `High` | 未確認（未報告候補） | `external-data` | スクリプト中心 | `transformers==5.24.1` |
<!-- AUTO-CASE-META:END -->

Transformers 5.24.1 の `generation/candidate_generator.py:1744` はコメントで `mm_token_type_ids` に言及しているが、実装は `"token_type_ids"` のみ更新する。最小検証（`MMGPT2`）では通常生成は成功する一方、assisted decoding は `input_ids (1, 5)` に対し `mm_token_type_ids (1, 4)` が渡され形状アサーションで失敗する。

ヘルパー直接呼び出しでも長さ 7 への拡張に対し `mm` / `moe_mm` とも `(1, 4)` のまま残る。調査時点で該当 issue は未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Assisted decoding extends every per-token type-id tensor, including mm\_token\_type\_ids and moe\_mm\_token\_type\_ids, to the candidate length.
- **修正・成立条件:** \_prepare\_token\_type\_ids must extend mm\_token\_type\_ids and moe\_mm\_token\_type\_ids like token\_type\_ids; otherwise assisted decoding passes (1,4) type ids with (1,5) input\_ids, while non-assisted generation stays aligned.
- **数値確認:** Assisted forward receives input\_ids=(1,5) with mm\_token\_type\_ids=(1,4); direct \_prepare\_token\_type\_ids leaves mm\_token\_type\_ids and moe\_mm\_token\_type\_ids at (1,4) instead of expected (1,7).
- **対照条件:** Non-assisted generate control completes cleanly with matching (1,4) and (1,1) shapes.
- **データ整合性:** output.txt logs both end-to-end assisted failure and direct helper shape check.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `transformers==5.24.1`（[出典](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/generation/candidate_generator.py#L1744)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
