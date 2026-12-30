# Megatron-LM: Training Multi-Billion Parameter Language Models Using Model Parallelism

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table 5のALBERT ensemble RACE合計88.9は加重平均として不可能で、正しくは約89.4の可能性がある。**

[原論文](https://arxiv.org/abs/1909.08053) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:1909.08053v4` |
<!-- AUTO-CASE-META:END -->

Shoeybi et al. (`arXiv:1909.08053v4`) Table 5 はALBERT ensembleのRACEを合計88.9（middle 91.2 / high 88.6）としている。加重平均として含意するmiddleの重みは `(88.9-88.6)/(91.2-88.6)=0.115` で、他行が含意する0.28–0.30（RACEのmiddle比率）と大きくずれる。

1. **数値反例:** 重み0.29では合計は約89.4となり、abstract・ALBERT原論文・NVIDIAブログの値と一致する。
2. **対照条件:** Megatron-3.9B ensemble 90.9（93.1/90.0）は重み0.290を含意し、分割比率と一致する。

## 範囲と限界

表の1セルのタイポであり、手法の主張への影響は主張しない。既報errataは見つからなかった。

![Verification plot](verification.svg)

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Table 5 of arXiv:1909.08053v4: ALBERT ensemble RACE total 88.9 (middle 91.2, high 88.6).
- **修正・成立条件:** The total consistent with the split weights is about 89.4. Formalization is out of scope because this is weighted-mean arithmetic.
- **数値確認:** Table 5 ALBERT ensemble RACE: total 88.9 with middle 91.2 / high 88.6 implies middle weight (88.9-88.6)/(91.2-88.6)=0.115, while every other row implies 0.28-0.30 (RACE middle share). With weight 0.29 the total is about 89.4, matching the abstract, ALBERT paper, and NVIDIA blog.
- **対照条件:** Megatron-3.9B ensemble 90.9 (93.1/90.0) implies weight 0.290, consistent with the dataset split.
- **データ整合性:** Weighted-mean inversion on printed Table 5 rows; implied weights compared across rows.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:1909.08053v4`（[出典](https://arxiv.org/abs/1909.08053)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
