# Muon（微小勾配でのスケール不変性破綻）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**BF16の `X / (X.norm() + 1e-7)` により、微小勾配で `Ortho(cG) = Ortho(G)` が崩れる。**

[参照実装](https://github.com/KellerJordan/Muon/blob/f98f1cacc0263b04290753e32be8d498c1efc806/muon.py#L5-L31) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数値計算 (`numerics`) | `Medium` | 未確認（未報告候補） | `torch-cpu` | スクリプト中心 | `KellerJordan/Muon@f98f1cacc0263b04290753e32be8d498c1efc806` |
<!-- AUTO-CASE-META:END -->

`KellerJordan/Muon`（commit `f98f1cac`）の `zeropower_via_newtonschulz5` は分母に固定 `1e-7` を足して正規化する。`G = s * I_4` の最小反例で出力特異値を測ると：

- `s = 1.0`, `1e-3`（対照）: **`0.71875`**
- `s = 1e-6`: `0.953125`
- `s = 1e-7`: **`1.109375`**
- `s = 1e-12`: **`0.004852`**
- `s = 1e-20`: **`4.866e-11`**

既存の[Muon（Uniform主張）](../Muon%EF%BC%9A%20An%20optimizer%20for%20hidden%20layers%20in%20neural%20networks/)とは別の数値境界現象。調査時点で該当 issue は未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数値境界の挙動候補（`numeric-boundary-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Muon's Newton-Schulz orthogonalization is scale invariant: Ortho(cG) = Ortho(G) for any c &gt; 0.
- **修正・成立条件:** Normalization must be relative to the gradient scale: a fixed 1e-7 added to the norm shrinks small inputs, so singular values match the unit-scale 0.71875 at s=1e-3 but not at s &lt;= 1e-6.
- **数値確認:** For G=s\*I\_4: s=1,1e-3 -&gt; 0.71875; s=1e-6 -&gt; 0.953125; s=1e-7 -&gt; 1.109375; s=1e-12 -&gt; 0.004852; s=1e-20 -&gt; 4.866e-11.
- **対照条件:** Exact scale-invariant normalization should yield 0.71875 at all nonzero scales.
- **データ整合性:** output.txt sweeps 7 gradient magnitudes from 1e0 down to 1e-20 on identical I\_4 direction.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `KellerJordan/Muon@f98f1cacc0263b04290753e32be8d498c1efc806`（[出典](https://github.com/KellerJordan/Muon/blob/f98f1cacc0263b04290753e32be8d498c1efc806/muon.py#L5-L31)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
