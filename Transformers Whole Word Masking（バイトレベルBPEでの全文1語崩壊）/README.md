# Transformers Whole Word Masking（バイトレベルBPEでの全文1語崩壊）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**オフセット隙間のみで単語境界を判定する処理では、空白を先頭に吸収するバイトレベルBPEで文全体が1語扱いになり「全マスクか0マスク」に偏る可能性がある。**

[実装の参照元](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/data/data_collator.py#L1001) · [一覧](../README.md)

Transformers 5.24.1 の `data/data_collator.py:1001` は `is_new_word = (~special_tokens_mask) & ((token_starts != prev_token_ends) | (prev_token_special == 1))` と、前後トークンのオフセット隙間のみで単語境界を検出する。

- **ByteLevel BPE**: 先頭空白が次トークンに吸収されオフセットが隙間なく連続するため、6語（6トークン）の文が **`detected_words=1`** と判定され得る。30シードの試行で部分マスクは **0/30回**、「0トークン（損失ゼロ）」か「6トークン全 `[MASK]`」の二値のみが出現した。
- **対照（WordPiece）**: 空白でオフセット隙間が生じるため6語すべてを正しく検出し、部分マスクが正常に発生する。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
