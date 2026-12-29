# Llama 2

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table 4 の `Math` 列（GSM8KとMATHの平均と定義）に、7B・13B のみ GSM8K 単体値が入っている。**

[原論文](https://arxiv.org/abs/2307.09288) · [一覧](../README.md)

`arXiv:2307.09288`（v1・最新v2の両方で一致）の本文定義では、Table 4 の `Math` 列は GSM8K（8-shot）と MATH（4-shot）の平均値である。

同じ論文の付録値から計算した平均と Table 4 記載値を照合すると、他10/12行は許容差 `0.05` 以内で一致するが、Llama 2 7B と 13B だけ一致しない：

- Llama 2 7B: 計算平均 `8.55`（GSM8K `14.6`, MATH `2.5`）に対し記載 **`14.60`**（差 `+6.05`）
- Llama 2 13B: 計算平均 `16.30`（GSM8K `28.7`, MATH `3.9`）に対し記載 **`28.70`**（差 `+12.40`）

同一表の `Code` 列（HumanEval・MBPP 平均）は全Llama 2行で一致する。本記録は観察可能な数値の食い違い候補のみを記す。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/Llama2Table4.lean)（Llama 2 7B の記載値 `14.6` が平均 `8.55` の許容差外であることと、対照の MPT 7B のみを証明。13B と他の行は `repro.py` による）
