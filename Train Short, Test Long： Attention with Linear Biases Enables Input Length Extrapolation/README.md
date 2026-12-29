# Train Short, Test Long: Attention with Linear Biases Enables Input Length Extrapolation

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**§2.2 の速度 28.5k WPS は L=512 の値で、Fig. 2 caption の速度差 1%/3% も自表が超過している可能性がある。**

[原論文](https://arxiv.org/abs/2108.12409) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:2108.12409v2` |
<!-- AUTO-CASE-META:END -->

Press et al. (`arXiv:2108.12409v2`) §2.2 は「L=1024 sinusoidal model runs at 28.5k words per second」と書くが、Appendix Table 1 では sinusoidal の train 速度は L=512 で 28.5k、L=1024 で 26.0k である。また Fig. 2 caption は ALiBi と sinusoidal の速度差を「within 1% during training and 3% for inference」とするが、Table 1 から train L=3072 で +1.3%（15.5k vs 15.3k）、eval L=512 で +4.5%（85.8k vs 82.1k）となり、どちらも上限を超える。

1. **数値確認:** 上記の通り、本文の 28.5k は L=512 の行の値であり、caption の 1%/3% は Table 1 の2セルで超過する。
2. **対照条件:** train L=512（-0.7%）・L=1024（-0.8%）、eval L=1024（-1.8%）・L=3072（-0.5%）は caption の範囲内であり、不一致は特定セルに限られる。
3. **修正:** §2.2 は 26.0k WPS、caption は train 1.3% 以内・inference 4.5% 以内（Table 1 の丸め値基準）。

![Verification plot](verification.svg)

## 範囲と限界

速度の絶対値や ALiBi の外挿性能そのものは疑わず、本文・caption と Appendix Table 1 の不一致として記録する。著者 errata は見つからなかった。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Section 2.2 / Figure 2 caption of arXiv:2108.12409v2: L=1024 sinusoidal runs at 28.5k WPS; ALiBi-vs-sinusoidal speed differences are within 1% training / 3% inference.
- **修正・成立条件:** Per Appendix Table 1, L=1024 sinusoidal train speed is 26.0k WPS (28.5k is the L=512 value), and the speed differences reach +1.3% in training (L=3072) and +4.5% in evaluation (L=512). Formalization is out of scope because this is table arithmetic.
- **数値確認:** Section 2.2 of arXiv:2108.12409v2 says the L=1024 sinusoidal model runs at 28.5k WPS, but Appendix Table 1 lists 28.5k at L=512 and 26.0k at L=1024. Figure 2 caption claims speed differences within 1% (training) / 3% (inference), yet Table 1 gives train L=3072: 15.5k vs 15.3k (+1.3%) and eval L=512: 85.8k vs 82.1k (+4.5%).
- **対照条件:** Train L=512 (-0.7%) and L=1024 (-0.8%), eval L=1024 (-1.8%) and L=3072 (-0.5%) are within the caption bounds, isolating the mismatch to two cells plus the transposed 28.5k.
- **データ整合性:** Percentages recomputed exactly from the rounded Table 1 values printed in the paper.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:2108.12409v2`（[出典](https://arxiv.org/abs/2108.12409)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
