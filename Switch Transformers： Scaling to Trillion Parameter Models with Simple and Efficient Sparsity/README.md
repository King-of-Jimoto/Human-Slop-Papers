# Switch Transformers: Scaling to Trillion Parameter Models with Simple and Efficient Sparsity

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**均等配分より小さい損失。**

[原資料の参照元](https://arxiv.org/abs/2101.03961) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `High` | 数理的性質 | `stdlib` | [Lean 4](../formal/lean/SwitchTransformers.lean) · [Rocq](../formal/rocq/SwitchTransformers.v) · [Z3](../formal/z3/verify_all.py) | `arXiv:2101.03961v3` |
<!-- AUTO-CASE-META:END -->

[論文の式(4)〜(6)と直後の説明](https://arxiv.org/pdf/2101.03961)では、均等分布で補助損失が最小になると述べている。正の係数αを除くと、損失は次の形になる。

    L = 2 × (f_A P_A + f_B P_B)

fは実際に各専門家が選ばれた割合、Pは選択前の確率の平均。両者が均等ならLは1になる。

4トークンについて、Aの確率を順に0.51、0.51、0.51、0.01とする。Bの確率は各々の残り。Aは僅差で3回勝ち、残る1回はBが大差で勝つ。

    f = (0.75, 0.25)
    P = (0.385, 0.615)
    L = 2 × (0.75 × 0.385 + 0.25 × 0.615) = 0.885

**均等配分は大域最小ではない。** 一般に L = 1 + 4(f_A − 0.5)(P_A − 0.5) なので、選択回数と平均確率が逆の専門家を支持すると1を下回る。確率はすべて正で、通常のsoftmaxでも実現できる。

ただし、選択先を固定した局所的な勾配は過負荷側の確率を下げる方向に働きうる。上の反例から学習時に負荷分散が機能しないとは言えない。

[既知の解説資料（Zenodo）](https://zenodo.org/records/24896477/files/moe-load-balancing-router-collapse.pdf)も参照。

[検算コード](../verify.py) · [出力](../expected.txt)

![Verification plot](verification.svg)

追加証跡: [reproduce.py](reproduce.py) · [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** Uniform routing (L = 1) is the global minimum of the Switch auxiliary loss.
- **修正・成立条件:** L = 1 + 4(f\_A - 1/2)(P\_A - 1/2) &gt;= 1 holds whenever f\_A = P\_A.
- **数値確認:** Skewed routing (3,1) with probs 0.51/0.01 achieves L=0.8850 (extreme 0.501/0.001 achieves 0.8760), strictly below uniform L=1.0000.
- **対照条件:** Uniform allocation (2,2) gives f\_A=0.500, P\_A=0.500, L=1.0000; identity L=1+4(f\_A-0.5)(P\_A-0.5) holds exactly.
- **データ整合性:** Exact Fraction checks confirm positive softmax-realizable probabilities and algebraic identity agreement on all 3 cases.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** [Lean 4](../formal/lean/SwitchTransformers.lean) · [Rocq](../formal/rocq/SwitchTransformers.v) · [Z3](../formal/z3/verify_all.py)
- **固定参照:** `arXiv:2101.03961v3`（[出典](https://arxiv.org/abs/2101.03961)）
- **上流・先行議論:** [zenodo.org (1)](https://zenodo.org/records/24896477/files/moe-load-balancing-router-collapse.pdf)

</details>
<!-- AUTO-CASE-DETAILS:END -->
