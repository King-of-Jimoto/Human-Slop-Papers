# DeepSeek-V4（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**SDPA経路で圧縮Attentionが無警告で無効化され、圧縮器はパディングと位置オフセットを無視する。**

[参照実装](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/models/deepseek_v4/modeling_deepseek_v4.py#L849) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `High` | 未確認（未報告候補） | `external-data` | スクリプト中心 | `transformers==5.24.1` |
<!-- AUTO-CASE-META:END -->

Transformers 5.24.1 の `models/deepseek_v4/modeling_deepseek_v4.py:849` は `block_bias` の適用を `isinstance(attention_mask, torch.Tensor)` でガードしている。パディングなしの通常SDPA経路では因果マスクが `is_causal=True`（`attention_mask=None`）に畳み込まれるため、末尾に連結された圧縮KVスロットが全クエリから遮蔽される。

最小構成（CPU FP32）で `compressor = None` に置換すると、eager では出力差が CSA `1.423e-01` / HCA `1.113e-01` 出る一方、SDPA では **`0.000e+00`** と差分ゼロで一致する挙動が観察された。

さらに圧縮器はウィンドウ分割に `attention_mask` を反映せず、圧縮エントリのRoPE位置にも `position_ids` を使わない。padトークンIDのみ変更すると出力が CSA `1.812e-01` / HCA `1.143e-01` 変化し、相対位置表現で不変なはずの定数オフセット（`+100`）でも CSA `2.828e-01` / HCA `2.204e-01` 変化する。調査時点で該当issueは未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** DeepSeek-V4 compressed attention contributes identically under SDPA and eager, and its compressed entries respect attention\_mask and position\_ids.
- **修正・成立条件:** The compressed-slot block bias must also apply on the SDPA is\_causal path (attention\_mask=None), and the compressor must exclude padding and take RoPE positions from position\_ids; removing the compressor currently changes eager output (0.14 / 0.11) but not SDPA output (0.0).
- **数値確認:** Removing compressor shifts eager by 0.1423 (CSA) / 0.1113 (HCA) vs SDPA 0.000; pad-ID change shifts 0.1812 / 0.1143; +100 position shift moves 0.2828 / 0.2204.
- **対照条件:** Eager path includes the compressor bias and drops to 0 only when compressor=None.
- **データ整合性:** output.txt tests both CSA and HCA layer types under identical seeded inputs and weights.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `transformers==5.24.1`（[出典](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/models/deepseek_v4/modeling_deepseek_v4.py#L849)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
