# Transformers SDPA Backend

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`s_aux`（attention sink）がSDPA経路で警告なしに破棄される。**

[参照実装](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/integrations/sdpa_attention.py) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `High` | 未確認（未報告候補） | `external-data` | スクリプト中心 | `transformers==5.24.1` |
<!-- AUTO-CASE-META:END -->

Transformers 5.24.1 の `integrations/sdpa_attention.py` は `s_aux` を受け取らず `**kwargs` として破棄する（`flash_attention.py` 側は実装済み）。`softcap` のような例外送出や警告はない。

最小構成（`deepseek_v4` sliding層、CPU FP32）で `sinks` を書き換えると：

- `sinks=0.0`（初期値）: eager と SDPA の最大差 **`5.740e-02`**（ゼロsinkでもsoftmax分母を消費するため）
- `sinks=+2.0`: eager変化 `1.679e-01`、SDPA変化 **`0.000e+00`**
- `sinks=-3.0`: eager変化 `5.379e-02`、SDPA変化 **`0.000e+00`**

同じ `s_aux` 引数を渡す他モデル（`gpt_oss`、`flint`、`granite_swa`、`granitemoe_swa`、`hy_v4`、`mimo_v2_flash` 等）にも同機構が波及する。調査時点で該当issueは未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Transformers SDPA attention applies s\_aux attention sinks as eager attention does.
- **修正・成立条件:** The SDPA path must implement s\_aux (as flash attention does) or raise; it discards the argument, so changing the sinks moves eager logits (0.17 / 0.054) and leaves SDPA logits unchanged.
- **数値確認:** Changing sinks to +2.0/-3.0 shifts eager by 0.1679 / 0.05379 vs SDPA 0.000; at init sinks=0.0 eager vs SDPA differs by 0.05740.
- **対照条件:** Eager attention applies s\_aux properly and reflects sink magnitude changes.
- **データ整合性:** output.txt records init, +2.0, and -3.0 sink perturbations on identical weights and input IDs.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `transformers==5.24.1`（[出典](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/integrations/sdpa_attention.py)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
