# LiveCodeBench

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`if i in g: pass` の部分文字列判定で正答が脱落し、分母縮小で pass@1 が水増しされる。**

[既報 #158](https://github.com/LiveCodeBench/LiveCodeBench/issues/158) · [既報 #187](https://github.com/LiveCodeBench/LiveCodeBench/issues/187) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `High` | 既報・関連Issueあり | `external-data` | スクリプト中心 | `LiveCodeBench@28fef95ea8c9f7a547c8329f2cd3d32b92c1fa24` |

> [!NOTE]
> **既報・関連 Issue あり:** このケースは上流リポジトリや先行議論で関連報告が確認されている既知の項目です。 関連リンク: [LiveCodeBench Issue #158](https://github.com/LiveCodeBench/LiveCodeBench/issues/158) · [LiveCodeBench Issue #187](https://github.com/LiveCodeBench/LiveCodeBench/issues/187)
<!-- AUTO-CASE-META:END -->

`LiveCodeBench/LiveCodeBench`（commit `28fef95e`）の2件を確認。

1. **入力エコー除外（#158 open）**: `compute_code_execution_metrics.py:12` は標準入力 `i` が予測出力 `g` の部分文字列であるとき（例: `"5" in "25"`）に予測を採点せずスキップし、残件数 `n` を分母にする。単独正答 `["25"]` が `0.000` になり、2件中1件正答 `["30", "25"]` が `0.500` ではなく **`1.000`** になる。
2. **pass@k 未ガード（#187 open）**: `k > n` でも `estimator` が `1.0` を返すため、`n=10, c=0, k=25` が `1.000`、`totals=[10,10,3,10], corrects=[0,0,0,0], k=5` の平均が `0.250` になる。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py)（ロジック最小反例） · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 採点・表の相違候補（`benchmark-bug-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** LiveCodeBench's code-execution metric scores every prediction, and its pass@k estimator returns 0 when no sample is correct.
- **修正・成立条件:** A prediction must not be skipped because stdin is a substring of it, and pass@k must be rejected for k &gt; n: a sole correct '25' for stdin '5' should score 1, \['30','25'\] should score 0.5, and zero correct samples must never score 1.0.
- **数値確認:** Sole correct '25' with stdin '5' scores pass@1=0.000; 1/2 correct \['30','25'\] scores 1.000 instead of 0.500; n=10,c=0,k=25 returns 1.000.
- **対照条件:** Non-colliding 1/2 correct \['30','999'\] scores 0.500; n=10,c=0,k=10 returns 0.000.
- **データ整合性:** Uses numpy pass@k estimator and pinned compute\_code\_execution\_metrics.py:11-18 logic.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `LiveCodeBench@28fef95ea8c9f7a547c8329f2cd3d32b92c1fa24`（[出典](https://github.com/LiveCodeBench/LiveCodeBench/issues/158)）
- **上流・先行議論:** [LiveCodeBench Issue #158](https://github.com/LiveCodeBench/LiveCodeBench/issues/158) · [LiveCodeBench Issue #187](https://github.com/LiveCodeBench/LiveCodeBench/issues/187)

</details>
<!-- AUTO-CASE-DETAILS:END -->
