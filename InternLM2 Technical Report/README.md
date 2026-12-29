# InternLM2 Technical Report

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table 4 の `Ratio(%)` 列は `65 + 8 + 26 = 99` で、同じ表の `Total` が印刷する `100` に届かない。`2.17 / 24.40 = 8.893%` は `9` に丸められるため、原因は 2.17B 行の `8` 一箇所である。**

[原論文](https://arxiv.org/abs/2403.17297) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Medium` | 未確認（未報告候補） | `stdlib` | [Lean 4](../formal/lean/InternLM2Table4.lean) | `arXiv:2403.17297v1` |
<!-- AUTO-CASE-META:END -->

`arXiv:2403.17297v1` の14ページ Table 4（capability specific enhancement training のデータ構成）は、3カテゴリと `Total` の行に `Tokens(B)` と `Ratio(%)` の2列を並べる。記載値から比率を厳密に再計算した（`fractions.Fraction`）。

| カテゴリ | Tokens(B) | 厳密な比率 | 記載比率 | 差 |
| --- | --- | --- | --- | --- |
| Retrieved Stem Data | 15.97 | 65.4508% | 65 | −0.4508 |
| Retrieved Special Domain Data | 2.17 | **8.8934%** | **8** | **−0.8934** |
| Selected High Quality Data | 6.26 | 25.6557% | 26 | +0.3443 |
| Total | 24.40 | 100.0000% | 100 | — |

- `Tokens(B)` 列は `15.97 + 2.17 + 6.26 = 24.40` で、記載 `Total` と厳密に一致する。
- `Ratio(%)` 列は `65 + 8 + 26 = 99` で、記載 `Total` の `100` と一致しない。
- 3行の厳密な比率は常に合計 100% になるため、整数に丸めた3値も 100 にならなければならない。

行ごとに四捨五入（half-up）で確認すると、外れるのは1行だけである。

- 15.97B: `65.4508%` → 65（記載 65、一致）
- 2.17B: `8.8934%` → **9**（記載 8、1 の食い違い）
- 6.26B: `25.6557%` → 26（記載 26、一致）

2.17B 行を `9` に直すと `65 + 9 + 26 = 100` となり、記載 `Total` と一致する。入力側の丸めを考慮しても結論は変わらない。

`2.17` を `[2.165, 2.175]`、合計を `[24.395, 24.405]` の範囲で動かしても比率は `[8.8711%, 8.9158%]` に留まり、いずれも `9` に丸められる。本記録は観察可能な数値の食い違い候補のみを記す。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/InternLM2Table4.lean)（`Tokens(B)` 列が記載 `Total` と一致すること、`Ratio(%)` 列が 99 で `Total` の 100 と異なること、比率の分子が合計の 100% になること、2.17B 行の厳密比率が `1085/122` で `9` に丸められること、他2行が正しく丸められること、入力の丸めを許しても比率が `8.85%` を超えることを証明）

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 採点・表の相違候補（`benchmark-bug-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** In arXiv:2403.17297v1 the Ratio(%) column of Table 4 is consistent with its printed Total of 100, and the 2.17B row's 8% is the correctly rounded share of the printed 24.40B total.
- **修正・成立条件:** The printed ratios add up to 99 against a printed Total of 100, and the exact share of the 2.17B row is 1085/122 = 8.893443%, which rounds to 9 rather than 8; replacing that single cell with 9 makes the column sum to 100 while the Tokens(B) column already sums exactly to its printed total.
- **数値確認:** Table 4 prints Ratio(%) cells 65 + 8 + 26 = 99 against a printed Total of 100, and the 2.17B row prints 8 where 2.17/24.40 = 8.893443% rounds to 9.
- **対照条件:** The Tokens(B) column is exactly consistent with its printed Total (15.97 + 2.17 + 6.26 = 24.40) and the other two ratios do round correctly (65.4508% to 65, 25.6557% to 26), so one cell carries the defect.
- **データ整合性:** Exact fractions.Fraction shares; replacing the single cell with 9 restores 65 + 9 + 26 = 100, and an interval check over 2.17 in \[2.165, 2.175\] and the total in \[24.395, 24.405\] keeps the share in \[8.8711%, 8.9158%\], which still rounds to 9.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/InternLM2Table4.lean)
- **固定参照:** `arXiv:2403.17297v1`（[出典](https://arxiv.org/abs/2403.17297)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
