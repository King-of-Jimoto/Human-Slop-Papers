# DistilBERT, a distilled version of BERT: smaller, faster, cheaper and lighter

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**§4の「ELMoに常に同等以上・STS-Bで最大19点」はTable 1（SST-2で下回り、STS-B差16.5）と両立しない可能性がある。**

[原論文](https://arxiv.org/abs/1910.01108) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:1910.01108v4` |
<!-- AUTO-CASE-META:END -->

Sanh et al. (`arXiv:1910.01108v4`) §4 は "DistilBERT is always on par or improving over the ELMo baseline (up to 19 points of accuracy on STS-B)" と述べる。

1. **数値反例:** Table 1 では SST-2 が DistilBERT 91.3 < ELMo 91.5 で「常に同等以上」は不成立。STS-B の差も 86.9 − 70.4 = 16.5 点で19点ではない。さらに Table 1 の BERT-base 成分和は717.5、平均79.72で、印刷された macro-score 79.5 と一致しない（MNLI 86.7 が84.7なら79.5になる）。§4.1 の2段目蒸留の本文「79.8 F1 and 70.4 EM」も Table 2 の 79.1/86.9（EM/F1）と一致しない。
2. **対照条件:** DistilBERT の平均は 693.1/9 = 77.01 → 77.0、ELMo は 618.2/9 = 68.69 → 68.7 と印刷値に一致する。パラメータ 66/110 はちょうど40%減である。
3. **修正:** §4 は「SST-2を除きELMo以上、STS-Bで16.5点差」。既報: 公式 errata は見つからず、二次レビューで macro-score の再計算例があるため新規性は主張しない。

![Verification plot](verification.svg)

## 範囲と限界

印刷された数値・主張の内部不整合として記録し、実装や実験結果への影響は主張しない。不正の主張もしない。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Section 4 of arXiv:1910.01108v4: DistilBERT is always on par or improving over ELMo, up to 19 points on STS-B; Table 1 BERT-base macro-score 79.5 with MNLI 86.7; Section 4.1 prose 79.8 F1 / 70.4 EM for second distillation.
- **修正・成立条件:** SST-2 is 0.2 below ELMo and the STS-B gap is 16.5 points; Table 1 components give BERT-base mean 79.72 (79.5 requires MNLI 84.7); Table 2 lists the second-distillation result as 79.1 EM / 86.9 F1. A secondary review already recomputes the macro-scores, so no novelty is claimed. Formalization is out of scope because this is table arithmetic.
- **数値確認:** Section 4: 'always on par or improving over the ELMo baseline (up to 19 points of accuracy on STS-B)'. Table 1: SST-2 DistilBERT 91.3 &lt; ELMo 91.5, and STS-B gap is 86.9-70.4=16.5, not 19. Table 1 BERT-base macro-score: components sum to 717.5, mean 79.72, not printed 79.5 (MNLI 86.7 appears to be the BERT-large-scale value; 84.7 would give 79.5). Section 4.1 second-distillation prose '79.8 F1 and 70.4 EM' vs Table 2 DistilBERT (D) 79.1/86.9 EM/F1.
- **対照条件:** DistilBERT macro-score recomputes: 693.1/9=77.01, printed 77.0; ELMo 618.2/9=68.69, printed 68.7. 66/110 params is exactly 40% fewer.
- **データ整合性:** Differences and means recomputed from printed Table 1/2 values; all nine GLUE components summed.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:1910.01108v4`（[出典](https://arxiv.org/abs/1910.01108)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
