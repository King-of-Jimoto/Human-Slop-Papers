# XLNet: Generalized Autoregressive Pretraining for Language Understanding

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Abstract の「comparable settings で BERT に20タスク勝つ」は論文内の比較（最大18件、同条件では11件）と両立しない可能性がある。**

[原論文](https://arxiv.org/abs/1906.08237) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:1906.08237v2` |
<!-- AUTO-CASE-META:END -->

Yang et al. (`arXiv:1906.08237v2`) Abstract は "under comparable experiment settings, XLNet outperforms BERT on 20 tasks" と述べる。

1. **数え直し:** BERT と直接比較できる distinct task は Table 2 が2件、Table 3 が2件、Table 4 が6件（AG は BERT 欄が "-"）、Table 5 が8件（WNLI は dev 欄が "-"）で合計18件。評価タスク総数としては AG・WNLI を加えて20件になるが、この2件には論文内に BERT の比較値がない。
2. **対照条件:** 「comparable settings」を文字どおり取ると該当は §3.2 Table 1（同一の事前学習データ・ハイパーパラメータ）の11件のみで、全て XLNet が上回る。Table 2–5 の18件でも勝敗自体は正しい。§3.1 のデータ量合計 32.89B も一致する。
3. **修正:** 「all 11 tasks in the controlled comparison (Table 1), and all 18 tasks with a reported BERT comparison (Tables 2–5)」。既報: errata・先行指摘は検索で見つからなかった。

![Verification plot](verification.svg)

## 範囲と限界

印刷された数値・主張の内部不整合として記録し、実装や実験結果への影響は主張しない。不正の主張もしない。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** The abstract of arXiv:1906.08237v2 claims XLNet outperforms BERT on 20 tasks under comparable experiment settings.
- **修正・成立条件:** XLNet outperforms BERT on all 11 controlled-comparison tasks (Table 1) and on all 18 tasks with a reported BERT comparison (Tables 2-5). No author errata or prior note found. Formalization is out of scope because this is counting printed table entries.
- **数値確認:** Tasks with a reported BERT comparison: Table 2 = 2, Table 3 = 2, Table 4 = 6 (AG has no BERT entry), Table 5 = 8 (WNLI dev is '-'), total 18, not 20; under comparable settings (Table 1, same data/hyperparameters) it is 11.
- **対照条件:** XLNet does beat BERT on all 11 controlled Table 1 tasks and on all 18 compared tasks in Tables 2-5; the Section 3.1 data total 2.78+1.09+4.75+4.30+19.97=32.89B also checks out.
- **データ整合性:** Distinct tasks counted per table from the printed BERT columns; sub-metrics of one task (e.g. MNLI matched/mismatched) counted once.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:1906.08237v2`（[出典](https://arxiv.org/abs/1906.08237)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
