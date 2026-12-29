# Graph Attention Networks

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**GAT の Eq. (1)-(2) は key スコアについて単調な構造のため、キー順位は全クエリ節点で同一（スタティック・アテンション）となり、クエリ毎の動的ランキングが表現できない可能性がある（既知の性質）。**

[原論文](https://arxiv.org/abs/1710.10903) · [Brody et al. 2022 (arXiv:2105.14491)](https://arxiv.org/abs/2105.14491v3) · [一覧](../README.md)

GAT（`arXiv:1710.10903v3`）の Sec. 2.2 Eq. (1)-(2):

```
e_ij = LeakyReLU(a^T [W h_i || W h_j]) = LeakyReLU(a1.(W h_i) + a2.(W h_j))
```

`q_i = a1.(W h_i)`、`s_j = a2.(W h_j)` と書くと `e_ij = L(q_i + s_j)` であり、`L`（negative slope 0.2）は狭義単調増加。ゆえに **j に関する e_ij の順序は s_j の順序と全クエリ i で一致**する。

1. **ランダム検証 (Part A):** 5000 通りの整数パラメータで、6 クエリ全てのキー順位が大域 key スコア順位と一致（違反 0、全て厳密整数比較）。
2. **2キー動的タスク (Part B):** q1 は k1 を、q2 は k2 を上位に_ranking する設定を、整数グリッド `W ∈ {-2..2}^4, a1,a2 ∈ {-2..2}^2` の **390625 通り全数探索**で検索 → 0 件。具体例 `W=I, a1=a2=(1,0)` では e(q1,k1)=2 > e(q1,k2)=1 かつ e(q2,k1)=1 > e(q2,k2)=0（q2 まで k1 が上位）。
3. **制御 (Part C):** 自明な動的スコアラー `e'(q,k)=q·k` は同一タスクを解く（1>0, 1>0）。失敗は GAT の Eq. (1) の形に固有。

![Verification plot](verification.svg)

## 判定（Verdict）

- **判定:** `counterexample-proven`（`formal_status: lean4-verified`）
- **誤りの命題:** Eq. (1)-(2) は各節点が近傍ごとに異なる重要度を割り当てられる（クエリ依存の動的アテンション）。
- **修正版の正の命題:** `lru` の狭義単調性からキー順位は全クエリで同一（スタティック）になる。Lean 証明は `lru` の狭義単調性・順序反映性を確認し、2キー動的ランキングが成立しないこと（任意パラメータで ¬(e(q1,k1)>e(q1,k2) ∧ e(q2,k2)>e(q2,k1))）を導く。演算順序の変更（GATv2）が動的性を回復する。

## 再現と検証資料

- 再現スクリプト: [repro.py](repro.py)（Python 3 標準ライブラリのみ、厳密整数演算、独自 32-bit LCG による完全決定性）
- 実行出力: [output.txt](output.txt)（違反 0、390625 設定中 0 件、動的スコアラーは解を発見）
- 実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
- **形式検証（Lean 4）:** [GATStaticAttention.lean](../formal/lean/GATStaticAttention.lean)
