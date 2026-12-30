# PaLM: Scaling Language Modeling with Pathways

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**§6.4の「50 times less Python code」はTable 11の量では37倍で、§8の正負同数もTable 18と合わない可能性がある。**

[原論文](https://arxiv.org/abs/2204.02311) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:2204.02311v5` |
<!-- AUTO-CASE-META:END -->

Chowdhery et al. (`arXiv:2204.02311v5`) §6.4 はPaLM-CoderがCodexより「50 times less Python code」で学習したと書いている。Table 11 の量はCodex 100B、PaLM 2.7Bトークンで、比は `100/2.7=37.0` 倍である。

1. **数値反例:** 50倍にはPaLM側が2.0Bでなければならない。§8/Table 18 の「正負同数」も、8Bは正4負6、540Bは正4負5ゼロ1で成り立たない。
2. **対照条件:** `39B×7%=2.73B` は2.7Bと一致し、PaLM-Coder総量46.8Bも整合する。誤りは見出しの50倍（と正負の文）に限られる。

## 範囲と限界

見出し数値の算術であり、モデルの性能主張への影響は主張しない。第三者レビューで既に指摘されており、公式errataは見つからなかった。

![Verification plot](verification.svg)

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Section 6.4 of arXiv:2204.02311v5: PaLM-Coder used 50 times less Python code than Codex; Section 8: equal numbers of positive and negative differences in Table 18.
- **修正・成立条件:** 100B/2.7B = 37 times less Python code. Table 18 signs are 8B: 4+/6-, 540B: 4+/5-/1 zero, not equal. Formalization is out of scope because this is table arithmetic.
- **数値確認:** Section 6.4: PaLM-Coder used 50 times less Python code than Codex. Table 11 amounts are Codex 100B vs PaLM 2.7B Python tokens, ratio 37.0, not 50. Section 8/Table 18 equal positive/negative counts also fail: 8B has 4 positive 6 negative, 540B has 4 positive 5 negative 1 zero.
- **対照条件:** 39B x 7% = 2.73B matches the 2.7B Python amount, and PaLM-Coder total 46.8B is consistent, isolating the error to the 50x headline (and the sign-count sentence).
- **データ整合性:** Arithmetic on amounts printed in Table 11 and sign counts in Table 18.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:2204.02311v5`（[出典](https://arxiv.org/abs/2204.02311)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
