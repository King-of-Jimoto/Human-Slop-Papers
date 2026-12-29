# Mistral 7B

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table 2 キャプションの「全指標で Llama 2 13B を上回る」という記述が、同表の NQ 列（28.8 vs 29.0）と食い違っている可能性がある。**

[原論文](https://arxiv.org/abs/2310.06825) · [一覧](../README.md)

`arXiv:2310.06825`（最新v1）の Table 2 キャプションは `Mistral outperforms Llama 2 13B on all metrics` と述べているが、同じ表の NQ（Natural Questions）列は Mistral 7B **`28.8`**（`144/5`）に対し Llama 2 13B **`29.0`**（`29`、著者自身が最大値として太字表記）である。他の11指標はすべて Mistral 側が上回る。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/Mistral7BTable2.lean)（NQ の `28.8 < 29.0` が「全指標で上回る」記述と食い違うことと、MMLU のみの対照を検査。残りの指標の比較は `repro.py` による）
