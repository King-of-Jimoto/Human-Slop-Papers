# Transformers token_healing（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`heal_tokens` が BOS を PAD に置換したまま復元せず、空白も無警告で削除する。**

[参照実装](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/generation/utils.py#L3038-L3120) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `Medium` | 未確認（未報告候補） | `external-data` | スクリプト中心 | `transformers==5.24.1` |
<!-- AUTO-CASE-META:END -->

Transformers 5.24.1 の `generation/utils.py:3038-3120` は、プロンプトを decode → `.strip()` → 再encode した直後に `BOS` を無条件に `PAD` へ置換し、healing 候補がない行でも復元せずに `continue` する。

最小再現: 入力 `[BOS=2, "a", "b", " "]`（`[2, 3, 6, 7]`）に対して出力は `[PAD=1, "a", "b"]`（`[1, 3, 6]`、decode結果 `'<pad>ab'`）。以後の生成は BOS ではなく PAD で条件付けられる。調査時点で該当issueは未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** heal\_tokens returns the prompt unchanged for rows that need no healing.
- **修正・成立条件:** Rows without a healing candidate must be returned as given, without leaving BOS replaced by PAD or stripping trailing whitespace; \[2,3,6,7\] currently becomes \[1,3,6\].
- **数値確認:** Prompt \[BOS=2, 'a', 'b', ' '\] (\[2, 3, 6, 7\]) becomes \[PAD=1, 'a', 'b'\] (\[1, 3, 6\], '&lt;pad&gt;ab').
- **対照条件:** Original prompt preserves BOS=2 and trailing space token 7.
- **データ整合性:** output.txt asserts BOS absent, PAD placed at slot 0, and trailing space removed.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `transformers==5.24.1`（[出典](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/generation/utils.py#L3038-L3120)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
