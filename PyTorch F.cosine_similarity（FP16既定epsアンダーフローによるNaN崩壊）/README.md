# PyTorch F.cosine_similarity（FP16既定epsアンダーフローによるNaN崩壊）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**既定 `eps=1e-8` が FP16 で `0.0` に丸まり、ゼロベクトル入力で順伝播・逆伝播ともに `NaN` になる。**

[実装の参照元](https://docs.pytorch.org/docs/stable/generated/torch.nn.functional.cosine_similarity.html) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数値計算 (`numerics`) | **`Critical`** | 未確認（未報告候補） | `torch-cpu` | スクリプト中心 | `torch==2.15.0+cu132` |
<!-- AUTO-CASE-META:END -->

PyTorch 2.15.0 の `F.cosine_similarity` はゼロ除算防止のため `eps=1e-8` を既定値としているが、FP16 の最小正非正規化数は `5.96e-8` であるため、`eps=1e-8` は FP16 にキャストされた時点で **`0.0` にアンダーフロー**する。

- **FP16 既定 (`eps=1e-8`)**: ゼロベクトル入力に対して `0 / 0` が発生し、順伝播出力が **`nan`**、逆伝播勾配もすべて **`nan`** になる。
- **対照**: FP16 で `eps=1e-4` を明示した場合、および FP32 既定 (`eps=1e-8`) では順伝播は `0.0`、逆伝播も `NaN` なしで有限に保たれる。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数値境界の挙動候補（`numeric-boundary-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Default eps=1e-8 in F.cosine\_similarity prevents division by zero and NaN outputs across supported floating-point dtypes including float16.
- **修正・成立条件:** eps must be clamped above the dtype's smallest positive subnormal (or computed in FP32); in FP16, eps=1e-8 rounds to 0.0 so a zero vector yields out=NaN and grad=NaN, while eps=1e-4 or FP32 returns finite 0.0.
- **数値確認:** In FP16, torch.tensor(1e-8, dtype=float16)==0.0; F.cosine\_similarity(zero, b, eps=1e-8) returns out=nan and grad\_has\_nan=True.
- **対照条件:** FP16 with eps=1e-4 and FP32 with eps=1e-8 both return out=0.0 and grad\_has\_nan=False.
- **データ整合性:** output.txt records exact FP16 cast of 1e-8 plus forward value and backward NaN flags for bug and both controls.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `torch==2.15.0+cu132`（[出典](https://docs.pytorch.org/docs/stable/generated/torch.nn.functional.cosine_similarity.html)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
