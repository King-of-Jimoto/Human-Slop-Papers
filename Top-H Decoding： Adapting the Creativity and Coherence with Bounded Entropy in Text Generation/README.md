# Top-H Decoding

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**NeurIPS 2025論文・公式リポジトリ・HF Transformers が互いに異なる3種類のアルゴリズムを実装している。**

[原論文](https://arxiv.org/abs/2509.02510) · [公式実装](https://github.com/ErfanBaghaei/Top-H-Decoding/blob/8b94d62b238ed62793627f4a2556d90188560854/logit_processor.py) · [HF関連 #50228](https://github.com/huggingface/transformers/issues/50228) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `High` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:2509.02510; ErfanBaghaei/Top-H-Decoding@8b94d62b238ed62793627f4a2556d90188560854` |
<!-- AUTO-CASE-META:END -->

公式リポジトリ（commit `8b94d62b`、issue 0件）には次の乖離がある。

1. 先読み off-by-one: トークン `k` の採否判定に `k+1` のエントロピー項を使う。
2. 閾値違反トークンの保持: 論文Algorithm 1は停止トリガのトークンを除外するが、公式コードは残す。
3. エントロピー予算の不一致: `H(p_full)` ではなく上位100正規化後の値を使う。
4. 範囲外参照: `coef=1.0`（検証通過値）で `top_n_probs[100]` を読み、ランダム200試行中 **115/200（57.5%）** で `IndexError`。

代表的な反例（float64）:

- `p=(0.99, 0.009, 0.001), α=0.875`: 論文は `[0, 1]`（質量 `0.9990`）を保持、HF・公式は `[0]`（質量 `0.9900`）。
- 1000語一様分布、`α=0.873`: 論文は **415語（41.5%）**、HF・公式は **87語（8.7%）** と約 **4.8倍** 乖離。
- 100語一様分布、`α=0.99`: 論文は95語、公式は98語を保持し、末尾の `H(q_S)=6.6147 > τ=6.5774`。

HF側の不整合は #50228（PR #50471 closed・未マージ）。公式リポジトリ側の逸脱は調査時点で未報告。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** The official Top-H repository and Transformers' TopHLogitsWarper implement Algorithm 1 of arXiv:2509.02510.
- **修正・成立条件:** A conforming implementation compares the renormalized entropy of the selected set with alpha\*H(p\_full), removes the violating token and never reads past the top-n slice; both implementations keep 87 tokens instead of 415 on a uniform 1000-way distribution, and the official code can raise IndexError at coef=1.0.
- **数値確認:** Uniform-1000 alpha=0.873 keeps 415 tokens (41.5% mass) in paper vs 87 (8.7%) in HF/official; coef=1.0 triggers IndexError in 115/200 (57.5%) trials.
- **対照条件:** p=(0.99,0.009,0.001), alpha=0.875 keeps \[0,1\] (0.9990) in paper vs \[0\] (0.9900) in HF/official; uniform-100 alpha=0.99 keeps 95 vs 98.
- **データ整合性:** Pure stdlib float64 simulation reproduces all 4 cases (A/B/C/D) deterministically.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:2509.02510; ErfanBaghaei/Top-H-Decoding@8b94d62b238ed62793627f4a2556d90188560854`（[出典](https://arxiv.org/abs/2509.02510)）
- **上流・先行議論:** [transformers Issue #50228](https://github.com/huggingface/transformers/issues/50228)

</details>
<!-- AUTO-CASE-DETAILS:END -->
