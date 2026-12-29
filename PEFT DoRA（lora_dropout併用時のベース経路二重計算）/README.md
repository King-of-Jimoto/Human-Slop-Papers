# PEFT DoRA（`lora_dropout` 併用時のベース経路二重計算）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**訓練時に `lora_dropout > 0` を指定すると、DoRA が `base_layer(x_drop)` を再計算しつつ未ドロップの `base_layer(x)` を加算する。**

[参照実装](https://github.com/huggingface/peft/blob/ffbece50fa9bb146853a28e92e5cc4cb9f4a31af/src/peft/tuners/lora/variants.py#L241-L247) · [関連 #4381](https://github.com/huggingface/peft/issues/4381) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `High` | 未確認（未報告候補） | `torch-cpu` | スクリプト中心 | `peft@ffbece50fa9bb146853a28e92e5cc4cb9f4a31af` |
<!-- AUTO-CASE-META:END -->

`huggingface/peft`（commit `ffbece50`）の `variants.py:241-247` は、訓練かつ `lora_dropout` 有効時に `x = dropout(x)` として `base_result = None` を `DoraLinearLayer`（`dora.py:155-165`）へ渡す。その結果、`DoraLinearLayer` が `(mag_norm_scale - 1) * F.linear(x_drop, W)` を返す一方、`Linear.forward` 側は未ドロップの `base_layer(x)`（バイアス込み）を加算する。`ConvNd` 側（`variants.py:451-465`）も同じ構造。

`repro.py`（上記ロジックの FP64 最小反例、`p=0.5` の固定マスク）では、正しい DoRA との最大差が **`1.020454`**。ドロップアウト無効の対照は `< 1e-12` で一致する。

隣接する open issue `#4381` は Conv の bf16/fp16 型クラッシュのみを報告しており、本数式不一致は調査時点で未報告。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py)（ロジック最小反例） · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** With lora\_dropout &gt; 0 in training, PEFT DoRA drops out only the LoRA branch and applies the DoRA magnitude to the undropped base output.
- **修正・成立条件:** The base term must be computed from the undropped input (scale \* W x + bias), with dropout confined to the LoRA branch; PEFT instead adds (scale - 1) \* W x\_drop to W x. Without dropout the two agree within 1e-12.
- **数値確認:** With a fixed p=0.5 dropout mask, FP64 max|actual - correct DoRA| = 1.020454.
- **対照条件:** With dropout disabled (x\_drop == x), actual and correct DoRA agree to &lt;1e-12.
- **データ整合性:** Pure-tensor mirror of variants.py:241-247 and dora.py:155-165 (base\_result=None path).
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `peft@ffbece50fa9bb146853a28e92e5cc4cb9f4a31af`（[出典](https://github.com/huggingface/peft/blob/ffbece50fa9bb146853a28e92e5cc4cb9f4a31af/src/peft/tuners/lora/variants.py#L241-L247)）
- **上流・先行議論:** [peft Issue #4381](https://github.com/huggingface/peft/issues/4381)

</details>
<!-- AUTO-CASE-DETAILS:END -->
