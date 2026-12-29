# DeepSeek-V4（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**SDPA経路で圧縮Attentionが無警告で無効化され、圧縮器はパディングと位置オフセットを無視する。**

[参照実装](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/models/deepseek_v4/modeling_deepseek_v4.py#L849) · [一覧](../README.md)

Transformers 5.24.1 の `models/deepseek_v4/modeling_deepseek_v4.py:849` は `block_bias` の適用を `isinstance(attention_mask, torch.Tensor)` でガードしている。パディングなしの通常SDPA経路では因果マスクが `is_causal=True`（`attention_mask=None`）に畳み込まれるため、末尾に連結された圧縮KVスロットが全クエリから遮蔽される。

最小構成（CPU FP32）で `compressor = None` に置換すると、eager では出力差が CSA `1.423e-01` / HCA `1.113e-01` 出る一方、SDPA では **`0.000e+00`** と差分ゼロで一致する挙動が観察された。

さらに圧縮器はウィンドウ分割に `attention_mask` を反映せず、圧縮エントリのRoPE位置にも `position_ids` を使わない。padトークンIDのみ変更すると出力が CSA `1.812e-01` / HCA `1.143e-01` 変化し、相対位置表現で不変なはずの定数オフセット（`+100`）でも CSA `2.828e-01` / HCA `2.204e-01` 変化する。調査時点で該当issueは未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
