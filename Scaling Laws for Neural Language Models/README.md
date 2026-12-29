# Scaling Laws for Neural Language Models

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Eq. (6.7) の係数 `4x10^10`・指数 `0.26` は論文自身の fit から導くと `2.2x10^10`・`0.27` になり、約1.8倍ずれる可能性がある。**

[原論文](https://arxiv.org/abs/2001.08361) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:2001.08361v1` |
<!-- AUTO-CASE-META:END -->

Kaplan et al. (`arXiv:2001.08361v1`) §6.3 の Eq. (6.7) は `D(Cmin) = 2 Cmin/(6 N(Cmin)) approx 4x10^10 tokens * (Cmin/PF-day)^0.26` と述べている。

1. **論文内部の定数で再計算:** Eq. (6.1)/Fig. 14 の fit `N = 1.3x10^9 * Cmin^0.73` と §1.3 の単位 `1 PF-day = 8.64x10^19 FLOPs` を代入すると `D = 2.22x10^10 * Cmin^0.27`。Eq. (6.7) は `C=1` で約1.8倍（`4.00x10^10` vs `2.22x10^10`）、`C=10^4` で約1.65倍大きく、指数も `1-0.73=0.27` ではなく `0.26`。
2. **対照条件1:** Appendix Table 6 は `Dopt: pD=0.27, De=2x10^10 tokens` で、修正値と一致し Eq. (6.7) とは一致しない。
3. **対照条件2:** Eq. (6.8) の交点でも、修正した `D` では `L(D)=1.66` と `L(C)=1.68`（`C=10^4`）が近く、Eq. (6.7) の `D` では `L(D)=1.58` とずれる。

![Verification plot](verification.svg)

## 範囲と限界

著者自身が不確実性が高いと注記する外挿式の算術のずれであり、定性的な議論への影響は主張しない。Chinchilla との方法論の違いとは別件。この係数誤りへの先行指摘は見つからなかった。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Eq. (6.7) of arXiv:2001.08361v1: D(Cmin) approx 4x10^10 tokens \* (Cmin/PF-day)^0.26.
- **修正・成立条件:** From the paper's own N(Cmin)=1.3e9\*Cmin^0.73 fit and 1 PF-day=8.64e19 FLOPs, D(Cmin)=2\*Cmin/(6\*N) approx 2.2x10^10 tokens \* (Cmin/PF-day)^0.27, consistent with Appendix Table 6. Formalization is out of scope because this is closed-form arithmetic on printed constants.
- **数値確認:** Eq. (6.7) states D(Cmin) approx 4e10 tokens \* (Cmin/PF-day)^0.26. Inserting the paper's own fit N=1.3e9\*Cmin^0.73 (Eq. 6.1/Fig. 14) and unit 1 PF-day=8.64e19 FLOPs into D=2\*Cmin/(6\*N) gives 2.22e10 \* Cmin^0.27. Eq. (6.7) is about 1.8x too large at C=1 PF-day (4.00e10 vs 2.22e10) and 1.65x at C=1e4 (4.39e11 vs 2.66e11), with exponent 0.26 instead of 1-0.73=0.27.
- **対照条件:** Appendix Table 6 gives Dopt pD=0.27 and De=2e10 tokens, matching the corrected derivation, not Eq. (6.7); Eq. (6.8) intersection losses also agree with the corrected D (L(D)=1.66 vs L(C)=1.68 at C=1e4) but not with Eq. (6.7) D (L(D)=1.58).
- **データ整合性:** Closed-form arithmetic from constants printed in the paper itself; two independent in-paper controls (Table 6, Eq. 6.8) agree with the corrected value.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:2001.08361v1`（[出典](https://arxiv.org/abs/2001.08361)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
