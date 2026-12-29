# SciPy orthogonal_procrustes（整数行列での回転反転・スケール崩壊）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`B.T @ A` を整数型のまま乗算して桁溢れし、`int8` 同一行列 `M` の整列で単位行列 `+I` ではなく反転行列 `-I` と誤スケールを返す。**

[実装の参照元](https://github.com/scipy/scipy/blob/v1.18.1/scipy/linalg/_procrustes.py#L114) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数値計算 (`numerics`) | **`Critical`** | 未確認（未報告候補） | `external-data` | スクリプト中心 | `scipy==1.18.1` |
<!-- AUTO-CASE-META:END -->

SciPy 1.18.1 の `scipy/linalg/_procrustes.py:114` は、直交プロクルステス問題の核となる積 `(B.T @ xp.conj(A)).T` を整数型のまま計算するため、入力が `int8` 等の整数行列だと警告なしで桁溢れする。

- **`int8` 行列 $M = [[20, 1], [1, 20]]$ の自己整列 `orthogonal_procrustes(M, M)`**: 本来は単位回転 $R = +I$・スケール `802.0` であるべきところ、**180度反転した $R = -I$・スケール `222.0`** をサイレントに返す。
- **対照（`float64` キャスト）**: 同一行列に対して正確に $R = +I$・スケール `802.0` を返す。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数値境界の挙動候補（`numeric-boundary-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** scipy.linalg.orthogonal\_procrustes(M, M) returns the identity rotation R=I and scale=||M||\_F^2 for any non-singular real matrix M, including integer-typed inputs.
- **修正・成立条件:** scipy/linalg/\_procrustes.py:114 must promote integer inputs to float before computing B.T @ A; for int8 M=\[\[20,1\],\[1,20\]\], integer wraparound silently returns R=-I (180-degree flip) and scale=222 instead of R=+I and scale=802.
- **数値確認:** For int8 M=\[\[20,1\],\[1,20\]\], orthogonal\_procrustes(M, M) silently returns R=-I (diag=\[-1,-1\]) and scale=222.0.
- **対照条件:** With float64 cast of the identical matrix, orthogonal\_procrustes returns R=+I (diag=\[1,1\]) and scale=802.0.
- **データ整合性:** output.txt logs exact rotation diagonals and scales for both int8 and float64 runs.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `scipy==1.18.1`（[出典](https://github.com/scipy/scipy/blob/v1.18.1/scipy/linalg/_procrustes.py#L114)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
