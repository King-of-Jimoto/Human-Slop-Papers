# BART: Denoising Sequence-to-Sequence Pre-training for Natural Language Generation, Translation, and Comprehension

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Abstract・§1 の「1.1 BLEU」改善は Table 6 の値（37.96 − 36.80 = 1.16）と一致せず、小数1桁では 1.2 になる可能性がある。**

[原論文](https://arxiv.org/abs/1910.13461) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:1910.13461v1` |
<!-- AUTO-CASE-META:END -->

Lewis et al. (`arXiv:1910.13461v1`、arXiv 上の唯一の版) は Abstract と §1 で、WMT'16 RO-EN の back-translation baseline に対して「1.1 BLEU」の改善を主張している。

1. **表からの差:** §5.4 Table 6 は Baseline 36.80、Tuned BART 37.96 で、差は `37.96 - 36.80 = 1.16`。小数1桁に丸めると **1.2** で、1.1 にはならない。
2. **丸め境界:** 表の値が小数2桁への四捨五入だとすると真の差は区間 `[1.150, 1.170]` に入り、未丸めの生値でも小数1桁では 1.2 にしかならない。1.1 が得られるのは切り捨てした場合のみ。
3. **対照条件:** §5.3 の ELI5「1.2 ROUGE-L」改善は Table 5 の `24.3 - 23.1 = 1.2` と正確に一致し、通常は差を丸めていることが分かる。

![Verification plot](verification.svg)

## 範囲と限界

0.06 BLEU の過小申告であり、結論への影響は主張しない。ACL 2020 版でも同じ「1.1 BLEU」と表値が残っている。既報・errata は検索で見つからなかった。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** In arXiv:1910.13461v1, the abstract and Section 1 state a 1.1 BLEU increase over the back-translation baseline on WMT'16 RO-EN.
- **修正・成立条件:** Table 6 gives 37.96 - 36.80 = 1.16, i.e. 1.2 BLEU at one decimal (or 1.16 at table precision). Formalization is out of scope: this is exact decimal arithmetic on printed values.
- **数値確認:** Table 6 (WMT'16 RO-EN): Tuned BART 37.96 - Baseline 36.80 = 1.16, which rounds to 1.2 at one decimal, not the 1.1 stated in the abstract and Section 1. With two-decimal rounding of the table values, the true difference lies in \[1.150, 1.170\], so 1.1 is unreachable by standard rounding (only truncation gives 1.1).
- **対照条件:** Section 5.3 ELI5 improvement of 1.2 ROUGE-L matches Table 5 exactly (24.3 - 23.1 = 1.2), showing differences are normally rounded, not truncated.
- **データ整合性:** Exact Decimal arithmetic on the printed two-decimal table values; rounding-interval bounds computed from the same values. No external data.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:1910.13461v1`（[出典](https://arxiv.org/abs/1910.13461)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
