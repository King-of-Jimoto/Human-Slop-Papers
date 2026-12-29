# BIG-Bench Hard（lm-evaluation-harness）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`bbh_cot_fewshot` の抽出正規表現が末尾1文字を要求し、正しい応答を切り詰めて 0 点にする。**

[関連 #4720](https://github.com/EleutherAI/lm-evaluation-harness/issues/4720) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `High` | 既報・関連Issueあり | `stdlib` | [Lean 4](../formal/lean/BBHTruncation.lean) | `EleutherAI/lm-evaluation-harness@65a25f43a712bceced763bcb2a1e31e16936253f` |

> [!NOTE]
> **既報・関連 Issue あり:** このケースは上流リポジトリや先行議論で関連報告が確認されている既知の項目です。 関連リンク: [lm-evaluation-harness Issue #4720](https://github.com/EleutherAI/lm-evaluation-harness/issues/4720)
<!-- AUTO-CASE-META:END -->

`EleutherAI/lm-evaluation-harness`（commit `65a25f43`）の `bbh/cot_fewshot/_cot_fewshot_template_yaml:20-24` は `ignore_case` / `ignore_punctuation` がコメントアウトされ、正規表現 `(?<=the answer is )(.*)(?=.)` を使っている（`zeroshot` 側は正規化有効）。

正解 `123` に対し：

- `"So the answer is 123."` → `'123'`（1点）
- `"So the answer is 123"` → **`'12'`**（0点）
- `"So the answer is 123. "` → `'123.'`（0点）
- `"The answer is 123."` → `'[invalid]'`（0点）

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/BBHTruncation.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 採点・表の相違候補（`benchmark-bug-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** The bbh\_cot\_fewshot regex (?&lt;=the answer is )(.\*)(?=.) extracts the complete answer from a correct response regardless of trailing punctuation, whitespace, or capitalization.
- **修正・成立条件:** Extraction must capture the full answer up to the end of the text and then normalize case and punctuation, as the zeroshot template does; the current regex scores 'So the answer is 123.' as 1 but '...123', '...123. ' and 'The answer is 123.' as 0.
- **数値確認:** Only 'So the answer is 123.' scores 1; '123'-&gt;'12' (0), '123. '-&gt;'123.' (0), capitalized 'The answer is'-&gt;'\[invalid\]' (0).
- **対照条件:** Exact trailing period without whitespace matches gold '123' cleanly.
- **データ整合性:** output.txt checks all 4 punctuation/casing variants deterministically via stdlib re.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/BBHTruncation.lean)
- **固定参照:** `EleutherAI/lm-evaluation-harness@65a25f43a712bceced763bcb2a1e31e16936253f`（[出典](https://github.com/EleutherAI/lm-evaluation-harness/blob/65a25f43a712bceced763bcb2a1e31e16936253f/lm_eval/tasks/bbh/cot_fewshot/_cot_fewshot_template_yaml)）
- **上流・先行議論:** [lm-evaluation-harness Issue #4720](https://github.com/EleutherAI/lm-evaluation-harness/issues/4720)

</details>
<!-- AUTO-CASE-DETAILS:END -->
