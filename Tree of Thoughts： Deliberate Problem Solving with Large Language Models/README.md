# Tree of Thoughts: Deliberate Problem Solving with Large Language Models

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table `table:results_crosswords` の18セルのうち3セル（IO letter 38.7%、CoT word 15.6%、CoT game 1%）は、論文自身の分母（500 letters / 200 words / 20 games）の下で整数の成功数として到達しない可能性がある（GRIM 検査候補）。**

[原論文](https://arxiv.org/abs/2305.10601) · [一覧](../README.md)

ToT 論文（`arXiv:2305.10601v2`）の Sec. 5.1 は分母を固定する: テスト 20 ゲーム、各 5×5 = 25 letters / 10 words（合計 500 letters・200 words・20 games）、「three levels of success: the portion of correct letters (25 per game), words (10 per game), and games」。

1 桁で印刷された割合 p は、`p − 0.05 ≤ 100k/分母 ≤ p + 0.05` を満たす整数カウント k を要求する。次の 3 セルはそのままでは一致する整数 k が見当たらない:

| セル | 印刷値 | 厳密カウント | 窓 |
|---|---|---|---|
| IO letter | 38.7% | **193.5**/500 | [38.65, 38.75] に k/5 なし |
| CoT word | 15.6% | **31.2**/200 | [15.55, 15.65] に k/2 なし |
| CoT game | 1% | **0.2**/20 | [0.95, 1.05] に 5k なし |

制御として他 15 セルは全て厳密な整数カウント（CoT letter 40.6 = 203/500、ToT letter 78 = 390、ToT game 20% = 4/20、+best state game 35% = 7/20、+best state word 67.5% = 135/200 など）。本文中の「solving 4 out of 20 games」「solves 7/20 games」も表の game 列と一致する。

![Verification plot](verification.svg)

## 判定（Verdict）

- **判定:** `benchmark-bug-proven`（`formal_status: lean4-verified`）
- **誤りの命題:** `table:results_crosswords` の全割合は Sec. 5.1 の分母（500/200/20）における整数カウントの成功率である。
- **修正版の正の命題:** 15 セルは整数カウントで厳密に再現できるが、IO letter 38.7（193.5 letters）、CoT word 15.6（31.2 words）、CoT game 1（0.2 games）は丸め窓内に整数カウントが存在せず、記載の評価からは生じ得ない。

## 再現と検証資料

- 再現スクリプト: [repro.py](repro.py)（Python 3 標準ライブラリのみ、`fractions.Fraction` の厳密計算で決定的、全整数範囲を探索）
- 実行出力: [output.txt](output.txt)（18セル中3セル IMPOSSIBLE、15セル OK）
- 実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
- **形式検証（Lean 4）:** [ToTCrosswordsGRIM.lean](../formal/lean/ToTCrosswordsGRIM.lean)
