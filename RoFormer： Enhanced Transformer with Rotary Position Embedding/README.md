# RoFormer: Enhanced Transformer with Rotary Position Embedding

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**保存重みが一致しても再読込で回転周波数が変わる。**

[実装の境界条件の参照元](https://arxiv.org/abs/2104.09864) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `Medium` | 既報・関連Issueあり | `external-data` | [Lean 4](../formal/lean/RoFormerReload.lean) | `transformers==5.24.1` |

> [!NOTE]
> **既報・関連 Issue あり:** このケースは上流リポジトリや先行議論で関連報告が確認されている既知の項目です。 関連リンク: [transformers Issue #49288](https://github.com/huggingface/transformers/issues/49288)
<!-- AUTO-CASE-META:END -->

小型Llamaを直接BF16化した経路と、保存してBF16指定で読み直した経路を比較。state_dictの全要素は同じでも、保存対象外のinv_freqが前者でBF16、後者でFP32となった。64成分中63成分に差があった。

3シード、長さ32と1024の連続位置で比較。元の周波数を戻すと出力が完全一致した。

比較対象はTransformersのLlama実装で、RoFormerの実験結果は再評価していない。[既報 #49288](https://github.com/huggingface/transformers/issues/49288)

## 検証資料

[rope.py](rope.py) · [rope.log](rope.log)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

![Verification plot](verification.svg)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** save\_pretrained/from\_pretrained preserves non-persistent inv\_freq dtype across BF16 reload.
- **修正・成立条件:** Restoring the original inv\_freq dtype eliminates reload discrepancy.
- **数値確認:** Direct BF16 cast vs save\_pretrained/from\_pretrained leaves 63/64 inv\_freq components different; max output gap reaches 0.00781 (pos 31) and 0.01172-0.01367 (pos 1023) across 3 seeds.
- **対照条件:** Restoring original inv\_freq yields exact match (restored True, gap=0.0) on all 3 seeds and both sequence lengths.
- **データ整合性:** rope.log records 3 seeds (0, 1, 2) with identical saved state\_dict weights and pos-1023 max gaps of 0.01171875 (seed 0), 0.013671875 (seed 1), and 0.01171875 (seed 2; matches seed 0).
- **再現コマンド:** Requires transformers==5.24.1 and torch; compares BF16 cast vs save\_pretrained/from\_pretrained inv\_freq dtype.
- **形式検証:** [Lean 4](../formal/lean/RoFormerReload.lean)
- **固定参照:** `transformers==5.24.1`（[出典](https://arxiv.org/abs/2104.09864)）
- **上流・先行議論:** [transformers Issue #49288](https://github.com/huggingface/transformers/issues/49288)

</details>
<!-- AUTO-CASE-DETAILS:END -->
