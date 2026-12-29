# Layer Normalization

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**出力和はゼロでも、BF16の逆伝播で勾配が残る。**

[実装の境界条件の参照元](https://arxiv.org/abs/1607.06450) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数値計算 (`numerics`) | `Medium` | 既報・関連Issueあり | `torch-cpu` | [Lean 4](../formal/lean/LayerNormRounding.lean) · [Z3](../formal/z3/verify_all.py) | `torch==2.15.0+cu132 (also reproduced on torch==2.16.0+cpu)` |

> [!NOTE]
> **既報・関連 Issue あり:** このケースは上流リポジトリや先行議論で関連報告が確認されている既知の項目です。 関連リンク: [pytorch Issue #211381](https://github.com/pytorch/pytorch/issues/211381)
<!-- AUTO-CASE-META:END -->

スケール1、バイアス0で全成分を足すと、中心化によって任意の入力で和はゼロになる。したがってその入力勾配もゼロになるはずだ。

幅128で 1 + 1/128 と 1 を交互に並べた。CPUで直接BF16を使うと、保存された平均は真値1.00390625から1に丸まり、逆標準偏差は199。

先頭の勾配は−240、隣は0になった。中心化した値の平均が丸めでゼロからずれると、逆伝播の補正項が残る。

先頭の予測値 −2 × (1/256)² × 199³ は約−240.5になる。

全入力から1を引く対照では勾配が消えた。FP32で正規化する場合、w=128・4096ではゼロ、w=768ではL2ノルム0.000423（BF16の4,703.0に対し約1,100万分の1）。幅128・768・4096の記録を添付した。原論文の恒等式と、丸めのあるカーネルを区別する。

## 検証資料

[layer.py](layer.py) · [layer.jsonl](layer.jsonl) · [shift.py](shift.py) · [shift.log](shift.log)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

![Verification plot](verification.svg)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数値境界の挙動候補（`numeric-boundary-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** Zero-sum LayerNorm output guarantees zero input gradient even with rounded saved mean.
- **修正・成立条件:** Zero mean rounding error yields exactly zero residual backward gradient.
- **数値確認:** Direct CPU BF16 LayerNorm on alternating \[1+1/128, 1\] leaves residual input-grad L2 norms of 1,920.0 (w=128), 4,703.0 (w=768), and 10,861.2 (w=4096) despite zero output sum.
- **対照条件:** FP32/upcast/mixed modes give norm=0.0 at w=128 and w=4096, and 0.0004229 (&lt;=0.00043) at w=768; FP64 gives 7.88e-13 at w=768. Shifting inputs by -1 (shift.log) eliminates residual gradients.
- **データ整合性:** layer.jsonl records 15 distinct (width, mode) runs (torch 2.15.0+cu132). Analytic gradient element prediction -2\*(1/256)^2\*199^3 \~= -240.5 matches observed grad\[0\]=-240.0. (pinned\_ref notes separate torch 2.16.0+cpu repro; saved log is from 2.15.0+cu132.)
- **再現コマンド:** `python3 layer.py` / 比較基準: `layer.jsonl`
- **形式検証:** [Lean 4](../formal/lean/LayerNormRounding.lean) · [Z3](../formal/z3/verify_all.py)
- **固定参照:** `torch==2.15.0+cu132 (also reproduced on torch==2.16.0+cpu)`（[出典](https://arxiv.org/abs/1607.06450)）
- **上流・先行議論:** [pytorch Issue #211381](https://github.com/pytorch/pytorch/issues/211381)

</details>
<!-- AUTO-CASE-DETAILS:END -->
