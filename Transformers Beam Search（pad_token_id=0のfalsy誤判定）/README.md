# Transformers Beam Search（`pad_token_id=0` の falsy 誤判定）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`pad_token_id=0` が 0次元テンソルとして falsy 評価され、終了済み系列が PAD ではなく EOS で埋められる。**

[参照実装](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/generation/utils.py#L3680) · [既報 #50857](https://github.com/huggingface/transformers/issues/50857) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `Medium` | 既報・関連Issueあり | `external-data` | [Lean 4](../formal/lean/BeamPadFalsy.lean) | `transformers==5.24.1` |

> [!NOTE]
> **既報・関連 Issue あり:** このケースは上流リポジトリや先行議論で関連報告が確認されている既知の項目です。 関連リンク: [transformers Issue #50857](https://github.com/huggingface/transformers/issues/50857)
<!-- AUTO-CASE-META:END -->

Transformers 5.24.1 の `generation/utils.py:3680` は `output_fill_value = pad_token_id or eos_token_id[0] ...` と評価する。`bool(torch.tensor(0))` が `False` になるため、`pad_token_id=0, eos_token_id=2` の最小検証では早期終了した行0が `[1, 2, 2, 2, 2]`（EOS 埋め）になる。

対照の `pad_token_id=7` では `[1, 2, 7, 7, 7]` と正しく埋まる。既報 issue #50857（closed）。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/BeamPadFalsy.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** Transformers beam search pads finished sequences with pad\_token\_id whenever it is set, including pad\_token\_id=0.
- **修正・成立条件:** The fill value must be chosen by an explicit None check; `pad_token_id or eos_token_id[0]` treats a tensor 0 as unset and fills with EOS, while pad\_token\_id=7 pads correctly.
- **数値確認:** With pad\_token\_id=0 and eos\_token\_id=2, early-finished row0 becomes \[1,2,2,2,2\] (trailing EOS=2 instead of PAD=0).
- **対照条件:** With pad\_token\_id=7, identical beam run produces \[1,2,7,7,7\] as expected.
- **データ整合性:** output.txt records sequences and beam\_indices for both pad\_token\_id=0 and pad\_token\_id=7.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/BeamPadFalsy.lean)
- **固定参照:** `transformers==5.24.1`（[出典](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/generation/utils.py#L3680)）
- **上流・先行議論:** [transformers Issue #50857](https://github.com/huggingface/transformers/issues/50857)

</details>
<!-- AUTO-CASE-DETAILS:END -->
