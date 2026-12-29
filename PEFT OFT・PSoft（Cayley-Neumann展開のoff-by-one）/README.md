# PEFT OFT・PSoft（Cayley–Neumann 展開の off-by-one）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`range(3, num_neumann_terms - 1)` の off-by-one により、`t=5` が4次多項式になり直交性誤差が5項積の約27倍になる。**

[OFT参照実装](https://github.com/huggingface/peft/blob/ffbece50fa9bb146853a28e92e5cc4cb9f4a31af/src/peft/tuners/oft/layer.py#L145-L158) · [PSoft参照実装](https://github.com/huggingface/peft/blob/ffbece50fa9bb146853a28e92e5cc4cb9f4a31af/src/peft/tuners/psoft/layer.py#L137-L155) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `Medium` | 未確認（未報告候補） | `torch-cpu` | [Lean 4](../formal/lean/PEFTCayleyOffByOne.lean) | `peft@ffbece50fa9bb146853a28e92e5cc4cb9f4a31af` |
<!-- AUTO-CASE-META:END -->

`huggingface/peft`（commit `ffbece50`）の OFT（`oft/layer.py:154`）と PSoft（`psoft/layer.py:150`）は、どちらも `for _ in range(3, num_neumann_terms - 1):` で反復を回すため、1項欠落する。

- `t=3` と `t=4` は同一の `I + 2Q + 2Q^2 + Q^3` を返す挙動が観察された。
- `t=5` は正しい5項積 `I + 2Q + 2Q^2 + 2Q^3 + 2Q^4 + Q^5` ではなく、`I + 2Q + 2Q^2 + 2Q^3 + Q^4`（4項積）を返す。

`repro.py`（`H=8`、FP64、seed 0 の歪対称 `Q`）では直交性誤差 `max |R^T R - I|` がコード **`2.123429e-01`** に対し正しい5項積 **`7.746618e-03`**（`27.41` 倍、逆行列による厳密 Cayley は `4.440892e-16`）。調査時点で該当 issue は未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py)（ロジック最小反例・`t=3 == t=4` 確認込み） · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/PEFTCayleyOffByOne.lean)（`t=5` で加算される項数が1つ不足することと、修正版の項数が一致することのみを証明。行列の恒等式と直交性誤差は `repro.py` による）

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** PEFT OFT/PSoft with use\_cayley\_neumann=True and num\_neumann\_terms=t computes the t-term product (I+Q) sum\_{k=0}^{t-1} Q^k.
- **修正・成立条件:** The loop must run range(3, t) so that t terms are summed; range(3, t - 1) drops one term for t &gt;= 4, so t=4 equals t=3 and t=5 yields the 4-term polynomial I+2Q+2Q^2+2Q^3+Q^4.
- **数値確認:** FP64, H=8, num\_neumann\_terms=5: |R^T R - I| = 2.123429e-1 for the loop as written vs 7.746618e-3 for the 5-term product (27.41x); t=3 and t=4 yield identical matrices.
- **対照条件:** The true 5-term product (I+Q)(I+Q+Q^2+Q^3+Q^4) has the smaller truncation error; the exact Cayley inverse gives 4.44e-16.
- **データ整合性:** Mirrors oft/layer.py:145-158 and psoft/layer.py:137-155.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/PEFTCayleyOffByOne.lean)
- **固定参照:** `peft@ffbece50fa9bb146853a28e92e5cc4cb9f4a31af`（[出典](https://github.com/huggingface/peft/blob/ffbece50fa9bb146853a28e92e5cc4cb9f4a31af/src/peft/tuners/oft/layer.py#L145-L158)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
