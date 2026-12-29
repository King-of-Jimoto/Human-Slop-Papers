# Provably Robust DPO (rDPO)

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**不偏推定量として定義された損失が、有限標本では下に非有界になる。**

[原論文](https://arxiv.org/abs/2403.00409) · [TRL実装](https://github.com/huggingface/trl/blob/2dee4ef57cb8cefc940612c856ad1700341c3e67/trl/trainer/dpo_trainer.py#L1587-L1590) · [Liger-Kernel実装](https://github.com/linkedin/Liger-Kernel/blob/b8acbbef029e0ee1de00a2b04c4c858d924387cf/src/liger_kernel/chunked_loss/dpo_loss.py#L103-L105) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | **`Critical`** | 数理的性質 | `stdlib` | [Lean 4](../formal/lean/RDPOUnbounded.lean) | `arXiv:2403.00409v2; trl@2dee4ef57cb8cefc940612c856ad1700341c3e67` |
<!-- AUTO-CASE-META:END -->

rDPOは対称ラベル反転ノイズ率 `ε ∈ [0, 0.5)` の下で、clean DPO損失の不偏推定量

`L_rDPO(Δ) = ((1-ε)(-log σ(βΔ)) - ε(-log σ(-βΔ))) / (1-2ε)`

を最小化する。期待値上はノイズなし損失に一致する（`Δ=40, β=0.1, ε=0.1` で `E[rDPO] = 0.018150 == clean`）が、各点の微分 `dL_rDPO/dΔ = β(-(1-ε)σ(-βΔ) - εσ(βΔ))/(1-2ε)` は全域で負である。

そのため `ε=0.1, β=0.1` では `Δ=20` で `-0.1231`、`Δ=80` で `-0.9997` と負に発散し続ける。TRLの `loss_type="robust"` は原論文の式通りの実装である。

一方 Liger-Kernel のコメントはこれを `cDPO / robust loss` と併記しているが、cDPO（`+ε` の混合）とは符号が異なり挙動が正反対（`Δ=80` で `+0.8003`）になる。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/RDPOUnbounded.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** The rDPO loss, an unbiased estimator of the clean DPO loss under label-flip noise, is non-negative for every sample.
- **修正・成立条件:** Unbiasedness holds only in expectation: for eps &gt; 0 the per-sample loss is unbounded below. A non-negative per-sample objective is the +eps mixture (cDPO), which is a different, biased estimator.
- **数値確認:** At beta=0.1, eps=0.1: rDPO(20)=-0.1231, rDPO(40)=-0.4819, rDPO(80)=-0.9997 with negative derivative everywhere.
- **対照条件:** cDPO mixture (+eps) remains strictly positive: cDPO(20)=0.3269, cDPO(40)=0.4181, cDPO(80)=0.8003.
- **データ整合性:** Expectation assertion verifies (1-eps)\*rDPO(+40) + eps\*rDPO(-40) == clean(40) = 0.018150 to &lt;1e-12.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/RDPOUnbounded.lean)
- **固定参照:** `arXiv:2403.00409v2; trl@2dee4ef57cb8cefc940612c856ad1700341c3e67`（[出典](https://arxiv.org/abs/2403.00409)）
- **上流・先行議論:** [github.com (1)](https://github.com/huggingface/trl/blob/2dee4ef57cb8cefc940612c856ad1700341c3e67/trl/trainer/dpo_trainer.py)

</details>
<!-- AUTO-CASE-DETAILS:END -->
