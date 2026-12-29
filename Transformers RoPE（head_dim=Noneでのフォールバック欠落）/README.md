# Transformers RoPE（head_dim=Noneでのフォールバック欠落）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`dynamic`/`yarn`/`longrope` が `getattr(config, 'head_dim', ...)` で `None` をそのまま受け取り `TypeError` でクラッシュする（`linear`/`llama3` と不一致）。**

[実装の参照元](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/modeling_rope_utils.py#L324) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `Medium` | 未確認（未報告候補） | `external-data` | スクリプト中心 | `transformers==5.24.1` |
<!-- AUTO-CASE-META:END -->

Transformers 5.24.1 の `modeling_rope_utils.py` では、`linear`（180行）と `llama3`（638行）が `getattr(config, "head_dim", None) or config.hidden_size // config.num_attention_heads` を使うのに対し、`dynamic`（324行）・`yarn`（415行）・`longrope`（548行）は `or` フォールバックが欠落している。

- `head_dim=None` を宣言する標準的な Config（41モデル設定で実在）を渡すと、**`dynamic`・`yarn`・`longrope` はすべて `TypeError` でクラッシュ**する。
- **対照**: 同一の Config で `linear` と `llama3` は正常に長さ 8 の逆周波数テンソルを返す。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** All RoPE scaling parameter calculators in modeling\_rope\_utils.py fall back to hidden\_size // num\_attention\_heads when config.head\_dim is None.
- **修正・成立条件:** modeling\_rope\_utils.py lines 324, 415, and 548 must use `getattr(config, 'head_dim', None) or config.hidden_size // config.num_attention_heads` like linear (line 180) and llama3 (line 638); currently dynamic, yarn, and longrope raise TypeError on valid configs with head\_dim=None.
- **数値確認:** With head\_dim=None (hidden\_size=64, num\_attention\_heads=4), dynamic, yarn, and longrope all raise TypeError.
- **対照条件:** On the identical config, linear and llama3 succeed and return inv\_freq of length 8.
- **データ整合性:** output.txt logs outcomes for all 5 RoPE parameter calculators on the exact same config.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `transformers==5.24.1`（[出典](https://github.com/huggingface/transformers/blob/v5.24.1/src/transformers/modeling_rope_utils.py#L324)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
