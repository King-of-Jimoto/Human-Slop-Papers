# SimpleQA（openai/simple-evals）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**採点正規表現 `re.search(r"(A|B|C)", ...)` が単語応答の文字に誤一致し、判定が反転する。**

[対象コード](https://github.com/openai/simple-evals/blob/652c89d0ca9df547706735883097e9537d40dc47/simpleqa_eval.py#L125-L126) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | **`Critical`** | 未確認（未報告候補） | `stdlib` | [Lean 4](../formal/lean/SimpleQARegex.lean) | `openai/simple-evals@652c89d0ca9df547706735883097e9537d40dc47` |
<!-- AUTO-CASE-META:END -->

`openai/simple-evals`（commit `652c89d0`）の `simpleqa_eval.py` はプロンプト79行目で単語（`CORRECT`, `INCORRECT`, `NOT_ATTEMPTED`）、91行目で記号（`A`, `B`, `C`）を指示する食い違いを含む。さらに125行目の `re.search(r"(A|B|C)", grading_response)` は最初に見つかった1文字を取るため：

- `"CORRECT"` → `C` → `NOT_ATTEMPTED`
- `"INCORRECT"` → `C` → `NOT_ATTEMPTED`
- `"NOT_ATTEMPTED"` → `A` → **`CORRECT`**

9ケース中6ケースが反転する。調査時点で該当issueは未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/SimpleQARegex.lean)（`"CORRECT"` が `NOT_ATTEMPTED` に判定されることと、1文字入力を読む修正版のみを証明。他の入力は `repro.py` による）

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 採点・表の相違候補（`benchmark-bug-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** openai/simple-evals maps each grader reply to the grade that the reply states.
- **修正・成立条件:** The grade must be parsed as a whole token, not as the first A, B or C character anywhere in the reply; single-letter replies parse correctly while word replies such as 'CORRECT' are misgraded.
- **数値確認:** 6/9 probes invert: 'CORRECT'-&gt;NOT\_ATTEMPTED, 'INCORRECT'-&gt;NOT\_ATTEMPTED, 'NOT\_ATTEMPTED'-&gt;CORRECT.
- **対照条件:** Single-letter inputs 'A', 'B', 'C' map accurately (3/3 OK).
- **データ整合性:** output.txt tests all 9 word/prefixed/letter variants against the pinned regex logic.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/SimpleQARegex.lean)
- **固定参照:** `openai/simple-evals@652c89d0ca9df547706735883097e9537d40dc47`（[出典](https://github.com/openai/simple-evals/blob/652c89d0ca9df547706735883097e9537d40dc47/simpleqa_eval.py)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
