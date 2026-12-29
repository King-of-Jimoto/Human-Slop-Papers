# Auxiliary-Loss-Free Load Balancing Strategy for Mixture-of-Experts

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**平均が均等でも各回は偏る。**

[原資料の参照元](https://arxiv.org/abs/2408.15664) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `Medium` | 数理的性質 | `stdlib` | [Lean 4](../formal/lean/AuxLossFree.lean) · [Rocq](../formal/rocq/AuxLossFree.v) · [Z3](../formal/z3/verify_all.py) | `arXiv:2408.15664v1` |
<!-- AUTO-CASE-META:END -->

[論文のAlgorithm 1](https://arxiv.org/pdf/2408.15664)では、平均より割り当ての多い専門家のバイアスを固定幅uだけ下げ、少ない側を同じ幅だけ上げる。

毎回2トークンがともにスコア(0.51, 0.49)を返すとする。更新幅は例示用に0.02とし、モデル本体は固定する。

1. 初期バイアス(0, 0)では両方ともAへ行く。更新後は(−0.02, +0.02)。
2. 次は補正後のスコアが(0.49, 0.51)になり、両方ともBへ行く。更新後は(0, 0)に戻る。

2回をまとめると均等でも、各回では片方が全件を処理する。スコア差が正で2u未満なら同じ構成が成立する。

実際の学習では入力と重みが変わるため、これは振動が可能な条件だけを示す。検証時には累積件数に加えてステップごとの最大負荷も見る必要がある。

原論文も負荷の偏りを測るMaxVioを扱っている。[既知の解説資料（Zenodo）](https://zenodo.org/records/24896477/files/moe-load-balancing-router-collapse.pdf)も参照。

[検算コード](../verify.py) · [出力](../expected.txt)

![Verification plot](verification.svg)

追加証跡: [reproduce.py](reproduce.py) · [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** Cumulative balanced load across steps implies balanced load at every individual step.
- **修正・成立条件:** When per-step raw scores assign (1,1), bias stays 0 and per-step load stays balanced.
- **数値確認:** 6-step cumulative load is (6,6), yet every step routes 2-0 or 0-2 tokens (max\_vio=0.50).
- **対照条件:** Scores (0.51,0.49) yield balanced (1,1) load, zero bias drift, and max\_vio=0.00 at every step.
- **データ整合性:** Checks conservation of token count per step and exact Fraction bias trajectory across 6 steps.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** [Lean 4](../formal/lean/AuxLossFree.lean) · [Rocq](../formal/rocq/AuxLossFree.v) · [Z3](../formal/z3/verify_all.py)
- **固定参照:** `arXiv:2408.15664v1`（[出典](https://arxiv.org/abs/2408.15664)）
- **上流・先行議論:** [zenodo.org (1)](https://zenodo.org/records/24896477/files/moe-load-balancing-router-collapse.pdf)

</details>
<!-- AUTO-CASE-DETAILS:END -->
