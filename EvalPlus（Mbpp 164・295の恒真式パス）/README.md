# EvalPlus

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`exact_match = exact_match or True` の恒真式により、`Mbpp/164` は常に合格する。**

[対象コード](https://github.com/evalplus/evalplus/blob/26d6d00bb1fd0fa37f39c99d5290da67891d1c5e/evalplus/eval/__init__.py#L162-L165) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | **`Critical`** | 未確認（未報告候補） | `stdlib` | [Lean 4](../formal/lean/EvalPlusTautology.lean) | `evalplus@26d6d00bb1fd0fa37f39c99d5290da67891d1c5e` |
<!-- AUTO-CASE-META:END -->

`evalplus/evalplus`（commit `26d6d00b`）の `evalplus/eval/__init__.py:162-163` は `Mbpp/164`（`are_equivalent`）に対して `exact_match = exact_match or True` を評価しており、常に `True` を返す。同ブロック165行目の `Mbpp/295`（`sum_div`）も `exact_match = exact_match or out == 0` のため、常に `0` を返す実装が全テストを通過する。

調査時点で該当issueは未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py)（ロジック最小反例） · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/EvalPlusTautology.lean)（`Mbpp/164` の `exact_match or True` が常に真になることのみを証明。`Mbpp/295` は対象外で、`repro.py` で確認）

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 採点・表の相違候補（`benchmark-bug-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** EvalPlus's special oracles for Mbpp/164 and Mbpp/295 pass a solution only when its output is correct.
- **修正・成立条件:** The pass flag must not be OR-ed with a condition that ignores correctness: Mbpp/164 must keep exact\_match as computed, and Mbpp/295 must not accept a constant 0 through out == 0.
- **数値確認:** Mbpp/164 returns True for exact\_match=False; Mbpp/295 returns True for exact\_match=False, out=0.
- **対照条件:** Mbpp/295 with out=1 returns False (properly rejected).
- **データ整合性:** Logic mirror reproduces pinned evalplus/eval/\_\_init\_\_.py:162-165 with assertions.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/EvalPlusTautology.lean)
- **固定参照:** `evalplus@26d6d00bb1fd0fa37f39c99d5290da67891d1c5e`（[出典](https://github.com/evalplus/evalplus/blob/26d6d00bb1fd0fa37f39c99d5290da67891d1c5e/evalplus/eval/__init__.py)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
