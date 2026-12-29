# FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**§1 の「3x faster than HuggingFace and Megatron-LM」は、Table 2 では Megatron 比で約 1.7x にとどまる可能性がある。**

[原論文](https://arxiv.org/abs/2205.14135) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:2205.14135v2` |
<!-- AUTO-CASE-META:END -->

Dao et al. (`arXiv:2205.14135v2`) §1 は GPT-2 について「3x faster than HuggingFace and Megatron-LM」と書くが、Table 2 の実行時間から Megatron-LM 比は small で 4.7/2.7 = 1.74x、medium で 11.5/6.9 = 1.67x である。論文自身も §4.1 と Table 2 caption で Megatron 比 1.7x と明記している。

1. **数値確認:** Megatron 比は両サイズとも 1.7x 前後で、3x には届かない。
2. **対照条件:** HuggingFace 比は small 3.5x・medium 3.0x で「3x」と整合し、不一致は Megatron-LM 側に限られる。
3. **修正:** 「3x faster than HuggingFace and 1.7x faster than Megatron-LM」。

![Verification plot](verification.svg)

## 範囲と限界

FlashAttention の高速化そのものや実験結果は疑わず、§1 の要約文と Table 2 の不一致として記録する。著者 errata は見つからなかった。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Section 1 of arXiv:2205.14135v2: GPT-2 training with FlashAttention is 3x faster than HuggingFace and Megatron-LM.
- **修正・成立条件:** Per Table 2, the speedup is about 3x vs HuggingFace and 1.7x vs Megatron-LM (1.74x small, 1.67x medium). Formalization is out of scope because this is table arithmetic.
- **数値確認:** Section 1 of arXiv:2205.14135v2 claims GPT-2 training is 3x faster than HuggingFace and Megatron-LM, but Table 2 runtimes give Megatron-LM speedups of 4.7/2.7=1.74x (small) and 11.5/6.9=1.67x (medium); Section 4.1 and the Table 2 caption themselves state 1.7x vs Megatron-LM.
- **対照条件:** HuggingFace speedups (3.5x small, 3.0x medium) match the 3x claim, isolating the mismatch to the Megatron-LM part.
- **データ整合性:** Ratios recomputed exactly from the Table 2 runtime values printed in the paper.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:2205.14135v2`（[出典](https://arxiv.org/abs/2205.14135)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
