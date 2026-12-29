# SAELens JumpReLU（論文の ReLU 前活性化の欠落）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`JumpReLU` / `Step` の前に論文 Appendix J の `relu(...)` がなく、負の前活性化で閾値勾配がゼロになる。**

[参照実装](https://github.com/decoderesearch/SAELens/blob/1e3e13f59bdc834c1ebfe46b1d5f674af675c04e/sae_lens/saes/jumprelu_sae.py#L316-L332) · [原論文](https://arxiv.org/abs/2407.14435) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `High` | 未確認（未報告候補） | `torch-cpu` | [Lean 4](../formal/lean/SAELensJumpReLU.lean) | `decoderesearch/SAELens@1e3e13f59bdc834c1ebfe46b1d5f674af675c04e; arXiv:2407.14435v3` |
<!-- AUTO-CASE-META:END -->

`decoderesearch/SAELens`（commit `1e3e13f5`）の `jumprelu_sae.py:322-329` は、`hidden_pre = sae_in @ W_enc + b_enc` を ReLU に通さずそのまま `JumpReLU.apply` へ渡す。順伝播はどちらも `0` だが、逆伝播の矩形カーネル窓 `|x - θ| < bandwidth/2` の判定位置がずれる。

既定値（`θ = 0.01, bandwidth = 0.05`）、`x = -0.02` の最小反例：

- SAELens（生 `x = -0.02`）: JumpReLU 閾値勾配 **`0.0`**、Step 閾値勾配 **`0.0`**
- 論文（`relu(x) = 0.0`）: JumpReLU 閾値勾配 **`-0.2`**、Step 閾値勾配 **`-20.0`**

調査時点で該当 issue は未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py)（ロジック最小反例） · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/SAELensJumpReLU.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** SAELens JumpReLU SAE computes the same threshold gradients as the Appendix J pseudocode of arXiv:2407.14435v3.
- **修正・成立条件:** relu() must be applied to pre-activations before JumpReLU and Step; without it x=-0.02 falls outside the kernel window and both threshold gradients are 0 instead of -0.2 and -20 (forward outputs are unchanged).
- **数値確認:** At default theta=0.01, bandwidth=0.05, raw x=-0.02: SAELens threshold grads are 0.0 / 0.0 vs paper ReLU path -0.2 / -20.0.
- **対照条件:** Forward outputs of JumpReLU and Step are both 0.0 on either path (only the STE gradient window shifts).
- **データ整合性:** Mirrors sae\_lens/saes/jumprelu\_sae.py:23-82,316-332 against arXiv:2407.14435v3 Appendix J pseudocode.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/SAELensJumpReLU.lean)
- **固定参照:** `decoderesearch/SAELens@1e3e13f59bdc834c1ebfe46b1d5f674af675c04e; arXiv:2407.14435v3`（[出典](https://github.com/decoderesearch/SAELens/blob/1e3e13f59bdc834c1ebfe46b1d5f674af675c04e/sae_lens/saes/jumprelu_sae.py#L316-L332)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
