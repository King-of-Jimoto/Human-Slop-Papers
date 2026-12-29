# SynthID Text Watermark（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**assisted decoding の棄却ドラフトが状態付き透かし履歴を汚染し、生成出力と一致しない n-gram 文脈へずれる。**

[既報 #50051](https://github.com/huggingface/transformers/issues/50051) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `High` | 既報・関連Issueあり | `external-data` | スクリプト中心 | `transformers==5.24.1` |

> [!NOTE]
> **既報・関連 Issue あり:** このケースは上流リポジトリや先行議論で関連報告が確認されている既知の項目です。 関連リンク: [transformers Issue #50051](https://github.com/huggingface/transformers/issues/50051)
<!-- AUTO-CASE-META:END -->

Transformers 5.24.1 の `SynthIDTextWatermarkLogitsProcessor` は呼び出し毎に n-gram 文脈履歴を進めるが、assisted decoding ではドラフト検証と候補生成が同じインスタンスを共有する。最小再現（6トークン生成）で通常デコードは `num_calls=6`（最終文脈 `[20, 10, 26, 18]`）に対し、assisted では `num_calls=13`（最終文脈 `[19, 19, 8, 23]` は出力 `[30, 6, 19, 8, 23, 23]` に現れない並び）となる。

既報 issue #50051（closed、5.24.1時点では未ガード）。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** SynthID watermarking keeps the same n-gram context history under assisted decoding as under plain decoding, with one update per generated token.
- **修正・成立条件:** Stateful processor history must advance only for committed tokens; for 6 generated tokens plain decoding makes 6 processor calls, while assisted decoding makes 13 and ends with a context that never occurs in its output.
- **数値確認:** For 6 generated tokens, plain decoding makes 6 processor calls and assisted decoding 13; the assisted final context \[19,19,8,23\] never occurs in the output \[30,6,19,8,23,23\].
- **対照条件:** Non-assisted decoding records exactly 1 call per generated token with exact suffix context.
- **データ整合性:** output.txt logs generated ids, processor call counts, and post-generation n-gram context.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `transformers==5.24.1`（[出典](https://github.com/huggingface/transformers/issues/50051)）
- **上流・先行議論:** [transformers Issue #50051](https://github.com/huggingface/transformers/issues/50051)

</details>
<!-- AUTO-CASE-DETAILS:END -->
