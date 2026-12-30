# Self-Consistency Improves Chain of Thought Reasoning in Language Models

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table 3の改善幅「+6.8」は実際は+6.6で、丸めでも到達できない可能性がある。**

[原論文](https://arxiv.org/abs/2203.11171) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:2203.11171v4` |
<!-- AUTO-CASE-META:END -->

Wang et al. (`arXiv:2203.11171v4`) Table 3 はUL2-20BのARC-challengeを42.9から49.5、改善幅+6.8としている。差は+6.6で、丸めの区間を考慮しても+6.7未満にしかならない。

1. **数値反例:** +6.8は丸めでも不可能である。§3.2 の改善幅レンジもTable 2 と一致しない。
2. **対照条件:** Table 3 の60セルのうち不整合はこの1セルだけである。

## 範囲と限界

表の改善幅表示の不整合であり、手法の結論への影響は主張しない。既報errataは見つからなかった。

![Verification plot](verification.svg)

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Table 3 of arXiv:2203.11171v4: UL2-20B ARC-challenge gain +6.8 (42.9 to 49.5).
- **修正・成立条件:** The gain is +6.6; rounding cannot produce +6.8. Formalization is out of scope because this is table arithmetic.
- **数値確認:** Table 3 UL2-20B ARC-challenge 42.9 to 49.5 labeled +6.8: difference is +6.6, and rounding bounds (42.85-42.95, 49.45-49.55) cap the gain below 6.7, so +6.8 is impossible. Section 3.2 gain ranges also disagree with Table 2.
- **対照条件:** This is the only inconsistent cell among 60 checked Table 3 gains.
- **データ整合性:** Difference and rounding-interval arithmetic on printed values.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:2203.11171v4`（[出典](https://arxiv.org/abs/2203.11171)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
