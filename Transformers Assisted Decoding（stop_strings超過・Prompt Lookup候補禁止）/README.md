# Transformers Assisted Decoding（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`stop_strings` がブロック途中で無視され、Prompt Lookupは偽の一様ロジットで候補の半分を禁止する。**

[既報 #48039](https://github.com/huggingface/transformers/issues/48039) · [関連 #50051](https://github.com/huggingface/transformers/issues/50051) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `High` | 未確認（未報告候補） | `external-data` | スクリプト中心 | `transformers==5.24.1` |
<!-- AUTO-CASE-META:END -->

Transformers 5.24.1 には次の2件がある。

1. **`stop_strings` 超過（既報 #48039 closed）**: 途中 accept されたブロックに EOS と同等の inline crop がなく、ラウンド末尾でのみ判定される。最小再現（`stop_strings=["cd"]`）では通常生成は **4トークン** で停止する一方、prompt-lookup は **20トークン** 全量を返し `"cd"` を3回またぐ。
2. **Prompt Lookup × Warper（warper側は調査時点未報告）**: `PromptLookupCandidateGenerator` が `torch.ones` の偽ロジットを warper 込みの processor list に通すため、`TopP(0.5)` は語彙32中16個をソート順依存でマスクし、候補 `[5, 6, 16, 17]` を無警告で `[5, 6]` に切り詰める。

![Verification plot](verification.svg)

## 検証資料

[repro_stop.py](repro_stop.py) · [stop.txt](stop.txt) · [repro_warper.py](repro_warper.py) · [warper.txt](warper.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Prompt-lookup assisted decoding stops at the same stop string as plain decoding and drops only candidates that a logits processor actually forbids.
- **修正・成立条件:** Accepted blocks must be cropped at the first completed stop string, as is done for EOS, and forbidden-token detection must not run sampling warpers on fake uniform logits; 20 new tokens are emitted instead of 4, and TopP(0.5) truncates candidates \[5,6,16,17\] to \[5,6\].
- **数値確認:** stop\_strings=\['cd'\]: plain stops at 4 new tokens, prompt-lookup emits all 20; TopP(0.5) on fake torch.ones masks 16/32 ids, truncating \[5,6,16,17\] -&gt; \[5,6\].
- **対照条件:** Empty warper list keeps \[5,6,16,17\]; NoBadWords(\[\[1\]\]) crops precisely at id 1.
- **データ整合性:** stop.txt and warper.txt verify both defects end-to-end with exact matched controls.
- **再現コマンド:** `python3 repro_stop.py` / 比較基準: `stop.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `transformers==5.24.1`（[出典](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/generation/candidate_generator.py)）
- **上流・先行議論:** [transformers Issue #48039](https://github.com/huggingface/transformers/issues/48039) · [transformers Issue #50051](https://github.com/huggingface/transformers/issues/50051)

</details>
<!-- AUTO-CASE-DETAILS:END -->
