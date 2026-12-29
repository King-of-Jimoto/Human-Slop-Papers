# Native Sparse Attention: Hardware-Aligned and Natively Trainable Sparse Attention

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**v1 の Eq.(7)（`1 ≤ i` による最初の `d` トークン欠落）は `arXiv:2502.11089v2` で `0 ≤ i` に修正された一方、Eq.(9)（`p^cmp` の範囲外参照とウィンドウ重複加算）は v2 の `-m-n` 修正後も `j = 0` で負の添字を参照し `j = 1` で非重複ウィンドウを 3 重計上し得る可能性がある。**

[原論文 v1](https://arxiv.org/abs/2502.11089) · [arXiv v2](https://arxiv.org/abs/2502.11089v2) (arXiv:2502.11089v1 / v2, Eq.(7)-(9)) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | **`Critical`** | 数理的性質 | `stdlib` | [Lean 4](../formal/lean/NativeSparseAttention.lean) | `arXiv:2502.11089v1 / arXiv:2502.11089v2, Eq.(7)-(9) (compression token aggregation)` |
<!-- AUTO-CASE-META:END -->

 NSA の圧縮器はトークン列をウィンドウに切り分けて `p^cmp` に集約し、選択ブロックごとに重要度で上位ウィンドウを選ぶ。v1 と v2 を比較すると、Eq.(7) は v2 で修正されたものの、Eq.(9) は v2 でも添字範囲や重複計上のずれが残っている可能性がある。

**(1) Eq.(7) — v1 で最初の `d` トークンが欠落（v2 で修正済み）。** v1 の圧縮ウィンドウ `i` は `[i·d+1, i·d+l]`、範囲は印刷されたまま `1 ≤ i ≤ ⌊(t−l)/d⌋`。この下端ではトークン `1..d` がどのウィンドウにも入らず（`t=16, l=8, d=2` ではウィンドウ `(3,10),(5,12),(7,14),(9,16)` でトークン 1, 2 が永遠に圧縮されない）、「`d < l` を採用して情報の分断を緩和する」という主張は v1 の式では偽。**`arXiv:2502.11089v2` (2025-02-27) で境界が `0 ≤ i` に変更され、Eq.(7) は修正された。**

**(2) Eq.(9) v1 — 範囲外参照と重複加算。** Eq.(8) により `p^cmp` の長さは `⌊(t−l)/d⌋`。v1 の Eq.(9) は選択ブロック `j` の重要度を `Σ_{m<l'/d} Σ_{n<l/d} p^cmp[(l'/d)j + m + n]` と定義するが、`t=32, l=l'=8, d=2`（`p^cmp` 長 12）のブロック `j=0` で必要な添字は `{0..6}` — 0-based では `4,5,6` が、1-based では `0,5,6` が範囲外。さらに各ウィンドウを二項係数的に `1,2,3,4,3,2,1` 回加算するため、一様 `p^cmp = 1/12` での重要度は `16/12 = 4/3` — **確率の総質量 1 を超える** — に対し、正しい空間的重複集約（ブロック `[1,8]` と重なるウィンドウ `c = [2c+1, 2c+8]`、つまり `c ≤ 3` の 4 個を各 1 回）は `4/12 = 1/3`。`p^cmp = e_4`（ウィンドウ 4 = トークン `[9,16]`、ブロック 0 と非重複）でも Eq.(9) は `3` を返す（正しくは `0`）。

**(3) Eq.(9) v2 — `-m-n` への変更後も添字ずれが残り得る。** `arXiv:2502.11089v2` は Eq.(7) を修正した一方、Eq.(9) は添字を `(l'/d)j − m − n` に変更したのみで範囲外・重複参照が残り得る。`j=0` では全添字が `≤ 0`（印刷された 7 個の参照のうち 0-based で存在するのは高々 1 個、`(m,n)=(3,3)` では `-6`）。`j=1` でも添字 `0` が 3 回現れ、ブロック `[9,16]` と非重複のウィンドウ 0（`[1,8]`）を 3 重に数え、重なるウィンドウ `5,6,7` は一度も数えない（最大添字 `4 < 5`）。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/NativeSparseAttention.lean) — 任意の `d,l,i,p` で `p ≤ d` のトークンがどのウィンドウにも入らないこと、`t = 2l` での範囲外参照（0-based / 1-based の両読み）、一様 `p^cmp` での `4/3 ≠ 1/3` と `4/3 > 1`、非重複ウィンドウへの質量配置で `3 ≠ 0`、v2 の負添字と「非重複 3 重計上・重複 0 計上」を検証。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** Eq.(7) defines compression windows \[i\*d+1, i\*d+l\] for 1 &lt;= i &lt;= floor((t-l)/d) while claiming the choice d &lt; l mitigates information loss; Eq.(9) defines the importance of selection block j as sum\_{m&lt;l'/d} sum\_{n&lt;l/d} p^cmp\_{(l'/d)j + m + n} over the compressed attention p^cmp of length floor((t-l)/d).
- **修正・成立条件:** With v1's printed lower bound 1 &lt;= i, the first d tokens lie in no compression window; Eq.(7) was fixed in arXiv:2502.11089v2 by changing the bound to 0 &lt;= i. However, Eq.(9) remains broken in v2: v1's index (l'/d)j + m + n leaves the p^cmp range and repeats windows with multiplicities 1,2,3,4,3,2,1 (uniform importance 4/3 &gt; 1, and 3 for a disjoint window), and v2's updated '-m-n' index still indexes negatively for j=0 (six of seven referenced entries do not exist) while counting disjoint window 0 three times and skipping overlapping windows 5,6,7 for j=1. Correct aggregation: sum p^cmp\_c once for each window c whose token range intersects the block.
- **数値確認:** t=16, l=8, d=2: Eq.(7) windows (3,10),(5,12),(7,14),(9,16) leave tokens 1,2 in no compression window. t=32, l=l'=8, d=2, j=0: Eq.(9) sums 16 entries of uniform p^cmp (=1/12) over the index multiset {0:1,1:2,2:3,3:4,4:3,5:2,6:1}, giving importance 16/12 = 4/3 &gt; 1 against the true overlap count 4/12 = 1/3; with p^cmp = e\_4 (window 4 = tokens 9..16, disjoint from block 0) Eq.(9) returns 3 instead of 0.
- **対照条件:** The spatial-overlap aggregation (count each window overlapping the selection block exactly once) yields 4/12 = 1/3 &lt;= 1 for uniform p^cmp and 0 for the disjoint e\_4 placement, and every index stays inside 0..floor((t-l)/d)-1.
- **データ整合性:** Exact Fraction arithmetic; coverage checked by set difference (missing = {1,2} exactly); the v2 '-m-n' index multiset {-2:1,-1:2,0:3,1:4,2:3,3:2,4:1} contains the invalid indices -2,-1, counts disjoint window 0 three times, and never reaches the overlapping windows 5,6,7 (verified by set comparison).
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/NativeSparseAttention.lean)
- **固定参照:** `arXiv:2502.11089v1 / arXiv:2502.11089v2, Eq.(7)-(9) (compression token aggregation)`（[出典](https://arxiv.org/abs/2502.11089)）
- **上流・先行議論:** [arXiv:2502.11089v2](https://arxiv.org/abs/2502.11089v2)

</details>
<!-- AUTO-CASE-DETAILS:END -->
