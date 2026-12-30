# Evaluating Large Language Models Trained on Code

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**AbstractのGPT-J 11.4%と100サンプル70.2%は、Table 1の丸め（11.6% / 72.3%）と一致しない可能性がある。**

[原論文](https://arxiv.org/abs/2107.03374) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:2107.03374v2` |
<!-- AUTO-CASE-META:END -->

Chen et al. (`arXiv:2107.03374v2`) のAbstractと§1はGPT-Jが11.4%、100サンプルで70.2%解けると書いている。Table 1ではGPT-J pass@1は11.62%（1桁丸め11.6%）、Codex-12B pass@100は72.31%（72.3%）で、差は0.22点と2.11点あり丸め区間の外である。

1. **数値反例:** 上記のとおり。§3.4本文のGPT-Neo pass@100「21.3%」も表21.37%の丸め21.4%と合わない。
2. **対照条件:** Codex-12B pass@1 28.8%（表28.81%）、Codex-300M 13.2%（13.17%）、§3.4本文のGPT-J 11.6%/27.7%は表と一致する。

## 範囲と限界

Abstract側の温度等の条件が未明記のため、どちらが測定値として正しいかは断定しない。本文–表の不整合、または条件未明記として訂正・明確化を求める候補である。GPT-Jの11.4 vs 11.6は二次ブログで既報。公式errataは見つからなかった。

![Verification plot](verification.svg)

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Abstract and Section 1 of arXiv:2107.03374v2: GPT-J 11.4%; 70.2% solved with 100 samples per problem.
- **修正・成立条件:** Table 1 values round to GPT-J pass@1 11.6% (11.62) and Codex-12B pass@100 72.3% (72.31); if the abstract values use different conditions, those conditions should be stated. Formalization is out of scope: table arithmetic.
- **数値確認:** Abstract/Section 1: GPT-J solves 11.4% and Codex solves 70.2% with 100 samples. Table 1 gives GPT-J pass@1 11.62% (rounds to 11.6) and Codex-12B pass@100 72.31% (rounds to 72.3), gaps 0.22 and 2.11 points, outside one-decimal rounding intervals.
- **対照条件:** Nearby headline values match Table 1 rounding: Codex-12B pass@1 28.8 vs 28.81, Codex-300M 13.2 vs 13.17, GPT-J in Section 3.4 text 11.6/27.7 vs 11.62/27.74.
- **データ整合性:** Rounding-interval arithmetic on printed values; temperature conditions are not stated for the abstract values, so this is an internal inconsistency / unstated-condition candidate, not a claim about which number is the true measurement.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:2107.03374v2`（[出典](https://arxiv.org/abs/2107.03374)）
- **上流・先行議論:** [jianyuh.github.io (1)](https://jianyuh.github.io/llm/evaluation/2026/10/25/Codex-Evaluating-LLMs-Trained-on-Code.html)

</details>
<!-- AUTO-CASE-DETAILS:END -->
