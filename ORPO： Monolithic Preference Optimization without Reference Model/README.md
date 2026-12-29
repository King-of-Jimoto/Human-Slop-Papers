# ORPO: Monolithic Preference Optimization without Reference Model

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**右端にPADを足すだけで選好の順序が逆転する。**

[原資料の参照元](https://arxiv.org/abs/2403.07691) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | **`Critical`** | 既報・関連Issueあり | `root-stdlib` | [Lean 4](../formal/lean/ORPO.lean) · [Rocq](../formal/rocq/ORPO.v) · [Z3](../formal/z3/verify_all.py) | `xfactlab/orpo@208d2d648068e700cbb1ae0e8320b1dc99b014ec` |

> [!NOTE]
> **既報・関連 Issue あり:** このケースは上流リポジトリや先行議論で関連報告が確認されている既知の項目です。 関連リンク: [orpo Issue #35](https://github.com/xfactlab/orpo/issues/35)
<!-- AUTO-CASE-META:END -->

[ORPOの式(3)、(7)](https://arxiv.org/pdf/2403.07691)と[著者実装のcompute_logps](https://github.com/xfactlab/orpo/blob/208d2d648068e700cbb1ae0e8320b1dc99b014ec/src/orpo_trainer.py#L32-L36)を比較する。予測対象は1位置先だが、応答全体の有効マスクは予測元の位置で読まれる。

入力を「プロンプト、応答、EOS、PAD」とすると、全体のマスクは[1,1,1,0]、プロンプトのマスクは[1,0,0,0]。実装の差し引きでは[1,1,1]が残り、EOSの次にあるPADも採点される。PADを取り除くと[1,1]になる。

1. 同じプロンプトに対し、応答Aの確率を0.55、Bを0.35、続くEOSをともに0.9とする。確率の積はAが0.495、Bが0.315でAが上。
2. EOS後のPADの予測確率をAで0.001、Bで0.9とする。右にPADを追加した場合の積はAが0.000495、Bが0.2835でBが上。

各条件内では両応答の採点長が等しい。幾何平均と対数オッズはどちらも大小関係を保つので、選好項のスコアも逆転する。正解ラベルやモデルの分布は変更していない。余分な位置については[既報 #35](https://github.com/xfactlab/orpo/issues/35)がある。

[検算コード](../verify.py) · [出力](../expected.txt)

## 実装による検算

リンク先の orpo_trainer.py を同じフォルダに置いて [check.py](check.py) を実行する。[出力](results.txt)の post_eos_grad はEOS直後の予測に対する微分。

パディングを足した場合だけ非ゼロになる。後半はPADとEOSが同じIDの場合に正例のEOSも教師ラベルから除かれる挙動を確認する。教師あり損失全体の値は計算していない。

![Verification plot](verification.svg)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** Unshifted response mask subtraction excludes right-side PAD and preserves preference order.
- **修正・成立条件:** Shifting total/prompt masks removes post-EOS PAD; equal positive PAD preserves order.
- **数値確認:** Adding right-side PAD flips log\_odds\_ratio from +0.618 (width=3) to -3.104 (width=4) and turns post\_eos\_grad from \[0.0,0.0\] to \[-0.346,0.093\].
- **対照条件:** Without right-side PAD (width=3), analytic exact value and implementation agree on positive preference (+0.618089) with zero post-EOS gradient.
- **データ整合性:** results.txt verifies both mask-offset preference reversal and PAD==EOS label dropping across identical underlying token probabilities.
- **再現コマンド:** `python3 verify.py`（リポジトリ直下で実行） / 比較基準: `expected.txt`
- **形式検証:** [Lean 4](../formal/lean/ORPO.lean) · [Rocq](../formal/rocq/ORPO.v) · [Z3](../formal/z3/verify_all.py)
- **固定参照:** `xfactlab/orpo@208d2d648068e700cbb1ae0e8320b1dc99b014ec`（[出典](https://arxiv.org/abs/2403.07691)）
- **上流・先行議論:** [orpo Issue #35](https://github.com/xfactlab/orpo/issues/35)

</details>
<!-- AUTO-CASE-DETAILS:END -->
