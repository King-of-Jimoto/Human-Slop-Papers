# Language Models are Few-Shot Learners

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table 3.6 の PIQA zero-shot 80.5 は §3.5 本文の 81.0% と食い違い（one-shot の複写に見える）、§3.9.1 本文の3桁加算 80.2% も Table 3.9 の 80.4 と食い違う可能性がある。**

[原論文](https://arxiv.org/abs/2005.14165) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:2005.14165v4` |
<!-- AUTO-CASE-META:END -->

Brown et al. (`arXiv:2005.14165v4`) §3.5 本文は PIQA を zero-shot 81.0%、one-shot 80.5%、few-shot 82.8% と書くが、Table 3.6 の zero-shot PIQA は 80.5 と印刷され、one-shot のセルと重複している。また §3.9.1 本文は3桁加算を 80.2% と書くが、Table 3.9 の few-shot 3D+ は 80.4 である。

1. **数値反例:** PIQA zero-shot 本文 81.0 vs 表 80.5。3桁加算 本文 80.2 vs 表 80.4。
2. **対照条件:** PIQA one-shot 80.5 / few-shot 82.8、2D+ 100.0、2D- 98.9、3D- 94.2 は本文と表で一致する。
3. **修正:** 各ペアのどちらかが転記誤り。PIQA zero-shot は本文どおり 81.0 の可能性が高い（表が one-shot を複写）。

![Verification plot](verification.svg)

## 範囲と限界

本文と表の転記不一致の記録であり、GPT-3 の性能評価や結論への影響は主張しない。どちらが正しい測定値かは原典だけでは確定できないため、不一致として記録する。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** arXiv:2005.14165v4 Table 3.6 zero-shot PIQA = 80.5 while Section 3.5 text says 81.0; Section 3.9.1 text 3-digit addition = 80.2% while Table 3.9 few-shot 3D+ = 80.4.
- **修正・成立条件:** One of each pair is a transcription error: PIQA zero-shot is 81.0 (text) or 80.5 (table, duplicating one-shot); 3D+ few-shot is 80.4 (table) or 80.2 (text). Formalization is out of scope because this is table transcription.
- **数値確認:** Section 3.5 text: PIQA 81.0% zero-shot / 80.5% one-shot / 82.8% few-shot, but Table 3.6 prints zero-shot PIQA as 80.5 (same as one-shot). Section 3.9.1 text: 80.2% at 3-digit addition, but Table 3.9 few-shot 3D+ is 80.4.
- **対照条件:** PIQA one-shot (80.5) and few-shot (82.8) agree between text and Table 3.6; 2D+ 100.0, 2D- 98.9 and 3D- 94.2 agree between Section 3.9.1 text and Table 3.9, isolating the two mismatched cells.
- **データ整合性:** Direct comparison of printed one-decimal values within the same pinned version; no external data.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:2005.14165v4`（[出典](https://arxiv.org/abs/2005.14165)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
