# LoRA: Low-Rank Adaptation of Large Language Models

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**初期出力が同一でも最初の更新は初期行列の向きに依存する。**

[数式の参照元](https://arxiv.org/abs/2106.09685) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `Medium` | 数理的性質 | `stdlib` | [Lean 4](../formal/lean/LoRA.lean) | `arXiv:2106.09685v2` |
<!-- AUTO-CASE-META:END -->

原論文§4.1の ΔW = BA でBをゼロとし、倍率とSGDの学習率を1に固定する。実効重みの損失勾配をGとすると、初回はAの勾配がゼロ、Bの勾配がGAᵀ。更新後の差分は −GAᵀA になる。

G=(1,0) でランク1のAを(1,0)にすると差分は(−1,0)、(0,1)ならゼロ。同じ初期出力かつ同じノルムでも、更新可能な方向が違う。直交は構成した極端な例であり、連続乱数で頻発するという意味ではない。

[LoRA-GA](https://arxiv.org/abs/2407.05000)は初回の勾配整合を明示的に扱う。これは既知の設計上の性質で、実装ミスではない。

[検算](../identities.py)

![Verification plot](verification.svg)

追加証跡: [reproduce.py](reproduce.py) · [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** First-step LoRA update at B=0 depends only on the norm of A, not its orientation.
- **修正・成立条件:** Unit-norm A aligned with G recovers the full negative gradient direction.
- **数値確認:** With B=0 and unit ||A||=1, first-step update norm decreases monotonically from 1.0000 (0 deg) through 0.7071 (45 deg) to 0.0000 (90 deg).
- **対照条件:** Aligned initialization (0 deg) achieves full gradient projection norm 1.0000 under identical zero initial delta-W.
- **データ整合性:** Asserts constant unit norm across all 5 orientations and strict monotonic attenuation of ||delta W\_1||.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** [Lean 4](../formal/lean/LoRA.lean)
- **固定参照:** `arXiv:2106.09685v2`（[出典](https://arxiv.org/abs/2106.09685)）
- **上流・先行議論:** [arXiv:2407.05000](https://arxiv.org/abs/2407.05000)

</details>
<!-- AUTO-CASE-DETAILS:END -->
