# Nemotron ASR Streaming（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**チャンク0で1層目の有効フレーム数計上が1枚少なく出力が最大約40%ずれ、eager経路ではマスク反転で全NaNになる。**

[関連 PR #48817](https://github.com/huggingface/transformers/pull/48817) · [関連 PR #49721](https://github.com/huggingface/transformers/pull/49721) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | **`Critical`** | 未確認（未報告候補） | `external-data` | スクリプト中心 | `transformers==5.24.1` |
<!-- AUTO-CASE-META:END -->

Transformers 5.24.1 の `models/nemotron_asr_streaming/modeling_nemotron_asr_streaming.py` には2件の欠陥がある。

1. **チャンク0フレーム数過小計上（296〜303行、調査時点未報告）**: `output_length(streaming=True)` が `left_pad = k - s` を使うが、チャンク0は実際には `left_pad_init = k - 1` のゼロを前置する。`T=49, k=3, s=2` では1層目の実フレーム25に対し24と報告し（チャンク1は24/24で一致）、`_mask_subsampled_frames` が1層目の有効末尾フレームをゼロ化するため、パッチ適用版とのサブサンプラ出力差が `max|diff| = 1.429e-01`（`T=49`、相対 `38.4%`）〜 `1.530e-01`（`T=161`、相対 `40.1%`）に達する。
2. **eagerマスク反転（615行、既報）**: 0/`-inf` の float マスクに `logical_not()` を適用し、マスク率 `1.000` となって出力が全フレーム NaN になる（SDPA の bool マスクは影響なし）。

![Verification plot](verification.svg)

## 検証資料

[repro_chunk0.py](repro_chunk0.py) · [chunk0.txt](chunk0.txt) · [repro_mask_inv.py](repro_mask_inv.py) · [mask_inv.txt](mask_inv.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Nemotron ASR Streaming's output\_length(streaming=True) matches the convolution's frame count on chunk 0, and its eager encoder applies the attention mask with the correct polarity.
- **修正・成立条件:** Chunk 0 must use left\_pad\_init = kernel - 1 (T=49 gives 25 frames, not 24), and the additive eager mask must not be inverted with logical\_not(), which masks every allowed position and yields all-NaN output.
- **数値確認:** Chunk 0 T=49, k=3, s=2 reports 24 frames instead of 25 (1 valid frame zeroed); eager mask inversion yields masked\_fraction=1.000 and all-NaN output.
- **対照条件:** Chunk 1 matches 24/24; SDPA bool mask gives masked\_fraction=0.000 and zero NaNs.
- **データ整合性:** chunk0.txt checks chunk 0 vs offline vs chunk 1; mask\_inv.txt verifies eager vs sdpa mask polarity.
- **再現コマンド:** `python3 repro_chunk0.py` / 比較基準: `chunk0.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `transformers==5.24.1`（[出典](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/models/nemotron_asr_streaming/modeling_nemotron_asr_streaming.py#L296-L303)）
- **上流・先行議論:** [transformers PR #48817](https://github.com/huggingface/transformers/pull/48817) · [transformers PR #49721](https://github.com/huggingface/transformers/pull/49721)

</details>
<!-- AUTO-CASE-DETAILS:END -->
