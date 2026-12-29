# LLaMA: Open and Efficient Foundation Language Models

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**§3.1 の「all reported benchmarks but BoolQ」は、Table 3 では BoolQ でも勝っており 5/5 の可能性がある。**

[原論文](https://arxiv.org/abs/2302.13971) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:2302.13971v1` |
<!-- AUTO-CASE-META:END -->

Touvron et al. (`arXiv:2302.13971v1`) §3.1 は LLaMA-13B について「outperforms Chinchilla-70B on all reported benchmarks but BoolQ」と書くが、Table 3 では BoolQ は 85.3 vs 83.7 で LLaMA-13B が上回っており、共有ベンチマーク5件すべてで勝利している。

1. **数値確認:** BoolQ 85.3 vs 83.7（+1.6pt）で、例外とされた BoolQ でも勝っている。
2. **対照条件:** PaLM-540B に対する「but BoolQ and WinoGrande」は Table 3 と一致しており、不一致は Chinchilla への言及に限られる。
3. **修正:** 「outperforms Chinchilla-70B on all reported benchmarks」（例外なし）。

![Verification plot](verification.svg)

## 範囲と限界

モデルの性能そのものは疑わず、本文と Table 3 の不一致として記録する。二次レビューでの指摘を確認した。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Section 3.1 of arXiv:2302.13971v1: LLaMA-13B outperforms Chinchilla-70B on all reported benchmarks but BoolQ.
- **修正・成立条件:** Per Table 3, LLaMA-13B also wins BoolQ (85.3 vs 83.7), so it outperforms Chinchilla-70B on all reported benchmarks with no exception. Formalization is out of scope because this is table arithmetic.
- **数値確認:** Section 3.1 of arXiv:2302.13971v1 says LLaMA-13B outperforms Chinchilla-70B on all reported benchmarks but BoolQ, yet Table 3 lists BoolQ 85.3 vs 83.7 (+1.6 points) in LLaMA-13B's favor, i.e. 5/5 shared benchmarks won.
- **対照条件:** The parallel PaLM-540B statement (but BoolQ and WinoGrande) is consistent with Table 3, isolating the mismatch to the Chinchilla sentence.
- **データ整合性:** Difference recomputed exactly from the Table 3 values printed in the paper.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:2302.13971v1`（[出典](https://arxiv.org/abs/2302.13971)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
