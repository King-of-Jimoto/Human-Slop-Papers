# DeepScaleR: Surpassing O1-Preview with a 1.5B Model by Scaling RL

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**分割に依存する勾配。**

[原資料の参照元](https://huggingface.co/agentica-org/DeepScaleR-1.5B-Preview) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `High` | 既報・関連Issueあり | `root-stdlib` | [Lean 4](../formal/lean/DeepScaleR.lean) · [Rocq](../formal/rocq/DeepScaleR.v) · [Z3](../formal/z3/verify_all.py) | `agentica-project/verl@b76a6826d151e632d6aafbf94e8a6cebb55c6d8b` |

> [!NOTE]
> **既報・関連 Issue あり:** このケースは上流リポジトリや先行議論で関連報告が確認されている既知の項目です。 関連リンク: [huggingface.co (1)](https://huggingface.co/datasets/agentica-org/DeepScaleR-Preview-Dataset/tree/b6ae8c60f5c1f2b594e2140b91c49c9ad0949e29) · [verl Issue #5625](https://github.com/verl-project/verl/issues/5625)
<!-- AUTO-CASE-META:END -->

[DeepScaleRの設定](https://github.com/rllm-org/rllm/blob/591253771fe6aa36b775e6737b89129c1caacc45/scripts/train/run_deepscaler_1.5b_8k.sh)では動的バッチが有効。[方策損失](https://github.com/agentica-project/verl/blob/b76a6826d151e632d6aafbf94e8a6cebb55c6d8b/verl/trainer/ppo/core_algos.py#L294-L302)は有効トークンで平均し、[勾配蓄積時](https://github.com/agentica-project/verl/blob/b76a6826d151e632d6aafbf94e8a6cebb55c6d8b/verl/workers/actor/dp_actor.py#L274-L278)は応答件数の比で重み付けする。

あるパラメータに対するトークンごとの損失微分を、長い応答で[−1,−1,−1,−1]、短い応答で[+2]と仮定する。

- まとめると5トークン平均で (−4 + 2) / 5 = −0.4。
- 1件ずつに分けると各平均を半分ずつ足して (−1 + 2) / 2 = +0.5。

同じ5個の微分でも更新方向が反転する。全トークン平均を保つなら各分割の有効トークン比で重み付けし、応答ごとの均等な重みを保つなら先に応答単位で平均する。どちらを選ぶかは学習目的による。

この例は集約演算だけを取り出したもの。実際の分割器がこの2通りを生成することや、学習全体の勾配が反転することまでは示さない。

[関連する議論 #5072](https://github.com/verl-project/verl/issues/5072)、[既報 #5625](https://github.com/verl-project/verl/issues/5625)も参照。

## 公開訓練データの照合

[DeepScaleRのデータ](https://huggingface.co/datasets/agentica-org/DeepScaleR-Preview-Dataset/tree/b6ae8c60f5c1f2b594e2140b91c49c9ad0949e29)の40,315行を問題文の完全一致でグループ化。異なる整数解が付いた問題文が94件あった。同じ問題文に一つの整数しか返さないなら、各群の整数ラベル数から最多ラベル数を引いた合計146行は同時に満たせない。表記の先頭ゼロは無視した。正解の数学的な判定や訓練誤差の測定ではない。

[MATH-500](https://huggingface.co/datasets/HuggingFaceH4/MATH-500/tree/6e4ed1a2a79af7d8630a6b768ec859cb5af4d3be)との完全一致は訓練7203行目と intermediate_algebra/1849.json。重複だけではモデルが暗記したかは分からない。deepscaler.json を deep.json、test.jsonl を m500.jsonl として audit.py を実行する。[行番号と集計](conflicts.json) · [集計コード](audit.py)

[検算コード](../verify.py) · [出力](../expected.txt)

## 実装の分割器を使った検算

[分割検算](partition.py)は8組各8応答、各組に長さ8000の成功例4本と256の失敗例4本を置き、プロンプト長を100に固定する。先頭のスコア微分はゼロ、以降は系列内平均が成功時1、失敗時10となる合成例。トークン予算16,384と32,768で分割した際に方策項の微分が正から負に変わった。[分割と手計算値](partition.json)を参照。学習全体の更新方向は未評価。

[固定版verl](https://github.com/agentica-project/verl/tree/b76a6826d151e632d6aafbf94e8a6cebb55c6d8b/verl)から utils/seqlen_balancing.py を balance.py、utils/torch_functional.py と trainer/ppo/core_algos.py は元のファイル名で配置し、python3 partition.py を実行する。[補助コード](verify.py)が対象関数を抽出する。

![Verification plot](verification.svg)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** Equal-weight response averaging across dynamic microbatches equals joint token-weighted averaging.
- **修正・成立条件:** Weighting each microbatch mean by valid-token ratio recovers the exact joint mean.
- **数値確認:** Analytical policy gradient flips from -0.4 (joint) to +0.5 (split); pinned verl flips from +0.9156 (budget 16,384) to -0.3792 (budget 32,768).
- **対照条件:** Analytic values match verl outputs to &lt;1e-6 (+0.915615 vs +0.915616; -0.379221 vs -0.379221).
- **データ整合性:** Public dataset audit flags 94 exact-duplicate questions with conflicting integer answers (146 lower-bound rows) and 1 exact overlap with MATH-500.
- **再現コマンド:** `python3 verify.py`（リポジトリ直下で実行） / 比較基準: `expected.txt`
- **形式検証:** [Lean 4](../formal/lean/DeepScaleR.lean) · [Rocq](../formal/rocq/DeepScaleR.v) · [Z3](../formal/z3/verify_all.py)
- **固定参照:** `agentica-project/verl@b76a6826d151e632d6aafbf94e8a6cebb55c6d8b`（[出典](https://huggingface.co/agentica-org/DeepScaleR-1.5B-Preview)）
- **上流・先行議論:** [huggingface.co (1)](https://huggingface.co/datasets/agentica-org/DeepScaleR-Preview-Dataset/tree/b6ae8c60f5c1f2b594e2140b91c49c9ad0949e29) · [verl Issue #5625](https://github.com/verl-project/verl/issues/5625)

</details>
<!-- AUTO-CASE-DETAILS:END -->
