# The Llama 3 Herd of Models

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table 5（§3.3.4）の Faulty GPU 行は `148/419 = 35.322%` を `30.1%` と誤印刷し、%列の合計を `94.9%` に、本文の GPU占有率を真の `63.962%` ではなく `58.7%` にしている。**

[原論文](https://arxiv.org/abs/2407.21783) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Medium` | 既報・関連Issueあり | `stdlib` | [Lean 4](../formal/lean/Llama3Table5.lean) | `arXiv:2407.21783v3` |

> [!NOTE]
> **既報・関連 Issue あり:** このケースは既報または関連議論がある項目として分類されています。
<!-- AUTO-CASE-META:END -->

Meta Llama 3 チーム（`arXiv:2407.21783v3`）は §3.3.4（p.12）で「466回のジョブ中断のうち47回は計画的メンテナンス、残る **419回** が予期しない中断であり Table 5 に分類される」と述べ、Table 5 に18行の原因別の中断回数と割合を掲載する。

1. **回数列は本文と整合:** 割合列の分母である中断回数の合計はちょうど `419` であり、18行中**17行**が印刷精度（0.1%）で `count/419` と一致する。
2. **Faulty GPU 行の数値ずれ:** `Faulty GPU` 行だけが `148/419 = 35.322%` であるべき所を `30.1%` と印刷している（ずれ `-5.222` ポイント）。このため割合列の合計は `94.9%` となり、100% にならない。
3. **本文の数値も波及:** 本文の「GPU issues ... accounting for **58.7%** of all unexpected issues」は誤った印刷セルの GPU 行の合計（`17.2+4.5+4.1+1.4+1.4+30.1 = 58.7`）に一致し、回数列からは `268/419 = 63.962%` となる。回数列と割合列は同時に正しくあり得ない。

![Verification plot](verification.svg)

<details>
<summary>判定の要約（Verdict・日本語）</summary>

- **判定:** `benchmark-bug-proven`（`formal_status: lean4-verified`）
- **誤りの命題:** Table 5 の割合列は各原因の `回数/419` を0.1%精度で表したものである（および本文の GPU占有率 58.7%）。
- **修正版の正の命題:** 回数列が正しければ Faulty GPU は `35.3%`、GPU系合計は `63.96%` となり、割合列は100%に合計する。`30.1%` と `58.7%` は回数列と両立しない（17行は一致するため、単一分類の組替えでは説明できない）。

</details>

## 再現と検証資料

- 再現スクリプト: [repro.py](repro.py)（Python 3 標準ライブラリのみ、`fractions.Fraction` の厳密計算で決定的）
- 実行出力: [output.txt](output.txt)（18行の検証、違反は Faulty GPU のみ、`94.9%` 合計、`268/419 = 63.962%`）
- 実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
- **形式検証（Lean 4）:** [Llama3Table5.lean](../formal/lean/Llama3Table5.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 採点・表の相違候補（`benchmark-bug-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** Table 5's '% of Interruptions' column equals each cause's interruption count divided by 419 at the printed precision, and GPU issues account for 58.7% of all unexpected interruptions (arXiv:2407.21783v3 Sec. 3.3.4).
- **修正・成立条件:** With the counts as printed, the Faulty GPU row must be 35.3% (not 30.1%), the % column sums to 100%, and the GPU share is 268/419 = 63.962%; the printed 30.1% and the prose 58.7% cannot both hold with the count column, and 17 of 18 rows are already consistent so no single reclassification explains the mismatch.
- **数値確認:** Table 5 interruption counts sum to exactly 419 and 17/18 rows match count/419 at 0.1% precision, but Faulty GPU prints 30.1% instead of 148/419 = 35.322% (-5.222 pp), so the % column sums to 94.9%; the prose GPU share 58.7% equals the sum of the wrong printed GPU cells while the counts give 268/419 = 63.962%.
- **対照条件:** The other 17 rows (GPU HBM3 Memory 17.2 vs 17.184, Software Bug 12.9 vs 12.888, ..., System Memory 0.5 vs 0.477) all satisfy |count/419 - printed| &lt;= 0.05, isolating the defect to the single Faulty GPU cell.
- **データ整合性:** Exact fractions.Fraction arithmetic over all 18 transcribed rows: count total 419, percentage-column total 94.9, GPU count subtotal 268, and each row's exact count/419 value are computed as rationals with no floating point.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/Llama3Table5.lean)
- **固定参照:** `arXiv:2407.21783v3`（[出典](https://arxiv.org/abs/2407.21783)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
