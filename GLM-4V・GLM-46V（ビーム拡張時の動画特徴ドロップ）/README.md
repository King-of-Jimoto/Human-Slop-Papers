# GLM-4V・GLM-46V（Transformers 5.24.1）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**動画プレースホルダーに `image_token_id` を使う一方、ビーム拡張は `video_token_id` を数えるため特徴が全脱落する。**

[既報 #49274](https://github.com/huggingface/transformers/issues/49274) · [関連 PR #52199](https://github.com/huggingface/transformers/pull/52199) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | **`Critical`** | 既報・関連Issueあり | `external-data` | スクリプト中心 | `transformers==5.24.1` |

> [!NOTE]
> **既報・関連 Issue あり:** このケースは上流リポジトリや先行議論で関連報告が確認されている既知の項目です。 関連リンク: [transformers Issue #49274](https://github.com/huggingface/transformers/issues/49274) · [transformers PR #52199](https://github.com/huggingface/transformers/pull/52199)
<!-- AUTO-CASE-META:END -->

Transformers 5.24.1 の `glm4v` / `glm46v`（および同系 `glm4v_moe` / `glm_ocr`）は動画プレースホルダーを `image_token_id` として展開する一方、ビーム拡張処理は `video_token_id` の出現数を参照する。`expand_size=2` の最小検証では `glm46v`・`glm4v` とも画像特徴は 2 グループ得られるが、動画特徴は **0 グループ** になる。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** GLM-4V and GLM-4.6V beam expansion preserves video features as it does image features.
- **修正・成立条件:** Expansion must count the placeholder id actually present in input\_ids: video frames use image\_token\_id, so counting video\_token\_id yields 0 feature groups, while counting a placeholder that occurs yields the expected 2.
- **数値確認:** expand\_size=2 yields 0 video feature groups (expected 2) for both glm46v and glm4v.
- **対照条件:** Image features yield 2 groups; video with video\_token\_id placeholder also yields 2 groups.
- **データ整合性:** output.txt tests both models across bug, image control, and placeholder-ID control.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `transformers==5.24.1`（[出典](https://github.com/huggingface/transformers/issues/49274)）
- **上流・先行議論:** [transformers Issue #49274](https://github.com/huggingface/transformers/issues/49274) · [transformers PR #52199](https://github.com/huggingface/transformers/pull/52199)

</details>
<!-- AUTO-CASE-DETAILS:END -->
