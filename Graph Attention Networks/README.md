# Graph Attention Networks

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**GAT の Eq. (1)-(2) は key スコアについて単調な構造のため、キー順位は全クエリ節点で同一（スタティック・アテンション）となり、クエリ毎の動的ランキングが表現できない可能性がある（既知の性質）。**

[原論文](https://arxiv.org/abs/1710.10903) · [Brody et al. 2022 (arXiv:2105.14491)](https://arxiv.org/abs/2105.14491v3) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `High` | 既知の制約 | `stdlib` | [Lean 4](../formal/lean/GATStaticAttention.lean) | `arXiv:1710.10903v3` |

> [!NOTE]
> **既知の制約・議論あり:** このケースは論文・実装上の既知の制約または先行研究で議論されている性質です。 関連リンク: [arXiv:2105.14491v3](https://arxiv.org/abs/2105.14491v3)
<!-- AUTO-CASE-META:END -->

GAT（`arXiv:1710.10903v3`）の Sec. 2.2 Eq. (1)-(2):

```
e_ij = LeakyReLU(a^T [W h_i || W h_j]) = LeakyReLU(a1.(W h_i) + a2.(W h_j))
```

`q_i = a1.(W h_i)`、`s_j = a2.(W h_j)` と書くと `e_ij = L(q_i + s_j)` であり、`L`（negative slope 0.2）は狭義単調増加。ゆえに **j に関する e_ij の順序は s_j の順序と全クエリ i で一致**する。

1. **ランダム検証 (Part A):** 5000 通りの整数パラメータで、6 クエリ全てのキー順位が大域 key スコア順位と一致（違反 0、全て厳密整数比較）。
2. **2キー動的タスク (Part B):** q1 は k1 を、q2 は k2 を上位に_ranking する設定を、整数グリッド `W ∈ {-2..2}^4, a1,a2 ∈ {-2..2}^2` の **390625 通り全数探索**で検索 → 0 件。具体例 `W=I, a1=a2=(1,0)` では e(q1,k1)=2 > e(q1,k2)=1 かつ e(q2,k1)=1 > e(q2,k2)=0（q2 まで k1 が上位）。
3. **制御 (Part C):** 自明な動的スコアラー `e'(q,k)=q·k` は同一タスクを解く（1>0, 1>0）。失敗は GAT の Eq. (1) の形に固有。

![Verification plot](verification.svg)

<details>
<summary>判定の要約（Verdict・日本語）</summary>

- **判定:** `counterexample-proven`（`formal_status: lean4-verified`）
- **誤りの命題:** Eq. (1)-(2) は各節点が近傍ごとに異なる重要度を割り当てられる（クエリ依存の動的アテンション）。
- **修正版の正の命題:** `lru` の狭義単調性からキー順位は全クエリで同一（スタティック）になる。Lean 証明は `lru` の狭義単調性・順序反映性を確認し、2キー動的ランキングが成立しないこと（任意パラメータで ¬(e(q1,k1)>e(q1,k2) ∧ e(q2,k2)>e(q2,k1))）を導く。演算順序の変更（GATv2）が動的性を回復する。

</details>

## 再現と検証資料

- 再現スクリプト: [repro.py](repro.py)（Python 3 標準ライブラリのみ、厳密整数演算、独自 32-bit LCG による完全決定性）
- 実行出力: [output.txt](output.txt)（違反 0、390625 設定中 0 件、動的スコアラーは解を発見）
- 実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
- **形式検証（Lean 4）:** [GATStaticAttention.lean](../formal/lean/GATStaticAttention.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** GAT's Eq. (1)-(2) attention e\_ij = LeakyReLU(a^T\[W h\_i || W h\_j\]) lets each node i implicitly assign different importances to the nodes of its neighborhood, i.e. the key ranking can depend on the query node (dynamic attention).
- **修正・成立条件:** Writing q\_i = a1.(W h\_i) and s\_j = a2.(W h\_j), e\_ij = LeakyReLU(q\_i + s\_j) is strictly monotone in the key score s\_j, so the key ranking equals the argsort of s\_j for EVERY query node (static attention; Brody et al., arXiv:2105.14491, Theorem 1). The 2-key dynamic-ranking task is provably unsatisfiable; reordering the operations (GATv2) restores dynamic attention.
- **数値確認:** Part A: over 5000 random exact-integer parameter settings, every one of the 6 query nodes induces the same key ranking as the global key scores s\_j = a2.(W h\_j) (0 violations). Part B: exhaustive search over all 390625 integer settings (W in {-2..2}^4, a1,a2 in {-2..2}^2) finds 0 settings where query q1 ranks k1 first AND query q2 ranks k2 first; the concrete instance W=I, a1=a2=(1,0) gives e(q1,k1)=2 &gt; e(q1,k2)=1 and e(q2,k1)=1 &gt; e(q2,k2)=0 (q2 also ranks k1 first).
- **対照条件:** A trivial dynamic scorer e'(q,k)=q.k solves the same 2-key task exactly: e'(q1,k1)=1 &gt; e'(q1,k2)=0 and e'(q2,k2)=1 &gt; e'(q2,k1)=0, confirming the task is solvable dynamically and the failure is specific to GAT's Eq. (1) score shape (LeakyReLU applied after the sum).
- **データ整合性:** All arithmetic is exact integer math: scores are compared through the order-isomorphic representation 5\*LeakyReLU(x)=5x (x&gt;=0) or x (x&lt;0) with slope 1/5, so every comparison is an exact integer comparison; the pseudo-random generator is a fixed 32-bit LCG (no random module), and the Part B grid is exhaustively enumerated, not sampled.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/GATStaticAttention.lean)
- **固定参照:** `arXiv:1710.10903v3`（[出典](https://arxiv.org/abs/1710.10903)）
- **上流・先行議論:** [arXiv:2105.14491v3](https://arxiv.org/abs/2105.14491v3)

</details>
<!-- AUTO-CASE-DETAILS:END -->
