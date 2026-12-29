# Mistral 7B

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table 2 キャプションの「全指標で Llama 2 13B を上回る」という記述が、同表の NQ 列（28.8 vs 29.0）と食い違っている可能性がある。**

[原論文](https://arxiv.org/abs/2310.06825) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `High` | 未確認（未報告候補） | `stdlib` | [Lean 4](../formal/lean/Mistral7BTable2.lean) | `arXiv:2310.06825v1` |
<!-- AUTO-CASE-META:END -->

`arXiv:2310.06825`（最新v1）の Table 2 キャプションは `Mistral outperforms Llama 2 13B on all metrics` と述べているが、同じ表の NQ（Natural Questions）列は Mistral 7B **`28.8`**（`144/5`）に対し Llama 2 13B **`29.0`**（`29`、著者自身が最大値として太字表記）である。他の11指標はすべて Mistral 側が上回る。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/Mistral7BTable2.lean)（NQ の `28.8 < 29.0` が「全指標で上回る」記述と食い違うことと、MMLU のみの対照を検査。残りの指標の比較は `repro.py` による）

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 採点・表の相違候補（`benchmark-bug-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** Mistral 7B outperforms Llama 2 13B on all metrics reported in Table 2 of arXiv:2310.06825.
- **修正・成立条件:** Mistral 7B is higher on 11 of the 12 Table 2 metrics but lower on Natural Questions (28.8 vs 29.0), so the caption needs that exception.
- **数値確認:** Natural Questions (NQ): Mistral 7B = 28.8 (144/5) vs Llama 2 13B = 29.0 (29, bolded as column best).
- **対照条件:** Other 11/12 metrics in Table 2 favor Mistral 7B.
- **データ整合性:** Exact fractions.Fraction comparison across all 12 metrics in Table 2.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/Mistral7BTable2.lean)
- **固定参照:** `arXiv:2310.06825v1`（[出典](https://arxiv.org/abs/2310.06825)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
