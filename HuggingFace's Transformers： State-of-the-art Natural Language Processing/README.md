# HuggingFace's Transformers: State-of-the-art Natural Language Processing

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**左パディングが生成制約でEOS禁止として働く。**

[実装の境界条件の参照元](https://arxiv.org/abs/1910.03771) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `Medium` | 既報・関連Issueあり | `external-data` | [Lean 4](../formal/lean/HFLeftPad.lean) | `huggingface/transformers@aeedfcfe01a2e3a893812e151563f03eac7d31de` |

> [!NOTE]
> **既報・関連 Issue あり:** このケースは上流リポジトリや先行議論で関連報告が確認されている既知の項目です。 関連リンク: [transformers PR #52033](https://github.com/huggingface/transformers/pull/52033)
<!-- AUTO-CASE-META:END -->

Transformers 5.24.1でEOSとPADをともに0に設定。encoder_no_repeat_ngram_size=1を使うと、[生成制約の処理](https://github.com/huggingface/transformers/blob/aeedfcfe01a2e3a893812e151563f03eac7d31de/src/transformers/generation/logits_process.py)が元の入力IDにある左PADまで禁止対象に含める。

注意マスクを明示しても、単独入力では選べるEOSがパディング時に選べなくなった。

Llama、Qwen2、Mistralの小型ランダムモデル各3シード。constraints.pyではEOSバイアスとtop-pを使用、unbiased.pyでは両方を除いた。

出力の3組は順に単独、パディングあり、パディングありで制約なし。末尾は加工前ロジットの最大差。

禁止語指定も別に記録した。[関連PR](https://github.com/huggingface/transformers/pull/52033)。ライブラリの後年の実装に関する検証。

## 検証資料

[constraints.py](constraints.py) · [constraints.txt](constraints.txt) · [unbiased.py](unbiased.py) · [control.txt](control.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

![Verification plot](verification.svg)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** Left padding never blocks EOS under encoder\_no\_repeat\_ngram\_size=1 when PAD == EOS.
- **修正・成立条件:** Filtering PAD tokens before n-gram banning preserves EOS availability.
- **数値確認:** On encoder rows (9 of 27 per file), EOS(=0) is selected 9/9 unpadded vs 0/9 left-padded under encoder\_no\_repeat\_ngram\_size=1. Note: all 9 Mistral rows in both constraints.txt and control.txt match the corresponding Llama rows bit-for-bit (effectively 2 distinct model outputs: Llama/Mistral and Qwen2).
- **対照条件:** Removing the constraint on the same left-padded inputs restores EOS selection to 9/9; unbiased control logs raw logit max diffs &lt;=4.47e-8.
- **データ整合性:** constraints.txt and control.txt contain 27 rows each (3 models x 3 seeds x 3 constraints) with identical Mistral==Llama rows (9/9 in both files) and distinct Qwen2 rows (0/9 match vs Llama), explicitly disclosed as a cross-label identity note.
- **再現コマンド:** Requires transformers==5.24.1 to run constraints.py and unbiased.py.
- **形式検証:** [Lean 4](../formal/lean/HFLeftPad.lean)
- **固定参照:** `huggingface/transformers@aeedfcfe01a2e3a893812e151563f03eac7d31de`（[出典](https://arxiv.org/abs/1910.03771)）
- **上流・先行議論:** [transformers PR #52033](https://github.com/huggingface/transformers/pull/52033)

</details>
<!-- AUTO-CASE-DETAILS:END -->
