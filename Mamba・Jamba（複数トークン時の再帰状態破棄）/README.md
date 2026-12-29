# Mamba・Jamba（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**キャッシュありの複数トークン投入で、再帰状態を破棄してゼロから計算する。**

[既報 #50195](https://github.com/huggingface/transformers/issues/50195) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | **`Critical`** | 既報・関連Issueあり | `external-data` | スクリプト中心 | `transformers==5.24.1` |

> [!NOTE]
> **既報・関連 Issue あり:** このケースは上流リポジトリや先行議論で関連報告が確認されている既知の項目です。 関連リンク: [transformers Issue #50195](https://github.com/huggingface/transformers/issues/50195)
<!-- AUTO-CASE-META:END -->

Transformers 5.24.1 の `models/mamba/modeling_mamba.py:175`（`mamba_selective_scan`）には `initial_state` 引数がなく、再帰状態を渡す分岐は `seq_len == 1` のときのみ動く（444行）。複数トークンをキャッシュ付きで渡すと、`conv_state` は引き継がれる一方、`recurrent_state` だけがゼロ初期化される。`jamba` にも同構造がある。

最小構成（CPU FP32）で `prefill 12 + 1 tok` の最大絶対差は `4.768e-07` だが、`prefill 11 + 3 tok` では **`1.716e-03`** に跳ね上がる。既報 issue #50195（open）。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [harness.py](harness.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** A cached Mamba forward of two or more new tokens continues from the cached recurrent state.
- **修正・成立条件:** mamba\_selective\_scan must accept and use an initial recurrent state for multi-token calls; 1-token cached decoding matches the full forward (4.8e-7), but an 11-token prefill followed by a multi-token chunk differs by 1.7e-3.
- **数値確認:** has initial\_state=False; prefill 11 + 3 tok yields max\_abs\_diff=1.716375e-3.
- **対照条件:** 1-token cached decode (prefill 12 + 1 tok) yields max\_abs\_diff=4.768372e-7.
- **データ整合性:** output.txt inspects mamba\_selective\_scan signature and compares 1-token vs multi-token cached forwards.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `transformers==5.24.1`（[出典](https://github.com/huggingface/transformers/issues/50195)）
- **上流・先行議論:** [transformers Issue #50195](https://github.com/huggingface/transformers/issues/50195)

</details>
<!-- AUTO-CASE-DETAILS:END -->
