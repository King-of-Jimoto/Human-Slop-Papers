# verl（`rollout_rs` K1 棄却サンプリングの境界反転）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`token_k1 = -log_ratio` を `[log(lower), log(upper)]` と直接比較するため、非対称な比の閾値が逆数側へ反転する。**

[参照実装](https://github.com/volcengine/verl/blob/5b337616684d54adbecea4186599725c6c9ce13b/verl/trainer/ppo/rollout_corr_helper.py#L264-L352) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | **`Critical`** | 未確認（未報告候補） | `stdlib` | [Lean 4](../formal/lean/VerlK1Boundary.lean) | `volcengine/verl@5b337616684d54adbecea4186599725c6c9ce13b` |
<!-- AUTO-CASE-META:END -->

`volcengine/verl`（commit `5b337616`）の `rollout_corr_helper.py:265` は `token_k1 = -log_ratio_safe`（`= log(π_rollout / π_train)`）を定義する一方、`303-304, 315-319, 326-333, 345-352` 行で `math.log(lower) <= token_k1 <= math.log(upper)` を判定している。

そのため実際に通る区間は `[1/upper, 1/lower]` に反転する（`token_k1`・`seq_sum_k1`・`seq_mean_k1` すべて）：

- `"0.6_1.6"`: `ρ=0.61`（範囲内）が棄却、`ρ=1.62`（範囲外）が通過
- ドキュメント記載例 `"0.6_1.4"`（`docs/algo/rollout_corr.md:279`）: 実効区間が **`[0.7143, 1.6667]`**

対照の `ρ=1.0` は両条件とも通過する。調査時点で該当 issue は未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py)（ロジック最小反例） · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/VerlK1Boundary.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** verl rollout\_rs token\_k1, seq\_sum\_k1 and seq\_mean\_k1 with lower\_upper thresholds keep samples with lower &lt;= pi\_train/pi\_rollout &lt;= upper.
- **修正・成立条件:** The bounds must be compared with log(pi\_train/pi\_rollout); comparing its negation accepts \[1/upper, 1/lower\] instead. The two coincide only when lower \* upper = 1.
- **数値確認:** For threshold '0.6\_1.6', rho=0.61 is rejected and rho=1.62 is kept; for doc example '0.6\_1.4', the effective kept interval is \[0.7143, 1.6667\] instead of \[0.6, 1.4\].
- **対照条件:** Ratio rho=1.0 is kept identically under both original and inverted bounds.
- **データ整合性:** Pure stdlib math mirror of rollout\_corr\_helper.py:265,303-304,315-319,326-333,345-352; separately executed via stubbed live module.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/VerlK1Boundary.lean)
- **固定参照:** `volcengine/verl@5b337616684d54adbecea4186599725c6c9ce13b`（[出典](https://github.com/volcengine/verl/blob/5b337616684d54adbecea4186599725c6c9ce13b/verl/trainer/ppo/rollout_corr_helper.py#L264-L352)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
