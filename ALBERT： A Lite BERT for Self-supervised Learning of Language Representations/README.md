# ALBERT: A Lite BERT for Self-supervised Learning of Language Representations

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**ALBERT-xxlarge（H=4096）のパラメータ数が Table 1・2 で235M、§3.2 本文で233M、同じ構成の Appendix Table 12 で225M と3通り書かれており、再計算では225Mが正しい可能性がある。**

[原論文](https://arxiv.org/abs/1909.11942) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Medium` | 既報・関連Issueあり | `stdlib` | スクリプト中心 | `arXiv:1909.11942v6` |

> [!NOTE]
> **既報・関連 Issue あり:** このケースは既報または関連議論がある項目として分類されています。
<!-- AUTO-CASE-META:END -->

Lan et al. (`arXiv:1909.11942v6`) の ALBERT-xxlarge は H=4096、E=128、パラメータ共有ありと定義される。共有モデルでは層数でパラメータ数は変わらない（Appendix Table 11 でも1〜48層すべて18M）。

1. **数値反例:** Table 1・2 は235M、§3.2 本文は「233M parameters, i.e., around 70% of BERT-large's parameters」、Appendix Table 12（3層・H=4096・共有あり）は225M。同じ構成が3通りの値にはなり得ず、差8〜10Mは丸めで説明できない。
2. **再計算:** `V*E + E*H + 512*H + (12H^2+13H) + (H^2+H)`（V=30000, E=128）で H=4096 は224.6M → 225M。位置埋め込みを512*Eで数えても222.6Mで、233/235Mには届かない。修正文は「225M parameters, i.e., around 67% of BERT-large's parameters」（225/334=67.4%）。
3. **対照条件:** 同じ数え方は他の全エントリを再現する（H=768→12.0M、1024→18.1M、2048→59.7M、Table 12 の H=6144→498.6M≈499M）。
4. **副次的指摘:** Table 2 の xxlarge 行（12層と定義）は Appendix Table 13 の24層行と7数値すべて一致し、12層行とは一致しない。行ラベルの入れ替わり候補である。

![Verification plot](verification.svg)

## 範囲と限界

パラメータ数の表記不整合の指摘であり、スコアや結論への影響は主張しない。先行指摘あり（chriswirz.com のレビューが233/235/225Mと層数の件を既に指摘）。著者 errata は見つからなかった。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** In arXiv:1909.11942v6, ALBERT-xxlarge (H=4096) has 235M (Tables 1-2) / 233M (Section 3.2) parameters, around 70 percent of BERT-large.
- **修正・成立条件:** ALBERT-xxlarge has about 225M parameters, around 67 percent of BERT-large, as in Appendix Table 12. Formalization is out of scope: this is parameter counting arithmetic.
- **数値確認:** ALBERT-xxlarge (H=4096, E=128, shared) is printed as 235M in Tables 1-2, 233M in Section 3.2 text, and 225M for the same shared configuration in Appendix Table 12. Recomputation V\*E + E\*H + 512\*H + (12H^2+13H) + (H^2+H) gives 224.6M, matching 225M; 225/334 = 67.4 percent of BERT-large, not around 70 percent.
- **対照条件:** The same counting reproduces every other entry: H=768 gives 12.0M, H=1024 gives 18.1M, H=2048 gives 59.7M, and Table 12 H=6144 gives 498.6M (printed 499M).
- **データ整合性:** Stdlib recomputation from the printed architecture (V=30000, E=128); counting position embeddings as 512\*E instead gives 222.6M, still far from 233/235M. Prior secondary commentary (chriswirz.com) already noted these values; no author errata found.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:1909.11942v6`（[出典](https://arxiv.org/abs/1909.11942)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
