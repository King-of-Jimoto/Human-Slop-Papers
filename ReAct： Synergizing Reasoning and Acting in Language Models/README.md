# ReAct: Synergizing Reasoning and Acting in Language Models

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**§3.3 の人手エラー分析は各手法・正誤各50件（計200件）と書かれるが、Table 2 の ReAct Failure 欄 47% / 23% / 29% は分母50ではあり得ず、合計も99%である可能性がある。**

[原論文](https://arxiv.org/abs/2210.03629) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Medium` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:2210.03629v3` |
<!-- AUTO-CASE-META:END -->

Yao et al. (`arXiv:2210.03629v3`) §3.3 は HotpotQA の軌跡を ReAct と CoT のそれぞれから正解50件・不正解50件（計200件）抽出して人手分析したと書く。したがって Table 2 の各欄の分母は50のはずである。

1. **数値反例:** 分母50では1件がちょうど2%なので、整数%は偶数しかあり得ない（丸め誤差もゼロ）。ところが ReAct Failure 欄は Reasoning error 47%、Search result error 23%、Hallucination 0%、Label ambiguity 29% と奇数が3つあり、合計も99%で100%にならない。47/23/0/29 を整数%への丸めで得られ件数合計が分母に一致する分母は最小でも78で、50は含まれない。
2. **対照条件:** 同じ Table 2 の CoT Failure 欄 16/56/28% は 8/28/14件（分母50）で合計100%、Success 欄も両手法とも偶数で合計100%。分母50という読み自体は正しく、ReAct Failure 欄だけが外れている。
3. **副次的指摘:** 要旨の WebShop「10%」は Table 4 の模倣・RL 手法（29.1/28.7）との差では10.9〜11.3ポイントで、Act 30.1 との差9.9でのみ10になる。比較対象の書き方と数値がずれている可能性がある。

抽出件数と%のどちらが誤りかは論文内からは決められないため、「両立しない」という形で記録する。

![Verification plot](verification.svg)

## 範囲と限界

表の分母と%の不両立の指摘であり、手法の結論への影響は主張しない。既報・errata は検索で見つからなかった（合計99%を丸めと説明する二次解説はあるが、分母50では丸めで奇数は出ない）。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** In arXiv:2210.03629v3, Table 2 ReAct failure shares 47/23/0/29 percent come from the 50 incorrect trajectories stated in Section 3.3.
- **修正・成立条件:** The stated denominator (50) and the printed ReAct failure percentages cannot both hold; either the sample size or the percentages need correction. Formalization is out of scope: this is denominator arithmetic.
- **数値確認:** Section 3.3 states 50 correct and 50 incorrect trajectories per method (200 total), so each Table 2 column has denominator 50 and integer percentages must be even. The ReAct failure column prints 47/23/0/29 percent, three odd values summing to 99 percent; the smallest denominator compatible with those rounded shares is 78, not 50.
- **対照条件:** The CoT failure column 16/56/28 percent equals 8/28/14 of 50 and sums to 100 percent; both success columns are even and sum to 100 percent.
- **データ整合性:** Stdlib integer arithmetic on the printed percentages and stated sample sizes; no external data. Which of the count or the percentages is wrong cannot be decided from the paper alone.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:2210.03629v3`（[出典](https://arxiv.org/abs/2210.03629)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
