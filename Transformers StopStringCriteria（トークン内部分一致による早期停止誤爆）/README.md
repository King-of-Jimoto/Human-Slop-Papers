# Transformers StopStringCriteria（トークン内部分一致による早期停止誤爆）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**末尾一致だけでなく最新トークン内部に停止文字列が含まれるだけで即時停止する（`'Unavailable'`＋`['b']` 等で偽陽性停止）。**

[実装の参照元](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/generation/stopping_criteria.py#L413) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `High` | 未確認（未報告候補） | `external-data` | スクリプト中心 | `transformers==5.24.1` |
<!-- AUTO-CASE-META:END -->

Transformers 5.24.1 の `generation/stopping_criteria.py:413-420` は、バイトレベルトークナイザ向け停止文字列判定で `overlap = min(i + 1, len(stop_string))` と計算しつつ `i + 1 == overlap`（トークン末尾または先頭整列）を確認していない。

- **`Unavailable` に `stop_strings=["b"]`**: 末尾は `e` で `"b"` で終わらないにもかかわらず、`StopStringCriteria` は **`True`（即時停止）**を返す。
- **`stop_now` に `stop_strings=["stop"]`**: 末尾は `"stop"` ではないのに **`True`** を返す。
- **対照**: 実際に `"b"` で終わる `"cab"` は `True`、`"b"` を含まない `"world"` は `False`。

`generate(stop_strings=...)` 経由でバイトレベルトークナイザ全般に到達し、文字がトークン内部に現れただけで生成が途中で打ち切られる。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** StopStringCriteria only stops generation when the decoded text ends with one of the configured stop\_strings.
- **修正・成立条件:** stopping\_criteria.py:415 must require i + 1 == overlap (or suffix alignment at token end) before recording a match; clamping overlap = min(i + 1, len(stop\_string)) treats any mid-token occurrence (e.g., 'b' inside 'Unavailable') as an immediate stop.
- **数値確認:** 'HelloUnavailable' (endswith('b')=False) triggers StopStringCriteria(\['b'\])=True; 'Hellostop\_now' (endswith('stop')=False) triggers StopStringCriteria(\['stop'\])=True.
- **対照条件:** 'Hellocab' (endswith('b')=True) returns True; 'Helloworld' (endswith('b')=False) returns False.
- **データ整合性:** output.txt records decoded text, exact str.endswith ground truth, and StopStringCriteria output across all 4 offline test cases.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `transformers==5.24.1`（[出典](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/generation/stopping_criteria.py#L413)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
