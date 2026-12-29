# Transformers create_causal_mask（is_causal=Falseでのposition_ids破棄と文書間リーク）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`is_causal=False` 分岐が `position_ids` 等を `**kwargs` へ無警告破棄し、パック系列で文書境界を越えた注意リークが発生する。**

[実装の参照元](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/masking_utils.py#L944) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | **`Critical`** | 未確認（未報告候補） | `external-data` | スクリプト中心 | `transformers==5.24.1` |
<!-- AUTO-CASE-META:END -->

Transformers 5.24.1 の `masking_utils.py:944-952` は、`config.is_causal=False` で `create_causal_mask` が呼ばれた際に `create_bidirectional_mask`（1023行）へ委譲するが、受け手側に `position_ids`・`block_sequence_ids`・`layer_idx` の仮引数がなく `**kwargs` に無警告で破棄される。

- **パック系列 `position_ids=[0, 1, 2, 0, 1, 2, 3]`・`attention_mask=None`（文書1: 3トークン、文書2: 4トークン）**:
  - `is_causal=True`（対照）: ブロック対角の4Dマスクを生成し、文書間注意ペア **0** 件（境界を厳守）。
  - `is_causal=False`: `position_ids` が無視されて **`None`（全結合・無マスク）**を返し、文書間注意ペア **24** 件（$3\times 4 + 4\times 3$）すべてがリークする。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** create\_causal\_mask(..., is\_causal=False, position\_ids=...) respects packed-sequence document boundaries encoded in position\_ids just as is\_causal=True does.
- **修正・成立条件:** masking\_utils.py:944 forwards to create\_bidirectional\_mask, which has no position\_ids/block\_sequence\_ids/layer\_idx parameters and silently absorbs them in \*\*kwargs; packed sequences (attention\_mask=None, position\_ids=\[0,1,2,0,1,2,3\]) return None (full unmasked all-to-all attention, 24 cross-doc pairs) instead of isolating documents (0 pairs under is\_causal=True).
- **数値確認:** With packed position\_ids=\[0,1,2,0,1,2,3\] and attention\_mask=None, create\_causal\_mask (config.is\_causal=False) drops position\_ids and returns None (unmasked all-to-all, 24 cross-doc pairs).
- **対照条件:** With identical inputs and config.is\_causal=True, a block-diagonal 4D mask is returned with 0 cross-document attention pairs.
- **データ整合性:** output.txt logs exact packed position\_ids, mask\_is\_none flags, and cross-document pair counts for both modes.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `transformers==5.24.1`（[出典](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/masking_utils.py#L944)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
