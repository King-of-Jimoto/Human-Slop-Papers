# On Layer Normalization in the Transformer Architecture

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**§4.2 のBERT速度比較はPost-LN/Pre-LNが入れ替わっており、字面ではPre-LNが40%遅いことになる可能性がある。**

[原論文](https://arxiv.org/abs/2002.04745) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:2002.04745v2` |
<!-- AUTO-CASE-META:END -->

Xiong et al. (`arXiv:2002.04745v2`) §4.2 は「Post-LN model achieves 1.69 validation loss at 500k updates while the Pre-LN model achieves similar validation loss at 700k updates, which suggests there is a 40% speed-up rate」と書いている。

1. **字面の矛盾:** このままではPre-LNが同じ損失に `700/500=1.40` 倍の更新を要し、40%遅い。直前の「Pre-LN model can be trained faster」や Figure 5(a) とも矛盾する。モデル名（または更新数）が入れ替わっている。
2. **対照条件:** 入れ替えた読み（Pre-LN 500k、Post-LN 700k）では `700/500=1.40` は更新レート40%増、等価に更新数28.6%減。論文の40%はレートの読みでのみ、かつ入れ替え後にのみ正しい。

![Verification plot](verification.svg)

## 範囲と限界

実験の結論自体は変えず、引用される文と%の読みを正す指摘である。二次レビューで既に指摘されている。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Section 4.2 of arXiv:2002.04745v2: Post-LN at 500k updates and Pre-LN at 700k updates to the same loss suggests a 40% speed-up for Pre-LN.
- **修正・成立条件:** Pre-LN reaches the loss at 500k updates and Post-LN at 700k (names transposed as printed); that is a 40% higher update rate, or 28.6% fewer updates. Formalization is out of scope because this is arithmetic on printed counts.
- **数値確認:** Section 4.2: Post-LN reaches 1.69 validation loss at 500k updates, Pre-LN at 700k, 'which suggests there is a 40% speed-up rate'. As written Pre-LN needs 700/500=1.40x more updates, i.e. is slower, contradicting the preceding claim and Figure 5(a). The model names (or update counts) are transposed.
- **対照条件:** Swapped reading (Pre-LN 500k, Post-LN 700k): 700/500=1.40 is a 40% higher update rate, equivalently 28.6% fewer updates; the paper's 40% figure is correct only under the rate reading and only after swapping.
- **データ整合性:** Arithmetic on the two update counts printed in the sentence; both readings computed.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:2002.04745v2`（[出典](https://arxiv.org/abs/2002.04745)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
