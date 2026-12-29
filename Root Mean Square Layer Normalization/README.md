# Root Mean Square Layer Normalization

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**固定のεがあると小振幅入力でスケール不変性が崩れる。**

[数式の参照元](https://arxiv.org/abs/1910.07467) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `Medium` | 数理的性質 | `stdlib` | [Lean 4](../formal/lean/RMSNorm.lean) · [Rocq](../formal/rocq/RMSNorm.v) · [Z3](../formal/z3/verify_all.py) | `arXiv:1910.07467v1` |
<!-- AUTO-CASE-META:END -->

論文の正規化 x / RMS(x) は正の定数倍で変わらない。実装で分母を √(mean(x²) + ε) とすると、入力をc倍した効果はεをε/c²に置き換えることと等しい。

例としてε = 10⁻⁶、全成分を0.001とする。正規化後の成分の二乗は1/2。入力を2倍にすると4/5になる。εをゼロとする対照はどちらも1。丸めがなくても差が生じる。

これはゼロ除算を避ける設計とのトレードオフ。比較時は[実装のeps](https://docs.pytorch.org/docs/stable/generated/torch.nn.RMSNorm.html)と入力の平均二乗を併記したい。特定のモデルで実害が出たという結果ではない。

[有理数で検算](../identities.py)

![Verification plot](verification.svg)

追加証跡: [reproduce.py](reproduce.py) · [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** RMSNorm with fixed eps &gt; 0 remains strictly scale-invariant for all positive inputs.
- **修正・成立条件:** Scale invariance holds exactly for eps = 0 (and scaling x by c equals scaling eps by 1/c^2).
- **数値確認:** With eps=1e-6, squared output varies across input scale: 0.0588 (0.25x), 0.5000 (1x, x=1e-3), 0.8000 (2x), 0.9901 (10x).
- **対照条件:** Exact eps=0 control stays invariant at 1.000000 across all scales (0.25x through 10x).
- **データ整合性:** Exact Fraction checks verify witness identities 1/2 (1x) vs 4/5 (2x) with zero floating-point rounding.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** [Lean 4](../formal/lean/RMSNorm.lean) · [Rocq](../formal/rocq/RMSNorm.v) · [Z3](../formal/z3/verify_all.py)
- **固定参照:** `arXiv:1910.07467v1`（[出典](https://arxiv.org/abs/1910.07467)）
- **上流・先行議論:** [docs.pytorch.org (1)](https://docs.pytorch.org/docs/stable/generated/torch.nn.RMSNorm.html)

</details>
<!-- AUTO-CASE-DETAILS:END -->
