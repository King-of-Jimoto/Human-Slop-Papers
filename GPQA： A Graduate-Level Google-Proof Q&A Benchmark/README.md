# GPQA

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**同じ検証者（expert／non-expert）の精度が、Table 2 と Table 5 で6セルすべて食い違う。Table 3 のドメイン別内訳（件数合計 546）は Table 2 側を許容し、Table 5 側を排除する。**

[原論文](https://arxiv.org/abs/2311.12022) · [一覧](../README.md)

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
