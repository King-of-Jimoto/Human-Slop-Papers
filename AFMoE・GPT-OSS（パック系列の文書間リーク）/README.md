# AFMoE・GPT-OSS（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`mask_kwargs` が `position_ids` を渡さず、パック系列で文書境界を越えて注意が漏れる。**

[関連 #51072](https://github.com/huggingface/transformers/issues/51072) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | **`Critical`** | 既報・関連Issueあり | `external-data` | スクリプト中心 | `transformers==5.24.1` |

> [!NOTE]
> **既報・関連 Issue あり:** このケースは上流リポジトリや先行議論で関連報告が確認されている既知の項目です。 関連リンク: [transformers Issue #51072](https://github.com/huggingface/transformers/issues/51072)
<!-- AUTO-CASE-META:END -->

Transformers 5.24.1 の `models/afmoe/modeling_afmoe.py:555-560` および `models/gpt_oss/modeling_gpt_oss.py:461-468` は、`create_causal_mask` へ渡す `mask_kwargs` に `position_ids` を含めていない。そのため `position_ids` のリセットによる文書パック検出が発動せず、2番目の文書が1番目の文書へ注意を向ける（`use_cache=False` 時）。

最小構成（CPU FP32）での文書B出力と単独実行の最大絶対差：

- AFMoE（3シード）: **`4.088e-01` / `4.229e-01` / `5.486e-01`**（明示ブロック対角マスクでは `8.94e-08〜2.09e-07`）
- GPT-OSS: **`8.3378e-02`**（対照の Llama: `1.192e-07`）、パック損失 `4.864902` vs 文書別平均 `4.858781`

![Verification plot](verification.svg)

## 検証資料

[repro_afmoe.py](repro_afmoe.py) · [afmoe.txt](afmoe.txt) · [repro_gptoss.py](repro_gptoss.py) · [gptoss.txt](gptoss.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** AFMoE and GPT-OSS in Transformers 5.24.1 keep packed documents isolated when position\_ids restarts at 0 per document (use\_cache=False, no explicit mask), so a later document's logits equal its standalone logits.
- **修正・成立条件:** create\_causal\_mask can only detect document boundaries if mask\_kwargs forwards position\_ids; a block-diagonal causal mask isolates the documents (AFMoE document-B logits then match the standalone run within 2.1e-7).
- **数値確認:** AFMoE doc-B leak across 3 seeds: 0.4088, 0.4229, 0.5486; GPT-OSS doc-B leak: 0.083378 (packed loss 4.864902 vs 4.858781).
- **対照条件:** Explicit block-diagonal mask on AFMoE yields 8.94e-8..2.09e-7; Llama control yields 1.19e-7.
- **データ整合性:** afmoe.txt (3 seeds) and gptoss.txt (matched Llama control) verify both architectures separately.
- **再現コマンド:** `python3 repro_afmoe.py` / 比較基準: `afmoe.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `transformers==5.24.1`（[出典](https://github.com/huggingface/transformers/issues/51072)）
- **上流・先行議論:** [transformers Issue #51072](https://github.com/huggingface/transformers/issues/51072)

</details>
<!-- AUTO-CASE-DETAILS:END -->
