# GQA: Training Generalized Multi-Query Transformer Models from Multi-Head Checkpoints

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**機能が同じ2つのモデルでも、鍵の平均化後に出力が変わる。**

[数式の参照元](https://arxiv.org/abs/2305.13245) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `Medium` | 数理的性質 | `stdlib` | [Lean 4](../formal/lean/GQA.lean) | `arXiv:2305.13245v3` |
<!-- AUTO-CASE-META:END -->

論文の変換手順は同一グループの鍵と値の射影を平均する。平均化前のあるヘッドでQとKの符号を両方反転すると、内積が保存されるので注意出力は変わらない。

2ヘッドともクエリを1、2位置の鍵を(0,1)、値を(0,1)とし、出力射影はヘッド平均にする。元の出力はどちらも sigmoid(1)。第2ヘッドだけ符号反転した等価モデルでも同じになる。

変換後、元のモデルは共有鍵が(0,1)のまま。一方、等価モデルは平均鍵が(0,0)となり、出力は1/2になる。つまり**変換前の関数だけから平均化後の関数は決まらない**。追加学習で回復するか、通常のチェックポイントでどの程度起こるかは未検証。

[検算](../identities.py)

![Verification plot](verification.svg)

追加証跡: [reproduce.py](reproduce.py) · [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** Key mean-pooling preserves equivalence across functionally identical sign-flipped MHA heads.
- **修正・成立条件:** Mean-pooling preserves logits when grouped head keys are already identical.
- **数値確認:** Original (1,1) and sign-flipped (1,-1) both output 0.731059 in MHA; after GQA key averaging, flipped drops to 0.500000 (gap 0.231059).
- **対照条件:** Original parameterization (1,1) is unchanged by GQA mean-pooling (0.731059 -&gt; 0.731059, diff 0.000000).
- **データ整合性:** Asserts distinct parameter tuples, exact pre-pooling functional equality, and post-pooling divergence &gt;0.23.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** [Lean 4](../formal/lean/GQA.lean)
- **固定参照:** `arXiv:2305.13245v3`（[出典](https://arxiv.org/abs/2305.13245)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
