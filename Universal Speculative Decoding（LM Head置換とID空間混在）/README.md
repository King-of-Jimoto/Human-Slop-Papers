# Universal Speculative Decoding（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**剪定済み LM head の列順とロジットの書き込み順が不一致で、投機的デコードの無損失性が崩れる。さらに `_MapInputEmbedding` が ID 空間を混在させる。**

[参照実装](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/generation/candidate_generator.py#L724-L740) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | **`Critical`** | 未確認（未報告候補） | `external-data` | スクリプト中心 | `transformers==5.24.1` |
<!-- AUTO-CASE-META:END -->

Transformers 5.24.1 の `candidate_generator.py` には次の2件がある。

1. **LM head ロジット置換（724〜740・824〜841行）**: 剪定後の列は補助トークナイザの `get_vocab()` 反復順に並ぶが、`get_target_logits` は補助ID昇順で目標側へ書き込む。両者が異なると確率が別トークンに割り当てられる。反復順を `<unk>, b, a, c` に固定した最小再現では、期待 `[3.0, 2.0, 4.0, -inf, 1.0]` に対し実測 `[1.0, 3.0, 2.0, -inf, 4.0]`、1ステップ分布差は **TV = `0.498577`**。ID昇順に固定した対照は期待と一致し TV = `0.0`。
2. **`_MapInputEmbedding` のID空間混在（668〜681行）**: `map=True` で複数トークンを渡すと末尾1トークンのみ返却（`(1,2) → (1,1,4)`）し、未マップIDがテーブル外なら `IndexError`。`map=False` では剪定インデックス `3` を元ID `3` として埋め込む（正: マップ先 `1`）。

順序を固定しない場合、高速トークナイザの `get_vocab()` 反復順はプロセスごとに変わる（`PYTHONHASHSEED` では固定できない）ため、TV も実行ごとに変わる。共有4トークンの全24順序では23通りが非ゼロで、範囲は `0.055086〜0.517038`。

調査時点で該当 issue は未確認。

![Verification plot](verification.svg)

## 検証資料

[repro_usd.py](repro_usd.py) · [usd.txt](usd.txt) · [repro_e2e.py](repro_e2e.py) · [e2e.txt](e2e.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Universal speculative decoding's pruned assistant head maps every assistant logit to the matching target token, and embeds every token with its assistant-space id, for any tokenizer get\_vocab() iteration order.
- **修正・成立条件:** assistant\_overlap\_token\_ids must be sorted by assistant id, the order get\_target\_logits writes into, and \_MapInputEmbedding must map every pruned index before lookup; with get\_vocab() sorted by id the logit mapping is exact (TV=0.0), while the order &lt;unk&gt;, b, a, c gives TV=0.498577.
- **数値確認:** With get\_vocab() order &lt;unk&gt;, b, a, c, mapped target logits are \[1.0, 3.0, 2.0, -inf, 4.0\] vs expected \[3.0, 2.0, 4.0, -inf, 1.0\], TV=0.498577. Over all 24 orders of the 4 shared tokens, 23 give TV&gt;0 (0.055086 to 0.517038). \_MapInputEmbedding returns (1,1,4) for a (1,2) input and embeds pruned index 3 as raw id 3 instead of 1.
- **対照条件:** get\_vocab() sorted by id yields mapped == expected and TV=0.0 through the same translator code.
- **データ整合性:** usd.txt pins the vocab order, control and order sweep; e2e.txt captures the mixed-id embedding call inside generate().
- **再現コマンド:** `python3 repro_usd.py` / 比較基準: `usd.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `transformers==5.24.1`（[出典](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/generation/candidate_generator.py#L724-L740)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
