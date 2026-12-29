# Min-SNR Diffusion（`_predict_xstart_from_v` の `t.shape` 誤ブロードキャスト）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`_predict_xstart_from_v` が `x_t.shape` ではなく `t.shape` でブロードキャストし、`B != W` でクラッシュ、`B == W` でサイレント誤計算を起こす。**

[参照実装](https://github.com/TiankaiHang/Min-SNR-Diffusion-Training/blob/5189997d6bbde5a1301bcf31a54d2b3589f7309c/guided_diffusion/gaussian_diffusion.py#L393-L398) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | **`Critical`** | 未確認（未報告候補） | `torch-cpu` | スクリプト中心 | `TiankaiHang/Min-SNR-Diffusion-Training@5189997d6bbde5a1301bcf31a54d2b3589f7309c` |
<!-- AUTO-CASE-META:END -->

`TiankaiHang/Min-SNR-Diffusion-Training`（commit `5189997d`）の `guided_diffusion/gaussian_diffusion.py:396-397` は、直前の390行（`_predict_xstart_from_eps`）と異なり `_extract_into_tensor(..., t, t.shape)` を呼んでいる。

- `B=2, 64×64`: `RuntimeError: The size of tensor a (2) must match tensor b (64) at non-singleton dimension 3`
- `B=4, 4×4`: エラーなく通過し、サンプル `0` の列 `j` が `α[t_0]` ではなく `α[t_j]` を乗算する（seed 0 のフル式テストで `x_t.shape` 版との最大絶対差 **`1.889433`**）。

調査時点で該当 issue は未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py)（ロジック最小反例） · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Min-SNR's \_predict\_xstart\_from\_v scales each sample b of x\_t and v by the schedule values at its own timestep t\[b\].
- **修正・成立条件:** \_extract\_into\_tensor must broadcast to x\_t.shape, as \_predict\_xstart\_from\_eps does; broadcasting to t.shape raises when B != W and applies the coefficients of t\[j\] along width column j when B == W.
- **数値確認:** B=2, 64x64 raises RuntimeError; B=4, 4x4 runs silently (sample 0 col 3 of the first term is 0.024489 instead of 0.029985) and the full v-prediction formula differs from the x\_t.shape reference by max 1.889433.
- **対照条件:** Passing x\_t.shape (matching line 390 \_predict\_xstart\_from\_eps) broadcasts cleanly along the batch axis.
- **データ整合性:** Mirrors gaussian\_diffusion.py:393-398 and \_extract\_into\_tensor with a seeded full-formula comparison.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `TiankaiHang/Min-SNR-Diffusion-Training@5189997d6bbde5a1301bcf31a54d2b3589f7309c`（[出典](https://github.com/TiankaiHang/Min-SNR-Diffusion-Training/blob/5189997d6bbde5a1301bcf31a54d2b3589f7309c/guided_diffusion/gaussian_diffusion.py#L393-L398)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
