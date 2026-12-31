# BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Appendix A.2 の「約40 epoch」は全step系列長512前提で、同段落の90%は系列長128という記述とは両立しない可能性がある。**

[原論文](https://arxiv.org/abs/1810.04805) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:1810.04805v2` |
<!-- AUTO-CASE-META:END -->

Devlin et al. (`arXiv:1810.04805v2`) Appendix A.2 は batch 256系列 × 512トークンで100万step学習し、3.3B語コーパスの約40 epochに相当すると述べる。一方で同段落は、90%のstepは系列長128、残り10%だけ512とも述べる。

1. **数値反例:** 全stepが512なら `256*512*10^6 = 131.072B` トークンで `131.072/3.3 = 39.7` epochと一致する。しかし90/10スケジュールでbatch系列数が同じなら `(0.9*256*128 + 0.1*256*512)*10^6 = 42.598B` トークン、約12.9 epochにしかならない。
2. **対照条件:** 全512の計算は「約40 epoch」を再現する。矛盾は系列長128フェーズでbatch系列数を増やしていない限り解消しないが、その変更は書かれていない。
3. **修正:** 90/10スケジュール下では約13 epoch、または128フェーズのbatch系列数の明記が必要。既報: 第三者レビューで同じ矛盾が指摘済み。新規発見としては主張しない。

![Verification plot](verification.svg)

## 範囲と限界

印刷された数値・式の内部不整合として記録し、実装や実験結果への影響は主張しない。不正の主張もしない。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Appendix A.2 of arXiv:1810.04805v2 states about 40 epochs from 256 sequences x 512 tokens x 1M steps while also stating 90% of steps used sequence length 128.
- **修正・成立条件:** Under the 90/10 schedule at fixed batch size the total is about 12.9 epochs; reconciling about 40 requires an unstated batch-size increase for the length-128 phase. Already noted in a third-party review; no novelty claimed. Formalization is out of scope because this is closed-form arithmetic on printed numbers.
- **数値確認:** Appendix A.2: 256x512x1e6=131.072B tokens is 39.7 epochs of the 3.3B-word corpus, but the stated 90% length-128 / 10% length-512 schedule at the same batch size gives (0.9\*256\*128+0.1\*256\*512)\*1e6=42.598B tokens, about 12.9 epochs, not about 40.
- **対照条件:** The all-512 computation reproduces the stated about-40-epochs figure; only the 90/10 sequence-length schedule breaks it, unless the batch size in sequences was raised for the length-128 phase, which is not stated.
- **データ整合性:** Exact integer token counts for both schedules; epoch ratios computed from the printed 3.3B corpus size.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:1810.04805v2`（[出典](https://arxiv.org/abs/1810.04805)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
