# Gemma 3 Technical Report

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table 6（p.5）と Table 18（p.22）は同じ4モデルの LiveCodeBench と HiddenMath で全モデル分の数値が食い違い、MATH と GMMLU-Lite だけが桁毎に一致する。**

[原論文](https://arxiv.org/abs/2503.19786) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `High` | 未確認（未報告候補） | `stdlib` | [Lean 4](../formal/lean/Gemma3TableMismatch.lean) | `arXiv:2503.19786v1` |
<!-- AUTO-CASE-META:END -->

Gemma 3 チーム（`arXiv:2503.19786v1`）は、instruction fine-tuned（IT）モデルのゼロショット性能を Table 6 と Table 18 の両方に掲載している。Table 21 はベンチマーク毎のプロトコルが1つであることを定めており（LiveCodeBench: 8サンプル平均・サンプリング・ゼロショット、HiddenMath: accuracy・サンプリング・ゼロショット）、同一の（モデル、ベンチマーク）セルは両表で一致しなければならない。

1. **一致する列:** `MATH` と `GMMLU-Lite` は4モデルすべてで両表が桁毎に一致し、2つの表が同一の実行を記述していることを示す。
2. **食い違う列:** `LiveCodeBench` は全モデルで数値が食い違う（1B: `1.9` vs `5.0`、4B: `12.6` vs `23.0`、12B: `24.6` vs `32.0`、27B: `29.7` vs `39.0`）。最大乖離は4Bの `+10.4` ポイント、27Bでも `+9.3` ポイント。
3. **HiddenMath も不一致:** `15.8/43.0/54.5/60.3`（T6）対 `15.0/42.0/51.0/56.0`（T18）と全モデルで食い違う。

![Verification plot](verification.svg)

<details>
<summary>判定の要約（Verdict・日本語）</summary>

- **判定:** `benchmark-bug-proven`（`formal_status: lean4-verified`）
- **誤りの命題:** Table 6 と Table 18 は同一の（モデル、ベンチマーク、プロトコル）に対する同一の評価結果を報告している。
- **修正版の正の命題:** MATH と GMMLU-Lite は同一実行で整合するが、LiveCodeBench と HiddenMath の8セルは同一評価条件であれば少なくとも一方の表が食い違っている可能性がある（どちらの表が正しいか、評価条件の差異があるかは本記録の範囲外）。

</details>

## 再現と検証資料

- 再現スクリプト: [repro.py](repro.py)（Python 3 標準ライブラリのみ、`fractions.Fraction` の厳密計算で決定的）
- 実行出力: [output.txt](output.txt)（16セル中8個が一致・8個が不一致、最大乖離 `+10.4` ポイント）
- 実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
- **形式検証（Lean 4）:** [Gemma3TableMismatch.lean](../formal/lean/Gemma3TableMismatch.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 採点・表の相違候補（`benchmark-bug-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** Table 6 (p.5) and Table 18 (p.22) of arXiv:2503.19786v1 report the same evaluation results for the same (model, benchmark, protocol) cells of the instruction-tuned Gemma 3 models.
- **修正・成立条件:** Only MATH and GMMLU-Lite agree across the two tables; the LiveCodeBench and HiddenMath cells contradict for every model (up to 10.4 points), so at least one of the two tables is wrong for those 8 cells. Which table is correct is outside the scope of this record.
- **数値確認:** Table 6 vs Table 18 (IT models, zero-shot, one protocol per benchmark per Table 21): MATH and GMMLU-Lite agree digit-for-digit for all 4 models, but LiveCodeBench contradicts for every model (1.9/12.6/24.6/29.7 vs 5.0/23.0/32.0/39.0, largest gap +10.4 at 4B, +9.3 at 27B) and HiddenMath contradicts for every model (15.8/43.0/54.5/60.3 vs 15.0/42.0/51.0/56.0).
- **対照条件:** The MATH (48.0/75.6/83.8/89.0) and GMMLU-Lite (34.2/54.5/69.5/75.1) rows are identical across both tables for all 4 models, confirming the two tables report the same run and the mismatch is cell-specific rather than a wholesale table swap.
- **データ整合性:** Exact fractions.Fraction deltas per cell: 8 of 16 shared cells identical, 8 contradictory; each delta is an exact rational (e.g. 39.0 - 29.7 = 93/10 = +9.3 points).
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/Gemma3TableMismatch.lean)
- **固定参照:** `arXiv:2503.19786v1`（[出典](https://arxiv.org/abs/2503.19786)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
