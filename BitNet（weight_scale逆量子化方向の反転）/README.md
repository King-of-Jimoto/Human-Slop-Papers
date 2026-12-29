# BitNet（`weight_scale` 逆量子化方向の反転）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**HF `transformers` の既定 `BitLinear` と `microsoft/BitNet` の GGUF F16/F32 変換器が、`weight_scale` を乗算ではなく除算している。**

[HF参照実装](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/integrations/bitnet.py#L180-L197) · [GGUF変換器](https://github.com/microsoft/BitNet/blob/0b341e582afbf9e1011f24744b554c96a3477eb5/utils/convert-hf-to-gguf-bitnet.py#L800-L808) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | **`Critical`** | 未確認（未報告候補） | `torch-cpu` | スクリプト中心 | `transformers==5.24.1; microsoft/BitNet@0b341e582afbf9e1011f24744b554c96a3477eb5` |
<!-- AUTO-CASE-META:END -->

`microsoft/bitnet-b1.58-2B-4T`（`layer-0 q_proj.weight_scale = 1.21875`）は `bf16` 重みの absmean（`1.218850`）であり、逆量子化では ternary `{-1, 0, 1}` に `weight_scale` を**掛ける**。`AutoBitLinear`（`bitnet.py:281`）と GPU カーネル（`bitnet_kernels.h:82`）は乗算する一方、以下は除算している：

- `transformers` 5.24.1 の `BitLinear.post_quant_process`（`bitnet.py:182`、既定 `linear_class="bitlinear"`）
- `microsoft/BitNet@0b341e58` の `utils/convert-hf-to-gguf-bitnet.py:807, 1108`（F16/F32出力時）

最小反例（`s = 2.0`）では、`AutoBitLinear` 出力 `[1.007874, -2.992126]` に対し `BitLinear` は `[0.251969, -0.748031]`（厳密に **`0.25 = 1/s²`**）。調査時点で該当 issue は未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py)（ロジック最小反例） · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** The legacy BitLinear (linear\_class='bitlinear') and the BitNet GGUF F16/F32 converter dequantize ternary weights with the same weight\_scale convention as AutoBitLinear and the GPU kernel.
- **修正・成立条件:** An absmean weight\_scale s must multiply the ternary weights (or output) on dequantization; dividing by s leaves a factor of 1/s^2 (0.25 for s=2).
- **数値確認:** With ternary weights and s=2.0, true/AutoBitLinear output is \[1.007874, -2.992126\] vs legacy BitLinear \[0.251969, -0.748031\] (exact ratio 0.25 = 1/s^2).
- **対照条件:** AutoBitLinear (bitnet.py:281) multiplies by weight\_scale and matches the GPU kernel and bitnet-b1.58-2B-4T-bf16 absmean convention.
- **データ整合性:** Mirrors transformers/integrations/bitnet.py:182 vs :281 and microsoft/BitNet utils/convert-hf-to-gguf-bitnet.py:807,1108.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `transformers==5.24.1; microsoft/BitNet@0b341e582afbf9e1011f24744b554c96a3477eb5`（[出典](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/integrations/bitnet.py#L180-L197)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
