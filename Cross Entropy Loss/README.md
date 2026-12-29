# Cross Entropy Loss

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**同じ確率分布の勾配が共通シフトで逆転する。**

[実装の境界条件の参照元](https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数値計算 (`numerics`) | **`Critical`** | 既報・関連Issueあり | `torch-cpu` | [Lean 4](../formal/lean/CrossEntropyShift.lean) | `torch==2.15.0+cu132` |

> [!NOTE]
> **既報・関連 Issue あり:** このケースは上流リポジトリや先行議論で関連報告が確認されている既知の項目です。 関連リンク: [pytorch Issue #201120](https://github.com/pytorch/pytorch/issues/201120) · [pytorch PR #202038](https://github.com/pytorch/pytorch/pull/202038) · [pytorch PR #202049](https://github.com/pytorch/pytorch/pull/202049)
<!-- AUTO-CASE-META:END -->

正解をクラス0とし、ロジットを (6+(2−s)t, (1−s)t) とする。差は常に6+t。t=0の損失微分は −1/(1+exp(6)) で、sには依存しない。

CPUの直接BF16ではsを0、1、2と変えると勾配が順に正、ゼロ、負になった。正解側の確率が1に丸まる一方、他方の寄与が残る。FP64では3通りとも理論値と一致する範囲だった。

別の境界として、全ロジットがゼロの2クラスで平均損失はlog(2)になる。直接FP16で65,519行から65,520行に増やすと、この環境では損失も勾配もゼロになった。

入力を先にFP32にすると消失しない。これはPyTorchの演算例で、特定の論文には帰属させない。

[既報 PR #202038](https://github.com/pytorch/pytorch/pull/202038)も参照。

## 検証資料

[ce.py](ce.py) · [ce.log](ce.log) · [reduce.py](reduce.py) · [reduce.jsonl](reduce.jsonl)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

![Verification plot](verification.svg)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数値境界の挙動候補（`numeric-boundary-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** Common additive logit shifts remain gradient-invariant under low-precision rounding.
- **修正・成立条件:** Logit differences and exact softmax probabilities are strictly shift-invariant.
- **数値確認:** At gap=6, BF16 gradient flips sign across common shifts s=0,1,2 (+0.00247, 0.0, -0.00247); FP16 zero-logit mean overflows to 0.0/nan at 65,520 rows.
- **対照条件:** FP64 reference stays invariant near -0.0024726 across shifts; casting inputs to FP32 preserves loss=0.69315/3.46574 and nonzero gradients.
- **データ整合性:** Cross-checks ce.log (48 shift/dtype rows) and reduce.jsonl (20 batch-size/cast rows) with unique parameters and no duplicate records.
- **再現コマンド:** `python3 reduce.py` / 比較基準: `reduce.jsonl`
- **形式検証:** [Lean 4](../formal/lean/CrossEntropyShift.lean)
- **固定参照:** `torch==2.15.0+cu132`（[出典](https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html)）
- **上流・先行議論:** [pytorch Issue #201120](https://github.com/pytorch/pytorch/issues/201120) · [pytorch PR #202038](https://github.com/pytorch/pytorch/pull/202038) · [pytorch PR #202049](https://github.com/pytorch/pytorch/pull/202049)

</details>
<!-- AUTO-CASE-DETAILS:END -->
