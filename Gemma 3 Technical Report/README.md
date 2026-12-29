# Gemma 3 Technical Report

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table 6（p.5）と Table 18（p.22）は同じ4モデルの LiveCodeBench と HiddenMath で全モデル分の数値が食い違い、MATH と GMMLU-Lite だけが桁毎に一致する。**

[原論文](https://arxiv.org/abs/2503.19786) · [一覧](../README.md)

Gemma 3 チーム（`arXiv:2503.19786v1`）は、instruction fine-tuned（IT）モデルのゼロショット性能を Table 6 と Table 18 の両方に掲載している。Table 21 はベンチマーク毎のプロトコルが1つであることを定めており（LiveCodeBench: 8サンプル平均・サンプリング・ゼロショット、HiddenMath: accuracy・サンプリング・ゼロショット）、同一の（モデル、ベンチマーク）セルは両表で一致しなければならない。

1. **一致する列:** `MATH` と `GMMLU-Lite` は4モデルすべてで両表が桁毎に一致し、2つの表が同一の実行を記述していることを示す。
2. **食い違う列:** `LiveCodeBench` は全モデルで数値が食い違う（1B: `1.9` vs `5.0`、4B: `12.6` vs `23.0`、12B: `24.6` vs `32.0`、27B: `29.7` vs `39.0`）。最大乖離は4Bの `+10.4` ポイント、27Bでも `+9.3` ポイント。
3. **HiddenMath も不一致:** `15.8/43.0/54.5/60.3`（T6）対 `15.0/42.0/51.0/56.0`（T18）と全モデルで食い違う。

![Verification plot](verification.svg)

## 判定（Verdict）

- **判定:** `benchmark-bug-proven`（`formal_status: lean4-verified`）
- **誤りの命題:** Table 6 と Table 18 は同一の（モデル、ベンチマーク、プロトコル）に対する同一の評価結果を報告している。
- **修正版の正の命題:** MATH と GMMLU-Lite は同一実行で整合するが、LiveCodeBench と HiddenMath の8セルは同一評価条件であれば少なくとも一方の表が食い違っている可能性がある（どちらの表が正しいか、評価条件の差異があるかは本記録の範囲外）。

## 再現と検証資料

- 再現スクリプト: [repro.py](repro.py)（Python 3 標準ライブラリのみ、`fractions.Fraction` の厳密計算で決定的）
- 実行出力: [output.txt](output.txt)（16セル中8個が一致・8個が不一致、最大乖離 `+10.4` ポイント）
- 実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
- **形式検証（Lean 4）:** [Gemma3TableMismatch.lean](../formal/lean/Gemma3TableMismatch.lean)
