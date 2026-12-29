# Liger-Kernel VESPO（vLLM `token_mask` の `log(0)` による勾配消失）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`vllm_is_ratio == 0` のトークンをマスクせず `log()` に通す経路では、系列全体の `phi_seq` と損失がゼロ付近まで落ち込む可能性がある。**

[参照実装](https://github.com/linkedin/Liger-Kernel/blob/b8acbbef029e0ee1de00a2b04c4c858d924387cf/src/liger_kernel/chunked_loss/grpo_loss.py#L42-L44) · [既報 #1783](https://github.com/linkedin/Liger-Kernel/issues/1783) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | **`Critical`** | 既報・関連Issueあり | `torch-cpu` | スクリプト中心 | `linkedin/Liger-Kernel@b8acbbef029e0ee1de00a2b04c4c858d924387cf` |

> [!NOTE]
> **既報・関連 Issue あり:** このケースは上流リポジトリや先行議論で関連報告が確認されている既知の項目です。 関連リンク: [Liger-Kernel Issue #1783](https://github.com/linkedin/Liger-Kernel/issues/1783)
<!-- AUTO-CASE-META:END -->

`linkedin/Liger-Kernel`（commit `b8acbbef`）の `chunked_loss/grpo_loss.py:42-44, 175-198`（`transformers/grpo_loss.py:85-112` も同様）は `log(importance_sampling_ratio)` をマスク前に計算し、`0.0` を `log(1e-8)` へクランプして系列和に加える。

- TRL参照（ゼロ比トークンをマスク除外）: `phi_seq = [0.922511, 0.952313]`, `loss = 0.08274014`
- Liger（未マスク `log(0)` クランプ）: `phi_seq = [2.517e-15, 8.857e-24]`, `loss = 0.00000000`

既報 issue `#1783`（open）。実関数 `LigerFusedLinearGRPOFunction.ppo_loss_fn` でも同一値を確認済み。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py)（ロジック最小反例） · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** VESPO with a vLLM token\_mask excludes zero-ratio tokens from the sequence importance-sampling weight.
- **修正・成立条件:** Zero vllm\_is\_ratio entries must be masked out before log(); unmasked, they clamp to log(1e-8), phi\_seq collapses from about \[0.92, 0.95\] to \[2.5e-15, 8.9e-24\], and the loss becomes 0.
- **数値確認:** Zeroed vllm\_is\_ratio token drives phi\_seq from 0.922511 / 0.952313 down to 2.517e-15 / 8.857e-24; total loss collapses to 0.00000000 vs expected 0.08274014.
- **対照条件:** Masking out zero-ratio tokens before log() restores phi\_seq=\[0.922511, 0.952313\] and loss=0.08274014.
- **データ整合性:** Mirrors grpo\_loss.py:42-44,175-198; identical values verified on live LigerFusedLinearGRPOFunction.ppo\_loss\_fn.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `linkedin/Liger-Kernel@b8acbbef029e0ee1de00a2b04c4c858d924387cf`（[出典](https://github.com/linkedin/Liger-Kernel/blob/b8acbbef029e0ee1de00a2b04c4c858d924387cf/src/liger_kernel/chunked_loss/grpo_loss.py#L42-L44)）
- **上流・先行議論:** [Liger-Kernel Issue #1783](https://github.com/linkedin/Liger-Kernel/issues/1783)

</details>
<!-- AUTO-CASE-DETAILS:END -->
