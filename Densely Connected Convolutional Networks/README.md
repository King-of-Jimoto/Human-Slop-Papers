# Densely Connected Convolutional Networks

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table 1 の「DenseNet-264」は層数カウントでは 265 で、偶数はこの規約では不可能な可能性がある。**

[原論文](https://arxiv.org/abs/1608.06993) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `Low` | 後版で修正済 | `stdlib` | スクリプト中心 | `arXiv:1608.06993v5` |

> [!NOTE]
> **後版で修正済:** このケースは後続バージョンで修正または条件が補完されています（記録は対象版時点の検証です）。
<!-- AUTO-CASE-META:END -->

Huang et al. (`arXiv:1608.06993v5`) Table 1 は列名を DenseNet-121 / -169 / -201 / -264 とし、dense block の繰り返し回数（各回 = 1x1 conv + 3x3 conv）をそれぞれ (6,12,24,16), (6,12,32,32), (6,12,48,32), (6,12,64,48) とする。共通部分は初期 7x7 conv 1層、transition 1x1 conv 3層、fully-connected 1層である。

1. **数値反例:** 総層数は `1 + 2*sum(repeats) + 3 + 1`。121/169/201 はこの式で再現するが、最後の列は `1+2*130+3+1 = 265` で、印刷値 264 と合わない。この規約では総層数は常に奇数なので、264 という偶数は到達不能である。
2. **対照条件:** 他の3列（121, 169, 201）は同じ式で正確に再現する。
3. **修正:** 列名は DenseNet-265。ジャーナル版（arXiv:2001.02394）では Table 1 と本文が 265 に修正済みだが、Table 3 には 264 が残る（部分修正）。既報: 再実装リポジトリ等で指摘あり。新規発見としては主張しない。

![Verification plot](verification.svg)

## 範囲と限界

モデル名の誤記であり、実験結果への影響は主張しない。不正の主張もしない。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Table 1 of arXiv:1608.06993v5 names the (6,12,64,48) model DenseNet-264.
- **修正・成立条件:** The model has 265 layers under the paper's counting convention. The journal version (arXiv:2001.02394) fixes Table 1 and the text to 265 but leaves 264 in its Table 3. Previously noted by third-party reimplementations; no novelty claimed. Formalization is out of scope because this is integer arithmetic on the printed table.
- **数値確認:** Table 1 repeats (6,12,64,48) give 1+2\*130+3+1=265 layers, not the printed DenseNet-264; under this counting convention the total is always odd, so 264 is unreachable.
- **対照条件:** The other three columns reproduce exactly: (6,12,24,16)-&gt;121, (6,12,32,32)-&gt;169, (6,12,48,32)-&gt;201.
- **データ整合性:** Integer arithmetic on the printed repeat counts; parity checked for all four models.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:1608.06993v5`（[出典](https://arxiv.org/abs/1608.06993)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
