# Constitutional AI: Harmlessness from AI Feedback

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**§2の「90%超」は引用先Figure 11（最大約0.85–0.87）では裏付けられず、Appendix Bの尺度「1–5」も本文の0–4と食い違う可能性がある。**

[原論文](https://arxiv.org/abs/2212.08073) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:2212.08073v1` |
<!-- AUTO-CASE-META:END -->

Bai et al. (`arXiv:2212.08073v1`) §2は221件のHHH比較で「well over 90% binary accuracy」と述べAppendix B Figure 11を引用するが、図の系列は最大でも約0.85–0.87で0.90を超える点がない。221件で90%超には199件以上の正解が必要である。

Appendix BはGanguli et al.のharmfulness尺度を「1-5 scale」と書くが、§4.5・Figure 10と原典は0–4である。

1. **数値反例:** 上記のとおり。図の読み取りは近似であり、未掲載条件の可能性は排除できない。
2. **対照条件:** 221+217=438件、42,496+140,335=182,831件は正確に一致する。

## 範囲と限界

90%超が虚偽とは断定せず、引用図で裏付けられていない点と条件明記を求める候補である。Figure 11の件はPithの機械レビューで既報。公式errataは見つからなかった。

![Verification plot](verification.svg)

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Section 2 of arXiv:2212.08073v1: well over 90% binary accuracy (citing Figure 11); Appendix B: harmfulness on a 1-5 scale.
- **修正・成立条件:** Figure 11 as plotted does not show any series above 0.90 (max about 0.85-0.87), so the claim needs its conditions stated or correction; the harm scale is 0-4. Formalization is out of scope: figure/text arithmetic.
- **数値確認:** Section 2 claims well over 90% binary accuracy on 221 HHH comparisons citing Appendix B Figure 11, whose plotted series top out around 0.85-0.87 (axis to 0.8+); over 90% of 221 needs at least 199 correct. Appendix B also calls the Ganguli et al. harm scale 1-5, while Section 4.5/Figure 10 and the source use 0-4.
- **対照条件:** Nearby counts check out: 221+217=438 HHH comparisons; 42496+140335=182831 red-team prompts.
- **データ整合性:** Figure reading is approximate, so the 90% point is stated as not supported by the cited figure (unshown conditions cannot be excluded); the 0-4 vs 1-5 scale endpoints are exact text.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:2212.08073v1`（[出典](https://arxiv.org/abs/2212.08073)）
- **上流・先行議論:** [pith.science (1)](https://pith.science/paper/2212.08073)

</details>
<!-- AUTO-CASE-DETAILS:END -->
