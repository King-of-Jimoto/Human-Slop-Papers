# Transformers Whole Word Masking（バイトレベルBPEでの全文1語崩壊）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**オフセット隙間のみで単語境界を判定する処理では、空白を先頭に吸収するバイトレベルBPEで文全体が1語扱いになり「全マスクか0マスク」に偏る可能性がある。**

[実装の参照元](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/data/data_collator.py#L1001) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | **`Critical`** | 未確認（未報告候補） | `external-data` | スクリプト中心 | `transformers==5.24.1` |
<!-- AUTO-CASE-META:END -->

Transformers 5.24.1 の `data/data_collator.py:1001` は `is_new_word = (~special_tokens_mask) & ((token_starts != prev_token_ends) | (prev_token_special == 1))` と、前後トークンのオフセット隙間のみで単語境界を検出する。

- **ByteLevel BPE**: 先頭空白が次トークンに吸収されオフセットが隙間なく連続するため、6語（6トークン）の文が **`detected_words=1`** と判定され得る。30シードの試行で部分マスクは **0/30回**、「0トークン（損失ゼロ）」か「6トークン全 `[MASK]`」の二値のみが出現した。
- **対照（WordPiece）**: 空白でオフセット隙間が生じるため6語すべてを正しく検出し、部分マスクが正常に発生する。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** DataCollatorForLanguageModeling(whole\_word\_mask=True) detects word boundaries and masks individual words at rate mlm\_probability across HuggingFace fast tokenizers.
- **修正・成立条件:** data\_collator.py:1001 infers word boundaries solely from gaps (token\_starts != prev\_token\_ends), which never occur on gapless ByteLevel BPE offsets; the entire sequence collapses into 1 word (0 or 100% masked), whereas WordPiece with whitespace gaps detects all 5 words.
- **数値確認:** On a 6-word (6-token) sentence with ByteLevel BPE, whole\_word\_mask detects 1 word; across 30 seeds partial\_masks=0/30 and masked counts are strictly {0, 6}.
- **対照条件:** On the identical sentence with WordPiece, detected\_words=6 and partial masks occur normally across seeds.
- **データ整合性:** output.txt records detected word counts, partial-mask rates, and distinct masked-token count sets across 30 fixed seeds.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `transformers==5.24.1`（[出典](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/data/data_collator.py#L1001)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
