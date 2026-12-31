# U-Net: Convolutional Networks for Biomedical Image Segmentation

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Eq. (1) のエネルギー関数にはマイナス符号がなく、印刷式のままでは正解確率が高いほど損失が大きくなる可能性がある。**

[原論文](https://arxiv.org/abs/1505.04597) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:1505.04597v1` |
<!-- AUTO-CASE-META:END -->

Ronneberger et al. (`arXiv:1505.04597v1`) §3 の Eq. (1) は `E = sum_x w(x) log p_l(x)` と印刷され、本文は cross-entropy が正解確率の 1 からの逸脱を罰すると説明する。

1. **数値反例:** 重み `w=1` の単一ピクセルでは、正解確率 0.9 で `E = log 0.9 = -0.105`、0.1 で `E = log 0.1 = -2.303`。E を最小化すると悪い予測（0.1）の方が選ばれる。損失としてはマイナス符号が必要で、その場合は 0.105 対 2.303 と正しい順序になる。
2. **対照条件:** §2 の 23 畳み込み層、Fig. 1 の 572→388 の縮小、§3 の `N = 9*64 = 576` はいずれも整合する。
3. **修正:** `E = -sum_x w(x) log p_l(x)`。既報: 二次要約で符号欠落が指摘済み。新規発見としては主張しない。

![Verification plot](verification.svg)

## 範囲と限界

定義式の表記の誤りとして記録し、実装や実験結果への影響は主張しない。不正の主張もしない。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Eq. (1) of arXiv:1505.04597v1 defines the energy as E = sum\_x w(x) log p\_l(x) without a minus sign.
- **修正・成立条件:** The cross-entropy energy is E = -sum\_x w(x) log p\_l(x). The missing sign was already noted in secondary summaries; no novelty claimed. Formalization is out of scope because this is closed-form arithmetic on the printed equation.
- **数値確認:** Eq. (1) as printed, E=sum w(x) log p\_l(x): single pixel w=1 gives E=log(0.9)=-0.105 for a good prediction and E=log(0.1)=-2.303 for a bad one, so minimizing E prefers the worse prediction.
- **対照条件:** Section 2's 23 convolutional layers, Figure 1's 572-&gt;388 shrinkage, and Section 3's N=9\*64=576 all check out.
- **データ整合性:** Closed-form logarithm evaluation at two probabilities; ordering checked exactly.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:1505.04597v1`（[出典](https://arxiv.org/abs/1505.04597)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
