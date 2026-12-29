# Qwen Technical Report

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**キャッシュに2トークン追加すると後の値が前の出力に混ざる。**

[実装の境界条件の参照元](https://arxiv.org/abs/2309.16609) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `High` | 既報・関連Issueあり | `external-data` | [Lean 4](../formal/lean/QwenCache.lean) · [Z3](../formal/z3/verify_all.py) | `Qwen/Qwen-7B@ef3c5c9c57b252f3149c1408daf4d649ec8b6c85` |

> [!NOTE]
> **既報・関連 Issue あり:** このケースは上流リポジトリや先行議論で関連報告が確認されている既知の項目です。 関連リンク: [Qwen Issue #979](https://github.com/QwenLM/Qwen/issues/979)
<!-- AUTO-CASE-META:END -->

初代QwenのSDPA経路で、QとKをゼロ、Vを1,2,3,4,5とした。先頭3個をキャッシュした後、4番目だけを追加すると平均2.5。末尾2個をまとめて追加すると4番目は3になり、5番目を105に変えると23になる。全列一括なら4番目は常に2.5。

[該当コード](https://huggingface.co/Qwen/Qwen-7B/blob/ef3c5c9c57b252f3149c1408daf4d649ec8b6c85/modeling_qwen.py#L501)はクエリ長と鍵長が異なると因果マスクを作らない。6配布先のファイルは同一ハッシュで、動作確認は代表1本。通常の1トークン生成では再現しない。[既報 #979](https://github.com/QwenLM/Qwen/issues/979)

リンク先の modeling_qwen.py を Qwen.txt として配置し、python3 qwen.py を実行する。

## 検証資料

[qwen.py](qwen.py) · [qwen.jsonl](qwen.jsonl) · [revisions.txt](revisions.txt) · [hashes.txt](hashes.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

![Verification plot](verification.svg)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** Multi-token cache append without explicit causal mask matches causal attention output.
- **修正・成立条件:** Causal masking ignores future tokens; unmasked diff equals (v4' - v4)/5.
- **数値確認:** On 2-token cache append with V5=105, token-4 output jumps from 2.5 to 23.0 (identical for padding\_mask false/true).
- **対照条件:** Single-token append and full-sequence evaluation keep token-4 output strictly at 2.5 regardless of V5 in {5, 105}.
- **データ整合性:** hashes.txt confirms all 6 pinned Qwen model repos share identical SHA-256 (7482892d...daac7) across distinct commit revisions in revisions.txt.
- **再現コマンド:** Requires pinned modeling\_qwen.py placed locally as Qwen.txt before running qwen.py.
- **形式検証:** [Lean 4](../formal/lean/QwenCache.lean) · [Z3](../formal/z3/verify_all.py)
- **固定参照:** `Qwen/Qwen-7B@ef3c5c9c57b252f3149c1408daf4d649ec8b6c85`（[出典](https://arxiv.org/abs/2309.16609)）
- **上流・先行議論:** [Qwen Issue #979](https://github.com/QwenLM/Qwen/issues/979)

</details>
<!-- AUTO-CASE-DETAILS:END -->
