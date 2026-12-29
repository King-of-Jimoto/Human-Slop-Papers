# Proximal Policy Optimization Algorithms

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Eq. (10)・(11) の末項の指数 `T-t+1` は `T-t-1` が正しく、印刷式のままでは割引が2ステップ分ずれる可能性がある。**

[原論文](https://arxiv.org/abs/1707.06347) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `Medium` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:1707.06347v2` |
<!-- AUTO-CASE-META:END -->

Schulman et al. (`arXiv:1707.06347v2`) §5 の Eq. (10) は advantage 推定量を

`A_t = -V(s_t) + r_t + gamma r_{t+1} + ... + gamma^(T-t+1) r_{T-1} + gamma^(T-t) V(s_T)`

と書き、Eq. (11) の GAE 形でも末項が `(gamma lambda)^(T-t+1) delta_{T-1}` になっている。

1. **指数のずれ:** `r_{T-1}` は時刻 `t` から `T-1-t` ステップ先なので、割引は `gamma^(T-t-1)` でなければならない。印刷式では、1ステップ後ろの `V(s_T)` の指数 `T-t` より、`r_{T-1}` の指数の方が大きいという内部不整合もある。
2. **数値反例:** `T=2, t=0, gamma=0.5, V=0, r=(0,8)` では正しい advantage は `0 + 0.5*8 = 4.0`、印刷式の末項は `0.5^3*8 = 1.0`。
3. **対照条件:** Eq. (12) の `delta_t` を使い Eq. (11) を `lambda=1` で telescoping すると `sum_{l=0}^{T-t-1} gamma^l delta_{t+l}` となり、末項指数は `T-t-1` になる。

![Verification plot](verification.svg)

## 範囲と限界

印刷式のタイポ指摘であり、標準実装は正しい再帰式を使うため、実験結果への影響は主張しない。二次解説で既に指摘されているが、著者による errata は見つからなかった（v2 が最終版）。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** In arXiv:1707.06347v2 Eqs. (10) and (11), the last terms are gamma^(T-t+1) r\_{T-1} and (gamma\*lambda)^(T-t+1) delta\_{T-1}.
- **修正・成立条件:** The last-term exponents are T-t-1: A\_t = sum\_{l=0}^{T-t-1} (gamma\*lambda)^l delta\_{t+l}, so r\_{T-1} carries gamma^(T-t-1) in Eq. (10). Formalization is out of scope because this is an index-arithmetic typo checkable by exact rational arithmetic.
- **数値確認:** Eq. (10)/(11) print gamma^(T-t+1) r\_{T-1} (and (gamma\*lambda)^(T-t+1) delta\_{T-1}). With T=2, t=0, gamma=0.5, V=0, r=(0,8), the correct advantage is 0+0.5\*8=4.0, while the printed last term gives 0.5^3\*8=1.0. The bootstrap term gamma^(T-t) V(s\_T) is one step later than r\_{T-1} yet carries a smaller exponent than the printed r\_{T-1} term, which is internally inconsistent.
- **対照条件:** Telescoping Eq. (11) at lambda=1 with delta\_t from Eq. (12) gives sum\_{l=0}^{T-t-1} gamma^l delta\_{t+l}, i.e. exponent T-t-1 on the last term; at t=T-1 the corrected formula gives A\_{T-1}=r\_{T-1}-V(s\_{T-1})+gamma\*V(s\_T) as expected.
- **データ整合性:** Exact rational arithmetic (fractions) on a two-step trajectory; no external data, no rounding.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:1707.06347v2`（[出典](https://arxiv.org/abs/1707.06347)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
