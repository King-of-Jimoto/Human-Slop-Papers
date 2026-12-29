# Chinchilla（Training Compute-Optimal Large Language Models）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table A3（付録D.3）の Approach 3 ブロックにある 175B 行の FLOPs `1.26e+24` は、同じ行の 12.0 Trillion トークンが要求する `6ND = 1.26e+25` の 10 分の 1 であり、しかもモデルサイズに対する FLOPs 列の単調増加を破っている。**

[原論文](https://arxiv.org/abs/2203.15556) · [一覧](../README.md)

`arXiv:2203.15556v1` の Table 3（本文 §3.2 の `tab:compute`、Approach 1）と Table A3（付録D.3 の `tab:compute23`、Approach 2・3）、および 8 ページ本文の記述から、記載されているパラメータ数と学習トークン数で `6ND` を再計算した。

- Approach 3・175B: 記載 `1.26e+24` FLOPs／`12.0` Trillion トークン。`6 * 175e9 * 12.0e12 = 1.26e+25` なので比率 `0.1000`（10 倍の過小）。
- 同ブロックの他 8 行は比率 `0.9963`〜`1.0424` に収まる。Approach 2 の 9 行も `0.9893`〜`1.0067`。
- そのため記載された Approach 3 の FLOPs 列は 67B の `1.71e+24` から 175B の `1.26e+24` へ**減少**し、計算最適フロンティアの単調性を破る。

さらに 8 ページ本文は同じモデルサイズについて Table 3 と異なる値を述べている。

- 175B: 本文 `4.41e+24` FLOPs／`4.2` Trillion トークン（この組は `6ND` と厳密に一致）に対し、Table 3 は `3.85e+24`／`3.7` Trillion。差は FLOPs `+14.55%`、トークン数 `+13.51%`。
- 280B: 本文は「およそ `10^25`」FLOPs／`6.8` Trillion トークン、Table 3 は `9.90e+24`／`5.9` Trillion。トークン数で `+15.25%`。

本記録は観察可能な数値の食い違い候補のみを記す（どの版が正しいかの断定はしない）。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/ChinchillaTableA3.lean)（175B セルの比率が `1/10` であること、12.0 Trillion 以上なら `10 * 記載FLOPs <= 6ND` となること、他 8 行が ±5% 以内であること、67B→175B で列が減少すること、8 ページ本文の 175B 組が厳密に `6ND` であること、本文と Table 3 の差が 13.5%・15.3% を超えることを証明）
