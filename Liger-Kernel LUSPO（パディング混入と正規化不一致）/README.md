# Liger-Kernel LUSPO（パディング混入と正規化不一致）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`loss_type="luspo"` が `per_token_loss` に `attention_mask` を掛けず、`token` レベルや `beta != 0` でパディングが混入する。**

[参照実装](https://github.com/linkedin/Liger-Kernel/blob/b8acbbef029e0ee1de00a2b04c4c858d924387cf/src/liger_kernel/chunked_loss/grpo_loss.py#L246-L249) · [既報 #1710](https://github.com/linkedin/Liger-Kernel/issues/1710) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `High` | 既報・関連Issueあり | `torch-cpu` | スクリプト中心 | `linkedin/Liger-Kernel@b8acbbef029e0ee1de00a2b04c4c858d924387cf` |

> [!NOTE]
> **既報・関連 Issue あり:** このケースは上流リポジトリや先行議論で関連報告が確認されている既知の項目です。 関連リンク: [Liger-Kernel Issue #1710](https://github.com/linkedin/Liger-Kernel/issues/1710)
<!-- AUTO-CASE-META:END -->

`linkedin/Liger-Kernel`（commit `b8acbbef`）の `chunked_loss/grpo_loss.py:246-249`（`ops/grpo_loss.py:583-584`, `transformers/grpo_loss.py:180-182` も同様）は `(per_token_loss * attention_mask.sum(1, keepdim=True)).sum() / (B * T)` を計算しており、`attention_mask` を乗じない。

- `sequence, beta=0.0`（対照）: 差 **`0.000000`**
- `sequence, beta=0.04`: 差 **`-0.035914`**
- `token, beta=0.0`: 差 **`-0.028887`**
- `token, beta=0.04`: 差 **`-0.064801`**

既報 issue `#1710`（open）。実カーネル関数 `LigerFusedLinearGRPOFunction.ppo_loss_fn` でも同一値を確認済み。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py)（ロジック最小反例） · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Liger-Kernel loss\_type='luspo' matches TRL for every importance\_sampling\_level and beta.
- **修正・成立条件:** per\_token\_loss must be masked before reduction, (per\_token\_loss \* attention\_mask).sum(-1).mean(); only the sequence-level beta=0 case, where per\_token\_loss has shape (B,1), currently matches.
- **数値確認:** Diff vs TRL: sequence+beta=0.04 is -0.035914; token+beta=0.0 is -0.028887; token+beta=0.04 is -0.064801.
- **対照条件:** sequence+beta=0.0 matches TRL exactly (diff=0.000000) because per\_token\_loss is broadcast (B,1).
- **データ整合性:** Mirrors grpo\_loss.py:246-249; identical numbers verified on live LigerFusedLinearGRPOFunction.ppo\_loss\_fn.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `linkedin/Liger-Kernel@b8acbbef029e0ee1de00a2b04c4c858d924387cf`（[出典](https://github.com/linkedin/Liger-Kernel/blob/b8acbbef029e0ee1de00a2b04c4c858d924387cf/src/liger_kernel/chunked_loss/grpo_loss.py#L246-L249)）
- **上流・先行議論:** [Liger-Kernel Issue #1710](https://github.com/linkedin/Liger-Kernel/issues/1710)

</details>
<!-- AUTO-CASE-DETAILS:END -->
