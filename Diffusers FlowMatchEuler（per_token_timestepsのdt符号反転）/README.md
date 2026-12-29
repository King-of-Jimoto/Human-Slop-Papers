# Diffusers FlowMatchEuler（`per_token_timesteps` の `dt` 符号反転）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`per_token_timesteps` 分岐だけが `dt = current_sigma - next_sigma`（正）を計算しており、Euler 更新の符号が反転する。**

[参照実装](https://github.com/huggingface/diffusers/blob/487cf6385ccf61d2bd0d957129084f4106fe4b14/src/diffusers/schedulers/scheduling_flow_match_euler_discrete.py#L495-L520) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | **`Critical`** | 未確認（未報告候補） | `stdlib` | [Lean 4](../formal/lean/DiffusersFlowMatchSign.lean) | `huggingface/diffusers@487cf6385ccf61d2bd0d957129084f4106fe4b14` |
<!-- AUTO-CASE-META:END -->

`huggingface/diffusers`（commit `487cf638`）の `scheduling_flow_match_euler_discrete.py` では：

- `per_token_timesteps` 分岐（505行）: `dt = current_sigma - next_sigma`（正）
- 通常分岐（513行）: `dt = sigma_next - sigma`（負）
- 共通更新（520行）: `prev_sample = sample + dt * model_output`

`sigma = 0.5005 → 0.25075`、`sample = 0.0, model_output = 1.0` の最小反例では、通常分岐が **`-0.249750018`** に対し `per_token_timesteps` 分岐が **`+0.249750018`** と逆方向へ進む。調査時点で該当 issue は未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py)（ロジック最小反例） · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/DiffusersFlowMatchSign.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** FlowMatchEulerDiscreteScheduler.step with per\_token\_timesteps takes the same Euler step direction as the standard branch.
- **修正・成立条件:** Both branches must use dt = sigma\_next - sigma (negative while denoising); the per-token branch computes current\_sigma - next\_sigma, the exact negation.
- **数値確認:** At sigma=0.5005 -&gt; 0.25075, standard dt=-0.249750018 vs per\_token dt=+0.249750018, yielding exact opposite prev\_sample signs.
- **対照条件:** Standard branch (line 513) computes dt = sigma\_next - sigma &lt; 0 and integrates toward sigma=0.
- **データ整合性:** Mirrors scheduling\_flow\_match\_euler\_discrete.py:505,513,520 exactly; verified against pinned scheduler output.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/DiffusersFlowMatchSign.lean)
- **固定参照:** `huggingface/diffusers@487cf6385ccf61d2bd0d957129084f4106fe4b14`（[出典](https://github.com/huggingface/diffusers/blob/487cf6385ccf61d2bd0d957129084f4106fe4b14/src/diffusers/schedulers/scheduling_flow_match_euler_discrete.py#L495-L520)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
