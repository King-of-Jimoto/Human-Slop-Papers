# Gemma 2

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Gemma-2 2B の `Average (8)` 記載値 `50.0` は、同表の8スコア平均 `50.125` から丸めて到達できない。**

[原論文](https://arxiv.org/abs/2408.00118) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Medium` | 未確認（未報告候補） | `stdlib` | [Lean 4](../formal/lean/Gemma2TableAverage.lean) | `arXiv:2408.00118v3` |
<!-- AUTO-CASE-META:END -->

`arXiv:2408.00118`（最新v3で確認）の表に並ぶ8ベンチマーク値を合算すると Gemma-2 2B は `401.0`、厳密平均は **`50.125`** である。各入力の丸め幅 `±0.05` を考慮しても平均の区間は `[50.075, 50.175]` となり、小数第1位への丸め結果は `50.1`（`50.0` には届かない）。

同一行の他6モデル列はすべて `[mean-0.05, mean+0.05]` に収まる。本記録は観察可能な数値の食い違い候補のみを記す。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/Gemma2TableAverage.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 採点・表の相違候補（`benchmark-bug-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** The Average (8) value 50.0 printed for Gemma-2 2B in arXiv:2408.00118 is the mean of its eight listed benchmark scores.
- **修正・成立条件:** The listed scores sum to 401.0 (mean 50.125, rounding interval \[50.075, 50.175\]), so the cell cannot round to 50.0 if the listed scores are correct; the other six columns of the row are consistent.
- **数値確認:** Gemma-2 2B sum=401 over 8 scores -&gt; exact mean 50.125 (rounding interval \[50.075, 50.175\]), printed 50.0.
- **対照条件:** All 6 sibling models in the same row satisfy \[mean-0.05, mean+0.05\] exactly.
- **データ整合性:** Exact fractions.Fraction mean and rounding-interval check across all 7 columns.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/Gemma2TableAverage.lean)
- **固定参照:** `arXiv:2408.00118v3`（[出典](https://arxiv.org/abs/2408.00118)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
