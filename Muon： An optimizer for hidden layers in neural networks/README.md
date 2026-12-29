# Muon

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**docstringの「出力特異値は Uniform(0.5, 1.5)」という主張が、自身の5ステップ反復で成り立たない。**

[対象コード](https://github.com/KellerJordan/Muon/blob/f98f1cacc0263b04290753e32be8d498c1efc806/muon.py) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `Low` | 未確認（未報告候補） | `torch-cpu` | スクリプト中心 | `KellerJordan/Muon@f98f1cacc0263b04290753e32be8d498c1efc806` |
<!-- AUTO-CASE-META:END -->

`KellerJordan/Muon`（commit `f98f1cac`）の `zeropower_via_newtonschulz5` は係数 `(a, b, c) = (3.4445, -4.7750, 2.0315)` の5次多項式反復について、docstring で `S'_{ii} ~ Uniform(0.5, 1.5)` と記述している。

スカラー特異値写像 `λ -> λ(a + bλ + cλ^2)^2` を `λ=1.0` から追うと、1ステップ目で `0.4914` と下限 `0.5` を割り、その後も `1.2401, 0.5194, 1.1880, 0.4850, 1.2516...` と振動する。正の不動点は `0.75347` と `1.59701` で、後者は上限 `1.5` の外側にある。

実反復（BF16キャスト・Frobenius正規化込み）では、1024×1024 ランダム行列で出力特異値が約 `[0.002, 1.20]` に広がり、微小特異値方向は直交化されず通過しやすい。性能低下の有無は本記録では扱わず、docstring記述の不成立のみを示す。調査時点で該当issueは未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** After five Newton-Schulz steps, the singular values of Muon's update lie in Uniform(0.5, 1.5), as the docstring states.
- **修正・成立条件:** The five-step map does not confine singular values to \[0.5, 1.5\]: lambda=1 maps to 0.4914 after one step, the upper fixed point is 1.59701, and a 1024x1024 input keeps singular values down to 0.002; the documented spectrum must reflect this.
- **数値確認:** One step sends lambda=1.0 -&gt; 0.4914 (&lt;0.5); positive fixed points are 0.75347 and 1.59701 (&gt;1.5); 1024x1024 singular values span \[0.002, 1.202\].
- **対照条件:** Claimed Uniform(0.5, 1.5) floor is 0.500 and ceiling is 1.500.
- **データ整合性:** output.txt prints exact polynomial trajectory, roots, and seeded BF16 matrix SVD bounds.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `KellerJordan/Muon@f98f1cacc0263b04290753e32be8d498c1efc806`（[出典](https://github.com/KellerJordan/Muon/blob/f98f1cacc0263b04290753e32be8d498c1efc806/muon.py)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
