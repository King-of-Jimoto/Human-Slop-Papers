# A Simple Framework for Contrastive Learning of Visual Representations

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Appendix B.8.2 の「10 of 12」は Table B.5 の数え直し（9/12）と一致せず、同段落の「6.8%」も 76.3 − 69.3 = 7.0 とずれる可能性がある。**

[原論文](https://arxiv.org/abs/2002.05709) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:2002.05709v3` |
<!-- AUTO-CASE-META:END -->

Chen et al. (`arXiv:2002.05709v3`) Appendix B.8.2 は、標準 ResNet-50 について supervised model が fine-tuning で「10 of 12」データセットで上回ると述べる。

1. **数え直し:** 直後の Table B.5（Fine-tuned 行）では supervised が高いのは **9件**、SimCLR が高いのは **3件**（CIFAR10 97.7 vs 97.5、Birdsnap 75.9 vs 75.8、Aircraft 88.1 vs 86.0）。小数1桁への丸めを考慮しても、この3件で supervised 優位にはならない。
2. **同じ段落の差:** 自己教師あり ResNet-50 69.3% が supervised より「6.8% worse」とあるが、Appendix B.8.1 の supervised 76.3% からは `76.3 - 69.3 = 7.0`。丸め範囲でも差は 6.90–7.10 で 6.8 には届かない。76.3 / 69.3 / 6.8 のどれが誤りかは論文内だけでは決められない。
3. **対照条件:** 同じ文の ResNet-50 (4x) は `78.3 - 76.5 = 1.8` で本文の「1.8% worse」と一致。linear evaluation 側の「all datasets」も Table B.5 と一致する（12/12）。

![Verification plot](verification.svg)

## 範囲と限界

Appendix の転移学習の記述であり、headline 結果（76.5%、85.8%）への影響は主張しない。「10 of 12」の食い違いは二次解説（Computer Vision Online の SimCLR 解説）で既に指摘されている。公式 errata は検索で見つからなかった。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** In arXiv:2002.05709v3 Appendix B.8.2, the supervised ResNet-50 outperforms SimCLR on 10 of 12 datasets with fine-tuning, and SimCLR ResNet-50 at 69.3% is 6.8% worse than the supervised model in absolute terms.
- **修正・成立条件:** Table B.5 gives 9 of 12 for fine-tuning (SimCLR higher on CIFAR10, Birdsnap, Aircraft), and 76.3 - 69.3 = 7.0 percentage points. Formalization is out of scope: this is a recount and subtraction on printed values.
- **数値確認:** Appendix B.8.2 states the supervised ResNet-50 beats SimCLR on '10 of 12' datasets with fine-tuning, but Table B.5 (fine-tuned rows) gives supervised higher on 9 and SimCLR higher on 3 (CIFAR10 97.7 vs 97.5, Birdsnap 75.9 vs 75.8, Aircraft 88.1 vs 86.0); rounding to 1dp cannot make supervised higher on those three. The same paragraph's '6.8% worse' also disagrees with 76.3 - 69.3 = 7.0 (rounding range 6.90-7.10).
- **対照条件:** The ResNet-50 (4x) figure in the same sentence matches: 78.3 - 76.5 = 1.8, as stated. The linear-evaluation 'all datasets' claim in B.8.2 also matches Table B.5 (12/12 supervised higher).
- **データ整合性:** Exact Decimal recount of the 12 printed Table B.5 fine-tuned pairs; no external data. Which of 76.3/69.3/6.8 is the typo cannot be decided from the paper alone.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:2002.05709v3`（[出典](https://arxiv.org/abs/2002.05709)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
