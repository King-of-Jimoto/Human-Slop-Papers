# Qwen2 Technical Report

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table 13 の多言語人手評価で、GPT-3.5-Turbo-1106 の `Average` 記載値 `3.16` は、同列の10言語スコアの平均 `3.263` から到達できない。**

[原論文](https://arxiv.org/abs/2407.10671) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Medium` | 未確認（未報告候補） | `stdlib` | [Lean 4](../formal/lean/Qwen2Table13.lean) | `arXiv:2407.10671v4` |
<!-- AUTO-CASE-META:END -->

`arXiv:2407.10671v4` の17ページ Table 13 は、1〜5点の人手評価を10言語・5モデルについて小数第2位で並べ、最終行に `Average` を置く。各列の10値を合計し、記載の `Average` と照合した（すべて `fractions.Fraction` による厳密計算）。

| 列 | 記載 Average | 10言語合計 | 厳密平均 | 差 |
| --- | --- | --- | --- | --- |
| **GPT-3.5-Turbo-1106** | **3.16** | 32.63 | **3.2630** | **+0.1030** |
| GPT-4-Turbo-0409 | 3.98 | 39.80 | 3.9800 | +0.0000 |
| GPT-4o-0513 | 4.09 | 40.92 | 4.0920 | +0.0020 |
| Claude-3-Opus-0229 | 4.15 | 41.50 | 4.1500 | +0.0000 |
| Qwen2-72B-Instruct | 3.93 | 39.35 | 3.9350 | +0.0050 |

各セルは小数第2位表示なので、入力の丸め幅は `±0.005`、`Average` の表示丸めも `±0.005` であり、記載スコアから到達できる平均の幅は厳密平均 `±0.01` になる。

- GPT-3.5-Turbo-1106: 到達可能域 `[3.258, 3.268]` に対し `3.16` は `[3.155, 3.165)` を要求し、交わらない。
- 他4列は差が最大 `0.005` で、いずれも到達可能域に入る。

記載値 `3.16` を再現するのは10言語平均でも9言語平均でもない。8言語平均まで落とすと到達し、フランス語とベトナム語を除くと `3.1575`、ロシア語とスペイン語を除くと `3.1650` になる（表は10言語を明示しているため、この除外は論文に書かれていない操作である）。本記録は観察可能な数値の食い違い候補のみを記す。
**原因の手がかり:** [Qwen2 公式ブログ](https://qwenlm.github.io/blog/qwen2/)の同じ表では GPT-3.5-Turbo-1106 のベトナム語が `2.90` で、合計 `31.63`、平均 `3.163`（表示 `3.16`）と整合する。arXiv v4 Table 13 の `3.90` は1桁の転記誤りとみられる。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/Qwen2Table13.lean)（10セル平均の厳密値、入力丸めで平均が動きうる幅、GPT-3.5 列の記載値 `3.16` がその幅の外にあること、他4列が幅の内側にあること、フランス語・ベトナム語を除いた8言語平均が `3.16` を再現することを証明）

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 採点・表の相違候補（`benchmark-bug-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** In arXiv:2407.10671v4 the Average 3.16 printed for GPT-3.5-Turbo-1106 in the Table 13 multilingual human evaluation is the mean of the ten language scores printed in that column.
- **修正・成立条件:** The ten displayed GPT-3.5-Turbo-1106 scores sum to 32.63, so every mean consistent with the printed two-decimal cells lies in \[3.258, 3.268\] and 3.16 is unreachable; the printed value matches an eight-language mean instead (3.1575 without French and Vietnamese), while the other four Average cells are the 10-language means to within 0.005.
- **数値確認:** Table 13's GPT-3.5-Turbo-1106 column sums to 32.63 over its ten language rows (exact mean 3.263) but prints Average 3.16, off by 0.103; every mean consistent with the printed two-decimal cells lies in \[3.258, 3.268\], while printing 3.16 needs \[3.155, 3.165).
- **対照条件:** The other four Average cells are reachable from their own ten printed scores: GPT-4-Turbo 3.980 vs 3.98, GPT-4o 4.092 vs 4.09, Claude-3-Opus 4.150 vs 4.15, Qwen2-72B-Instruct 3.935 vs 3.93, all inside the 0.01 window left by input rounding plus two-decimal printing.
- **データ整合性:** Exact fractions.Fraction 10-language means for all five columns plus a subset scan: no nine-language mean reaches \[3.155, 3.165), while two eight-language means do (dropping French and Vietnamese gives 3.1575, dropping Russian and Spanish gives 3.165). The official Qwen2 blog prints Vietnamese 2.90 instead of 3.90 (31.63/10 = 3.163, displayed 3.16), indicating a one-digit transcription typo in arXiv v4 Table 13.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/Qwen2Table13.lean)
- **固定参照:** `arXiv:2407.10671v4`（[出典](https://arxiv.org/abs/2407.10671)）
- **上流・先行議論:** [qwenlm.github.io (1)](https://qwenlm.github.io/blog/qwen2/)

</details>
<!-- AUTO-CASE-DETAILS:END -->
