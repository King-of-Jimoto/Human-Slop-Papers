# Attention Is All You Need

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**§3.5 が述べる正弦波位置エンコーディングの波長範囲 `2π`〜`10000 · 2π` は、有限の `d_model` では上限に厳密到達しない可能性がある。**

[原論文](https://arxiv.org/abs/1706.03762) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `Low` | 数理的性質 | `stdlib` | [Lean 4](../formal/lean/AttentionPEWavelength.lean) | `arXiv:1706.03762v7` |
<!-- AUTO-CASE-META:END -->

Vaswani et al. (`arXiv:1706.03762v7`) §3.5 は位置エンコーディングを

`PE_{(pos, 2i)} = sin(pos / 10000^{2i / d_model})`, `PE_{(pos, 2i+1)} = cos(pos / 10000^{2i / d_model})`

と定義した直後に、「波長は `2π` から `10000 · 2π` までの等比数列をなす（The wavelengths form a geometric progression from 2π to 10000 · 2π）」と述べている。

1. **最大インデックスの制約による未達:**
   偶数次元 `d_model ≥ 2` に対し `(sin, cos)` ペアのインデックスは `i ∈ {0, 1, ..., d_model/2 - 1}` に限られるため、最大の波長は `i = d_model/2 - 1`、すなわち指数 `(d_model - 2)/d_model < 1` の位置で生じる。上端 `10000 · 2π` に達するには次元外となる `i = d_model/2` が必要であり、あらゆる有限の `d_model` で `λ_max = 2π · 10000^{(d_model-2)/d_model} < 10000 · 2π` となる。
2. **論文ベースモデル `d_model = 512` での乖離:**
   Table 3 のベースモデル `d_model = 512`（`i_max = 255`）では実際の最大波長は `2π · 10000^{510/512} = 60611.477166 = 9646.6162 · 2π` に留まり、主張値 `62831.853072` より **3.534%**（`2220.38`）短い（オクターブ幅も `13.2877` ではなく `13.2358`）。`d_model = 4` では `100 · 2π`（99.0% 未達）となる。
3. **対照条件（同段落内の相対位置線形変換性）:**
   同じ段落で主張されているもう一つの性質「任意の固定オフセット `k` に対し `PE_{pos+k}` は `PE_{pos}` の線形変換 `M_k PE_{pos}` で表せる」は、`d_model=8, pos=37, k=5` で最大誤差 `1.110e-16` で厳密に成立する。

![verification](verification.svg)

<details>
<summary>判定の要約（Verdict・日本語）</summary>

- **判定:** `counterexample-proven`（`formal_status: lean4-verified`）
- **誤りの命題:** 正弦波位置エンコーディング `PE_{(pos,2i)} = sin(pos / 10000^{2i/d_model})` の波長は `2π` から `10000 · 2π` までの等比数列をなす。
- **修正版の正の命題:** 有限な偶数 `d_model ≥ 2` では `i ∈ {0, ..., d_model/2 - 1}` であるため、波長は `2π` から `2π · 10000^{(d_model-2)/d_model}`（`d_model=512` で `9646.62 · 2π`）までとなり、すべての有限 `d_model` で `10000 · 2π` より厳密に小さい。

</details>

## 再現と検証資料

- 再現スクリプト: [repro.py](repro.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [output.txt](output.txt)（`d_model=512` で `9646.6162 * 2*pi`、`M_k` 対照誤差 `1.110e-16`）
- **形式検証（Lean 4）:** [AttentionPEWavelength.lean](../formal/lean/AttentionPEWavelength.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** For sinusoidal positional encoding PE\_(pos,2i)=sin(pos/10000^(2i/d\_model)), the wavelengths form a geometric progression from 2\*pi to 10000 \* 2\*pi.
- **修正・成立条件:** Because i is restricted to {0, ..., d\_model/2 - 1} for finite even d\_model &gt;= 2, the geometric progression runs from 2\*pi to 2\*pi \* 10000^((d\_model-2)/d\_model), which is strictly below 10000 \* 2\*pi for every finite d\_model (reaching 9646.62\*2\*pi at d\_model=512).
- **数値確認:** For PE\_(pos,2i)=sin(pos/10000^(2i/d\_model)) with i in 0..d\_model/2-1, the maximum wavelength is 2\*pi\*10000^((d\_model-2)/d\_model) &lt; 10000\*2\*pi for every finite d\_model. At the paper's base d\_model=512 (i=255), lam\_max = 60611.477166 = 9646.6162\*2\*pi vs claimed 62831.853072 (3.534% shortfall); at d\_model=4 (i=1), lam\_max = 100\*2\*pi (99.000% shortfall).
- **対照条件:** The companion claim in the same paragraph—that PE\_{pos+k} is a linear function M\_k PE\_{pos} for any fixed offset k—holds to machine precision (max error 1.110e-16 at d\_model=8, pos=37, k=5).
- **データ整合性:** Adjacent wavelength ratio across all 256 pairs at d\_model=512 matches 10000^(2/512) to max relative residual 2.14e-16, and d\_model=4 gives exact rational ratio 100.0.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/AttentionPEWavelength.lean)
- **固定参照:** `arXiv:1706.03762v7`（[出典](https://arxiv.org/abs/1706.03762)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
