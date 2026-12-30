# ZeRO: Memory Optimizations Toward Training Trillion Parameter Models

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table 4 の 40B / 60B 行の hidden size 4096 は誤りで、正しくは 6144 の可能性がある（SC20 版では修正済み）。**

[原論文](https://arxiv.org/abs/1910.02054) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 後版で修正済 | `stdlib` | スクリプト中心 | `arXiv:1910.02054v3` |

> [!NOTE]
> **後版で修正済:** このケースは後続バージョンで修正または条件が補完されています（記録は対象版時点の検証です）。
<!-- AUTO-CASE-META:END -->

Rajbhandari et al. (`arXiv:1910.02054v3`) Table 4 は 40B（L=88）と 60B（L=132）の行に hidden size 4096 と記載している。Transformer のパラメータ数はおよそ `12*L*H^2` なので、H=4096 では 17.7B / 26.6B にしかならず、行ラベルの 40B / 60B と合わない。H=6144 なら 39.9B / 59.8B で一致する。

1. **数値反例:** 印刷値のままでは 60B 行ですら 30B 未満になる。
2. **対照条件:** 小さい行は同じ見積もりで印刷値と整合し、SC20 版（同表は Table 5）では 6144 に修正されている。
3. **修正:** 40B / 60B 行の hidden size は 6144。

![Verification plot](verification.svg)

## 範囲と限界

表の誤植の記録であり、ZeRO の手法や実験結果への影響は主張しない。後版（SC20）で修正済みの既知の誤りとして記録する。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Table 4 of arXiv:1910.02054v3 lists hidden size 4096 for the 40B and 60B model rows.
- **修正・成立条件:** The hidden size for the 40B/60B rows is 6144 (12\*L\*H^2 = 39.9B/59.8B), as printed in the SC20 version. Formalization is out of scope because this is table arithmetic.
- **数値確認:** Table 4 lists hidden size 4096 for the 40B (L=88) and 60B (L=132) rows. With \~12\*L\*H^2 parameters that gives 17.7B and 26.6B, not 40B/60B. H=6144 gives 39.9B and 59.8B, matching the row labels.
- **対照条件:** The smaller Table 4 rows are consistent with their printed hidden sizes under the same 12\*L\*H^2 estimate, and the SC20 version (Table 5 there) prints 6144 for these rows, isolating the error to the two printed 4096 values.
- **データ整合性:** Exact integer arithmetic on the printed L/H values; no external data.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:1910.02054v3`（[出典](https://arxiv.org/abs/1910.02054)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
