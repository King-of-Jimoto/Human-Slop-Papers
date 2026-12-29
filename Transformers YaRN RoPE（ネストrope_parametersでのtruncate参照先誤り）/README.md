# Transformers YaRN RoPE（ネストrope_parametersでのtruncate参照先誤り）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**層別ネスト `rope_parameters` で親辞書から `truncate` を読んでしまい、層ごとの `truncate=False` が無警告無視され逆周波数が最大40.6%ズレる。**

[実装の参照元](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/modeling_rope_utils.py#L475) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `Medium` | 未確認（未報告候補） | `external-data` | スクリプト中心 | `transformers==5.24.1` |
<!-- AUTO-CASE-META:END -->

Transformers 5.24.1 の `modeling_rope_utils.py:475` は、他のすべての YaRN パラメータを層別辞書 `rope_parameters_dict` から読む一方で、`truncate` のみ `config.rope_parameters.get("truncate", True)` とトップレベル辞書を参照している。

- **層別ネスト設定（`{"full_attention": {..., "truncate": False}}`）**: 層別の `truncate=False` が無警告で無視され、`truncate=True` と完全一致の逆周波数になる（`inv_freq[1]=0.075` vs `0.085399`、`inv_freq[2]=0.005` vs `0.003557`、最大相対誤差 **40.57%**）。
- **対照（フラット設定）**: 同一パラメータのフラット辞書では `truncate=False` が正しく反映される。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Per-layer nested rope\_parameters dicts in YaRN RoPE honor the layer's truncate=False setting identically to flat rope\_parameters configs.
- **修正・成立条件:** modeling\_rope\_utils.py:475 must read rope\_parameters\_dict.get('truncate', True) rather than config.rope\_parameters.get('truncate', True); nested per-layer configs silently fall back to truncate=True (inv\_freq\[2\]=0.005000 vs spec 0.003557, 40.57% relative error).
- **数値確認:** Nested per-layer YaRN config with truncate=False returns inv\_freq identical to truncate=True (\[1.0, 0.075, 0.005, 0.00025\] vs flat spec \[1.0, 0.08539864, 0.00355697, 0.00025\], max relative error 40.57%).
- **対照条件:** Flat YaRN config with identical parameters honors truncate=False accurately.
- **データ整合性:** output.txt logs all 4 frequency bands for flat(False), flat(True), and nested(False) plus exact max relative error.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `transformers==5.24.1`（[出典](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/modeling_rope_utils.py#L475)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
