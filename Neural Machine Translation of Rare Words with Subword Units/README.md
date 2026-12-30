# Neural Machine Translation of Rare Words with Subword Units

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**「rare と unseen でテスト集合の 9-11%」は OOV の二重計上で、正しくは 6.6-9.8% の可能性がある。**

[原論文](https://arxiv.org/abs/1508.07909) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:1508.07909v5` |
<!-- AUTO-CASE-META:END -->

Sennrich et al. (`arXiv:1508.07909v5`) は本文で、rare words と unseen words はテスト集合の「9-11%」しか占めないと書いている。しかし定義上、rare（学習データ上位50,000語に入らない）は OOV（学習データに無い）を包含する。

Table 2 / 3 の数値では EN→DE は n=44085 中 rare=2900（6.6%）、OOV=1168。EN→RU は n=55654 中 rare=5442（9.8%）、OOV=851。

rare+OOV を足すと 9.2% / 11.3% となり、本文の 9-11% と一致する。つまり OOV を二重に数えている。

1. **数値反例:** 正しい割合は rare のみで 6.6% / 9.8%。
2. **対照条件:** 表のカウント自体は整合しており、誤りは本文の範囲の出し方に限られる。
3. **修正:** 「6.6-9.8%」が正しい範囲。

![Verification plot](verification.svg)

## 範囲と限界

本文の割合の誤りの記録であり、BPE の有効性や BLEU 結果への影響は主張しない。著者 errata は見つからなかった。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** arXiv:1508.07909v5 states that rare and unseen words constitute 9-11% of the test sets.
- **修正・成立条件:** Rare words (which include all OOVs) are 6.6% of EN-&gt;DE and 9.8% of EN-&gt;RU test words, a 6.6-9.8% range; 9-11% results from adding the OOV subset a second time. Formalization is out of scope because this is table arithmetic.
- **数値確認:** Text says rare and unseen words 'only constitute 9-11% of the test sets'. Tables 2/3: EN-&gt;DE n=44085, rare=2900 (6.6%), OOV=1168; EN-&gt;RU n=55654, rare=5442 (9.8%), OOV=851. Rare means outside the top 50,000 training types and OOV means absent from training, so OOV is a subset of rare; adding them (9.2% / 11.3%) double-counts and reproduces the printed 9-11% range.
- **対照条件:** The correct shares are the rare shares alone: 6.6% (EN-&gt;DE) and 9.8% (EN-&gt;RU), i.e. a 6.6-9.8% range. The table counts themselves are internally consistent; only the prose range adds the subset twice.
- **データ整合性:** Exact arithmetic on the printed Table 2/3 counts; subset relation follows from the printed definitions.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:1508.07909v5`（[出典](https://arxiv.org/abs/1508.07909)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
