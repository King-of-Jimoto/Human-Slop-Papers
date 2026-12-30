# Chain-of-Thought Prompting Elicits Reasoning in Large Language Models

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**§3.2 の「AQuA・ASDiv とも SOTA の2%以内」は AQuA では差2.1ポイントで成り立たず、§4 本文の StrategyQA 75.6% も Table 4 の 77.8 と食い違う可能性がある。**

[原論文](https://arxiv.org/abs/2201.11903) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:2201.11903v6` |
<!-- AUTO-CASE-META:END -->

Wei et al. (`arXiv:2201.11903v6`) §3.2 は、PaLM 540B の chain-of-thought が AQuA と ASDiv で「within 2% of the state of the art」と書く。Table 1 では AQuA の prior best 37.9 に対して PaLM は 35.8 で、差は 2.1 ポイントある。

また §4 本文は StrategyQA を 75.6% と書くが、Table 4 の PaLM 540B CoT は 77.8 である。

1. **数値反例:** AQuA 差 2.1 ポイント > 2。StrategyQA は本文 75.6 と表 77.8 で 2.2 ポイント差。
2. **対照条件:** ASDiv の差は 75.3-73.9=1.4 ポイントで主張どおり2以内。sports understanding は本文・表とも 95.4 で一致する。
3. **修正:** AQuA は「2.1ポイント差」、StrategyQA は表に合わせるなら 77.8%。

![Verification plot](verification.svg)

## 範囲と限界

本文と表の数値不一致の記録であり、chain-of-thought の効果や結論への影響は主張しない。どちらが正しい測定値かは原典だけでは決められないため、不一致として記録する。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** arXiv:2201.11903v6 Section 3.2: PaLM CoT reaches within 2% of SOTA on AQuA and ASDiv; Section 4: StrategyQA 75.6%.
- **修正・成立条件:** Table 1 AQuA gap is 37.9-35.8=2.1 points (ASDiv 1.4, within 2). Table 4 StrategyQA for PaLM 540B CoT is 77.8, not 75.6. Formalization is out of scope because this is table arithmetic.
- **数値確認:** Section 3.2 says PaLM 540B CoT reaches within 2% of SOTA on AQuA and ASDiv; Table 1 gives AQuA prior best 37.9 vs PaLM 35.8, a 2.1-point gap. Section 4 text gives StrategyQA 75.6% while Table 4 gives PaLM 540B CoT 77.8.
- **対照条件:** ASDiv gap is 75.3-73.9=1.4 points (within 2, as claimed), and sports understanding is 95.4 in both Section 4 text and Table 4, isolating the two mismatched numbers.
- **データ整合性:** Exact subtraction on printed one-decimal accuracies; no external data.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:2201.11903v6`（[出典](https://arxiv.org/abs/2201.11903)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
