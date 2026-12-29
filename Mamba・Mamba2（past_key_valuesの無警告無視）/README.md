# Mamba・Mamba2（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**旧引数名 `past_key_values=` を警告ゼロで無視し、ステートレスに生成する。**

[参照実装](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/models/mamba2/modeling_mamba2.py) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `Medium` | 未確認（未報告候補） | `external-data` | スクリプト中心 | `transformers==5.24.1` |
<!-- AUTO-CASE-META:END -->

Transformers 5.24.1 の `mamba` / `mamba2` は `@deprecate_kwarg("cache_params", ...)` のみを持つため、`**kwargs` 付きの `forward()` に `past_key_values=` を渡すと例外も警告も出ず無視される。

最小構成（CPU FP32）での `cache=` と `past_key_values=` の比較：

- `mamba`: `cache=` **`9.54e-07`** / `past_key_values=` **`3.22e-01`**（警告 **0件**）
- `mamba2`: `cache=` **`5.96e-07`** / `past_key_values=` **`1.76e+00`**（警告 **0件**）
- 対照の `nemotron_h` / `zamba2` / `qwen3_next`: 両経路とも `1.19e-07〜2.09e-07`（警告 2件）

調査時点で該当issueは未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [harness.py](harness.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Mamba and Mamba2 forward() either honors past\_key\_values= or warns or raises when it is passed.
- **修正・成立条件:** The legacy name must be mapped to cache= (or rejected) with a warning, as nemotron\_h, zamba2 and qwen3\_next do; mamba and mamba2 silently ignore it and lose recurrent context (errors 0.32 and 1.76).
- **数値確認:** mamba: cache=9.54e-7 vs past\_key\_values=3.22e-1 (0 warnings); mamba2: 5.96e-7 vs 1.76e+0 (0 warnings).
- **対照条件:** nemotron\_h/zamba2/qwen3\_next emit 2 warnings and match both paths within 2.09e-7.
- **データ整合性:** output.txt compares cache= vs past\_key\_values= and warning counts across 6 architectures.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `transformers==5.24.1`（[出典](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/models/mamba2/modeling_mamba2.py)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
