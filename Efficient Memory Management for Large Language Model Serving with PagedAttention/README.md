# Efficient Memory Management for Large Language Model Serving with PagedAttention

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Eq. (4) の分母は `exp(ロジット和)` になっており、印刷式のままでは softmax にならない可能性がある。**

[原論文](https://arxiv.org/abs/2309.06180) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `Medium` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:2309.06180v1` |
<!-- AUTO-CASE-META:END -->

Kwon et al. (`arXiv:2309.06180v1`) §4.1 の Eq. (4) はブロック化した attention を、分母 `sum_t exp(q_i^T K_t 1 / sqrt(d))` で定義している。`q_i^T K_t` はブロック内のロジットベクトルで、`1` を掛けるとロジットの和になる。つまり分母は「指数関数の和」ではなく「和の指数関数」である。

1. **数値反例:** 1ブロック `B=2`、スケール済みロジット `[0,0]` では印刷式は `A=[1,1]`（和2.0）となり確率分布にならない。正しくは `[0.5,0.5]`。ロジット `[0,ln2]` では印刷式 `[0.5,1.0]`（和1.5）、正しくは `[1/3,2/3]`。
2. **対照条件:** `B=1` では印刷式と正しい式が一致する。論文のKVキャッシュ計算（OPT-13Bで1トークン800KiB）も正しく、誤りは Eq. (4) の表記に限られる。
3. **修正:** 分母は `sum_t exp(q_i^T K_t / sqrt(d)) 1`。あわせて最後の部分ブロックは位置 `i` で切り詰める必要がある。

![Verification plot](verification.svg)

## 範囲と限界

実装カーネルが正しい softmax を計算していることは疑わず、論文の定義式の誤りとして記録する。システムの実験結果への影響は主張しない。著者 errata は見つからなかった。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Eq. (4) of arXiv:2309.06180v1 defines block attention with denominator sum\_t exp(q\_i^T K\_t 1 / sqrt(d)).
- **修正・成立条件:** The denominator is sum\_t exp(q\_i^T K\_t / sqrt(d)) 1 (sum of exponentials), with the last partial block truncated at position i. Formalization is out of scope because this is closed-form arithmetic on the printed equation.
- **数値確認:** Eq. (4) denominator is sum\_t exp(q\_i^T K\_t 1 / sqrt(d)): it exponentiates the sum of logits in each block instead of summing exponentials. One block B=2, scaled logits \[0,0\]: printed formula gives A=\[1,1\] (sum 2.0, not a distribution); correct softmax is \[0.5,0.5\]. Logits \[0,ln2\]: printed \[0.5,1.0\] (sum 1.5) vs correct \[1/3,2/3\].
- **対照条件:** B=1: printed and correct formulas coincide. The paper's KV arithmetic also checks out (OPT-13B per-token KV 800 KiB), isolating the error to Eq. (4) as printed.
- **データ整合性:** Closed-form arithmetic on two logit vectors; sums checked exactly against 1.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:2309.06180v1`（[出典](https://arxiv.org/abs/2309.06180)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
