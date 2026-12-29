# Liger-Kernel VESPO（vLLM `token_mask` の `log(0)` による勾配消失）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`vllm_is_ratio == 0` のトークンをマスクせず `log()` に通す経路では、系列全体の `phi_seq` と損失がゼロ付近まで落ち込む可能性がある。**

[参照実装](https://github.com/linkedin/Liger-Kernel/blob/b8acbbef029e0ee1de00a2b04c4c858d924387cf/src/liger_kernel/chunked_loss/grpo_loss.py#L42-L44) · [既報 #1783](https://github.com/linkedin/Liger-Kernel/issues/1783) · [一覧](../README.md)

`linkedin/Liger-Kernel`（commit `b8acbbef`）の `chunked_loss/grpo_loss.py:42-44, 175-198`（`transformers/grpo_loss.py:85-112` も同様）は `log(importance_sampling_ratio)` をマスク前に計算し、`0.0` を `log(1e-8)` へクランプして系列和に加える。

- TRL参照（ゼロ比トークンをマスク除外）: `phi_seq = [0.922511, 0.952313]`, `loss = 0.08274014`
- Liger（未マスク `log(0)` クランプ）: `phi_seq = [2.517e-15, 8.857e-24]`, `loss = 0.00000000`

既報 issue `#1783`（open）。実関数 `LigerFusedLinearGRPOFunction.ppo_loss_fn` でも同一値を確認済み。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py)（ロジック最小反例） · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。
