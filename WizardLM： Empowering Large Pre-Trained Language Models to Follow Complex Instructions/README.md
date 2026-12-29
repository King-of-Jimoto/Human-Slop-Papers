# WizardLM

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**greedy decoding 指定の条件下で、小数第2位の GSM8K 精度 30値中 24値が `k/1319` で表現不能。**

[原論文](https://arxiv.org/abs/2304.12244) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `High` | 未確認（未報告候補） | `stdlib` | [Lean 4](../formal/lean/WizardLMGRIM.lean) | `arXiv:2304.12244v3` |
<!-- AUTO-CASE-META:END -->

`arXiv:2304.12244`（最新v3で確認）は推論プロトコルとして greedy search を明記している。決定的な1回評価で GSM8K テストセット（1319問）の正解率を小数第2位に丸めると `k/1319` に一致するはずだが、GRIM検査では 30値中 **24値** がどの整数 `k` にも一致しない（例: `35.81` は `472/1319=35.7847%` と `473/1319=35.8605%` の間）。

残る6値は厳密に `k/1319` に一致する（例: `37.15 = 490/1319`）。単一分母 `N ≤ 20000` で全30値を説明する最小候補は `7822`（1319の倍数では `10552` 以上）であり、1319問の複数回平均であれば `n ≥ 8` が必要となる。本記録は観察可能な算術的不整合のみを記す。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/WizardLMGRIM.lean)（`35.81` がどの `k/1319` からも丸められないことと、対照の `37.15 = 490/1319` のみを証明。24/30 の集計は `repro.py` による）

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 採点・表の相違候補（`benchmark-bug-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** Every two-decimal GSM8K accuracy in arXiv:2304.12244 is attainable by the stated greedy-decoding evaluation on the 1,319-problem test set, i.e. rounds from k/1319 for some integer k.
- **修正・成立条件:** A single greedy pass can only report k/1319, and 24 of the 30 values (e.g. 35.81) match no integer k; all 30 would need a different denominator or an average over n &gt;= 8 passes, which the stated greedy protocol does not describe. How the values were produced is not established.
- **数値確認:** 24/30 two-decimal GSM8K values admit no integer k with round(100\*k/1319, 2) equal to printed value.
- **対照条件:** 6/30 sister values match k/1319 exactly (e.g., 37.15 = 490/1319 = 37.1494%).
- **データ整合性:** Exact rational GRIM sweep verifies smallest single-denominator candidate is 7822 (10552 for multiples of 1319).
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/WizardLMGRIM.lean)
- **固定参照:** `arXiv:2304.12244v3`（[出典](https://arxiv.org/abs/2304.12244)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
