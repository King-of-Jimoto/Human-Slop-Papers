# Tree of Thoughts: Deliberate Problem Solving with Large Language Models

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table `table:results_crosswords` の18セルのうち3セル（IO letter 38.7%、CoT word 15.6%、CoT game 1%）は、論文自身の分母（500 letters / 200 words / 20 games）の下で整数の成功数として到達しない可能性がある（GRIM 検査候補）。**

[原論文](https://arxiv.org/abs/2305.10601) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `High` | 未確認（未報告候補） | `stdlib` | [Lean 4](../formal/lean/ToTCrosswordsGRIM.lean) | `arXiv:2305.10601v2` |
<!-- AUTO-CASE-META:END -->

ToT 論文（`arXiv:2305.10601v2`）の Sec. 5.1 は分母を固定する: テスト 20 ゲーム、各 5×5 = 25 letters / 10 words（合計 500 letters・200 words・20 games）、「three levels of success: the portion of correct letters (25 per game), words (10 per game), and games」。

1 桁で印刷された割合 p は、`p − 0.05 ≤ 100k/分母 ≤ p + 0.05` を満たす整数カウント k を要求する。次の 3 セルはそのままでは一致する整数 k が見当たらない:

| セル | 印刷値 | 厳密カウント | 窓 |
|---|---|---|---|
| IO letter | 38.7% | **193.5**/500 | [38.65, 38.75] に k/5 なし |
| CoT word | 15.6% | **31.2**/200 | [15.55, 15.65] に k/2 なし |
| CoT game | 1% | **0.2**/20 | [0.95, 1.05] に 5k なし |

制御として他 15 セルは全て厳密な整数カウント（CoT letter 40.6 = 203/500、ToT letter 78 = 390、ToT game 20% = 4/20、+best state game 35% = 7/20、+best state word 67.5% = 135/200 など）。本文中の「solving 4 out of 20 games」「solves 7/20 games」も表の game 列と一致する。

![Verification plot](verification.svg)

<details>
<summary>判定の要約（Verdict・日本語）</summary>

- **判定:** `benchmark-bug-proven`（`formal_status: lean4-verified`）
- **誤りの命題:** `table:results_crosswords` の全割合は Sec. 5.1 の分母（500/200/20）における整数カウントの成功率である。
- **修正版の正の命題:** 15 セルは整数カウントで厳密に再現できるが、IO letter 38.7（193.5 letters）、CoT word 15.6（31.2 words）、CoT game 1（0.2 games）は丸め窓内に整数カウントが存在せず、記載の評価からは生じ得ない。

</details>

## 再現と検証資料

- 再現スクリプト: [repro.py](repro.py)（Python 3 標準ライブラリのみ、`fractions.Fraction` の厳密計算で決定的、全整数範囲を探索）
- 実行出力: [output.txt](output.txt)（18セル中3セル IMPOSSIBLE、15セル OK）
- 実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
- **形式検証（Lean 4）:** [ToTCrosswordsGRIM.lean](../formal/lean/ToTCrosswordsGRIM.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 採点・表の相違候補（`benchmark-bug-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** Every percentage in arXiv:2305.10601v2 Table table:results\_crosswords is the success rate of an integer count of correct letters (out of 500), words (out of 200), or games (out of 20) as fixed by Sec. 5.1.
- **修正・成立条件:** Fifteen of the eighteen cells are exact integer counts under the 500/200/20 denominators, but IO letter 38.7 (=193.5 letters), CoT word 15.6 (=31.2 words), and CoT game 1 (=0.2 games) are unattainable by any integer count within the 1-decimal rounding window, so those three cells cannot come from the stated evaluation.
- **数値確認:** Under the paper's own denominators (Sec. 5.1: 20 games, 10 words/game = 200, 25 letters/game = 500), three cells of table:results\_crosswords admit no integer success count: IO letter 38.7% -&gt; 193.5/500 (window \[38.65,38.75\] contains no multiple of 1/5), CoT word 15.6% -&gt; 31.2/200 (window \[15.55,15.65\] contains no multiple of 1/2), CoT game 1% -&gt; 0.2/20 (window \[0.95,1.05\] contains no multiple of 5).
- **対照条件:** The other 15 cells are all attainable with exact integer counts: CoT letter 40.6=203/500, ToT 78=390, +best state 82.4=412, -prune 65.4=327, -backtrack 54.6=273; words 14=28, 60=120, 67.5=135, 41.5=83, 20=40; games 0=0, 20=4, 35=7, 5=1, 5=1. The text independently confirms ToT 'solving 4 out of 20 games' (=20%) and +best state 'solves 7/20 games' (=35%).
- **データ整合性:** All 18 cells checked with exact fractions.Fraction arithmetic against the closed rounding window \[p-0.05, p+0.05\]; the count for each impossible cell is exactly 387/2, 156/5, and 1/5 respectively (non-integer with reduced denominators 2, 5, 5); count search covers the full integer range \[0, denominator\].
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/ToTCrosswordsGRIM.lean)
- **固定参照:** `arXiv:2305.10601v2`（[出典](https://arxiv.org/abs/2305.10601)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
