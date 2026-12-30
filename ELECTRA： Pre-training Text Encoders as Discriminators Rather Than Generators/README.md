# ELECTRA: Pre-training Text Encoders as Discriminators Rather Than Generators

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table 8の倍率「18x」「182x」は実際には23.6xと235.7xの可能性がある。**

[原論文](https://arxiv.org/abs/2003.10555) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:2003.10555v1` |
<!-- AUTO-CASE-META:END -->

Clark et al. (`arXiv:2003.10555v1`) Table 8 はSmall++の計算量倍率を18x、Base++を182xとしている。印刷されたFLOPsから計算すると `3.3e19/1.4e18=23.6x` と235.7xになる。

1. **数値反例:** §1 footnoteの「1/20th the parameters」も `14M/335M=1/23.9` である。
2. **対照条件:** Table 8 の他行の倍率はFLOPs比と一致する。

## 範囲と限界

倍率表示は実際より小さい方向の誤りで、効率の主張を弱めるものではない。既報errataは見つからなかった。

![Verification plot](verification.svg)

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Table 8 of arXiv:2003.10555v1: Small++ compute multiplier 18x, Base++ 182x.
- **修正・成立条件:** Small++ is 23.6x and Base++ is 235.7x the reference compute. Formalization is out of scope because this is ratio arithmetic.
- **数値確認:** Table 8 compute multipliers: Small++ 3.3e19 FLOPs labeled 18x is 3.3e19/1.4e18=23.6x; Base++ labeled 182x is 235.7x. Section 1 footnote 1/20th the parameters is 14M/335M=1/23.9.
- **対照条件:** Other Table 8 multiplier rows match their FLOPs ratios.
- **データ整合性:** Ratios recomputed from printed FLOPs and parameter counts.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:2003.10555v1`（[出典](https://arxiv.org/abs/2003.10555)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
