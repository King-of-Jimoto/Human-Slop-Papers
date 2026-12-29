# GPQA

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**同じ検証者（expert／non-expert）の精度が、Table 2 と Table 5 で6セルすべて食い違う。Table 3 のドメイン別内訳（件数合計 546）は Table 2 側を許容し、Table 5 側を排除する。**

[原論文](https://arxiv.org/abs/2311.12022) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `High` | 未確認（未報告候補） | `stdlib` | [Lean 4](../formal/lean/GPQATableMismatch.lean) | `arXiv:2311.12022v1` |
<!-- AUTO-CASE-META:END -->

`arXiv:2311.12022v1` では、同じ3つの分割（extended 546問／main 448問／diamond 198問）についての expert・non-expert 検証者精度が2箇所に印刷されている。5ページの Table 2（`tab:split_acc`）と9ページの Table 5（`table:baselines`）である。

| 分割 | 検証者 | Table 2 | Table 5 | 差 |
| --- | --- | --- | --- | --- |
| Extended (546) | expert | 64.8 | 65.4 | +0.60 |
| Extended (546) | non-expert | 34.1 | 33.9 | −0.20 |
| Main (448) | expert | 71.9 | 72.5 | +0.60 |
| Main (448) | non-expert | 30.4 | 30.5 | +0.10 |
| Diamond (198) | expert | 81.3 | 81.2 | −0.10 |
| Diamond (198) | non-expert | 22.1 | 21.9 | −0.20 |

どちらが正しいかは、6ページの Table 3（`tab:domains`）が extended 集合をドメイン別に分解していることから extended 行について決着する。

- 件数: Biology 105 + Physics 227 + Chemistry 214 = **546**（Table 2 の extended 件数と一致）
- 件数重み付き expert 平均: `(105·66.7 + 227·57.3 + 214·72.0) / 546 = 64.8692`、ドメイン値の小数第1位丸めを考慮した許容幅は `[64.8192, 64.9192]` → **64.8 は到達可能、65.4 は排除**
- 件数重み付き non-expert 平均: `(105·43.2 + 227·32.5 + 214·31.4) / 546 = 34.1266`、許容幅 `[34.0766, 34.1766]` → **34.1 は到達可能、33.9 は排除**
- Table 3 の `Δ` 列（expert − non-expert）は 23.5・24.8・40.6 で自己整合

main・diamond 行には第三の表が存在しないため、そこでは2表の不一致のみを記す。本記録は観察可能な数値の食い違い候補のみを記す。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/GPQATableMismatch.lean)（6セルすべてが異なること、ドメイン件数合計が 546 であること、重み付き平均が丸め幅 `±0.05` に収まること、Table 2 の値が到達可能で Table 5 の値が排除されることを証明）

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 採点・表の相違候補（`benchmark-bug-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** In arXiv:2311.12022v1 the expert and non-expert validator accuracies printed for the extended (546), main (448) and diamond (198) sets agree between the counts table (Table 2) and the baseline table's human-validator rows (Table 5).
- **修正・成立条件:** All six cells differ, by +0.60, -0.20, +0.60, +0.10, -0.10 and -0.20 points; Table 3's domain breakdown, whose counts total the printed 546 and whose rounded accuracies force an extended-set mean in \[64.8192, 64.9192\] and \[34.0766, 34.1766\], admits Table 2's 64.8 and 34.1 and excludes Table 5's 65.4 and 33.9, so Table 5's two human-validator rows are the ones that disagree with the rest of the paper.
- **数値確認:** Table 2 and Table 5 disagree on all six validator cells: extended expert 64.8 vs 65.4, extended non-expert 34.1 vs 33.9, main expert 71.9 vs 72.5, main non-expert 30.4 vs 30.5, diamond expert 81.3 vs 81.2, diamond non-expert 22.1 vs 21.9.
- **対照条件:** Table 3 lists per-domain counts 105 + 227 + 214 = 546 and accuracies 66.7/57.3/72.0 (expert) and 43.2/32.5/31.4 (non-expert); with one-decimal rounding of those cells the extended-set value must lie in \[64.8192, 64.9192\] and \[34.0766, 34.1766\], which contains Table 2's 64.8 and 34.1 but excludes Table 5's 65.4 and 33.9.
- **データ整合性:** Exact fractions.Fraction recomputation of both domain-weighted means; Table 3's own delta column reproduces expert minus non-expert in all three domains (23.5, 24.8, 40.6), and the p.5 prose independently states 64.8% for the second expert validator.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/GPQATableMismatch.lean)
- **固定参照:** `arXiv:2311.12022v1`（[出典](https://arxiv.org/abs/2311.12022)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
