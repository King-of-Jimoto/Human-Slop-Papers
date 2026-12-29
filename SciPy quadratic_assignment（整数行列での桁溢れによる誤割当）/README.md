# SciPy quadratic_assignment（整数行列での桁溢れによる誤割当）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**目的関数 `A * B[perm][:, perm]` を整数型のまま積算して桁溢れし、3×3 `uint8` で最適値 `5000` に対し誤割当・誤コスト `1216` を返す（7×7ランダム200問中200問で劣化）。**

[実装の参照元](https://github.com/scipy/scipy/blob/v1.18.1/scipy/optimize/_qap.py#L195) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数値計算 (`numerics`) | **`Critical`** | 未確認（未報告候補） | `external-data` | スクリプト中心 | `scipy==1.18.1` |
<!-- AUTO-CASE-META:END -->

SciPy 1.18.1 の `scipy/optimize/_qap.py:195-200` は、`A * B[perm][:, perm]` の要素積を入力整数型のまま計算して桁溢れするため、警告なしで誤ったコストと誤った割当を返す。

- **3×3 `uint8` (`maximize=True`, `2opt`)**: 報告コスト `1216`（真のコスト `4800.0`）の誤割当 `[1, 2, 0]` を返す一方、同一行列の `float64` 入力では全探索最適解 `[1, 0, 2]`（`5000.0`）を正確に返す。
- **7×7 ランダム `uint8` 200問**: **200/200問すべて**で `uint8` 入力の割当が `float64` 入力より真のコストで劣化した。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数値境界の挙動候補（`numeric-boundary-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** scipy.optimize.quadratic\_assignment(..., method='2opt', options={'maximize': True}) evaluates and maximizes the exact objective trace(A P B^T P^T) for integer-typed matrices.
- **修正・成立条件:** scipy/optimize/\_qap.py:195-200 must promote integer matrices to float/int64 before elementwise multiplication; uint8 wraparound silently returns suboptimal permutation \[1,2,0\] (reported fun=1216, true fun=4800) instead of brute-force optimal \[1,0,2\] (fun=5000), and degrades 200/200 random 7x7 uint8 instances.
- **数値確認:** On 3x3 uint8 QAP (maximize=True, 2opt), reported fun wraps to 1216 (true 4800.0, perm \[1,2,0\]); on 200 random 7x7 uint8 problems, uint8 is strictly worse than float64 200/200 times.
- **対照条件:** On identical float64 matrices, 2opt attains the exact brute-force optimum (5000.0, perm \[1,0,2\] on 3x3).
- **データ整合性:** output.txt logs 3x3 uint8 vs float64 permutations, reported/true costs, brute-force optimum, and 200/200 7x7 degradation rate.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `scipy==1.18.1`（[出典](https://github.com/scipy/scipy/blob/v1.18.1/scipy/optimize/_qap.py#L195)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
