# LongBench: A Bilingual, Multitask Benchmark for Long Context Understanding

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**正解そのものを渡してもコード採点がゼロになる。**

[採点器の参照元](https://arxiv.org/abs/2308.14508) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `High` | 既知の制約 | `external-data` | [Lean 4](../formal/lean/LongBenchScoring.lean) · [Rocq](../formal/rocq/LongBenchScoring.v) | `THUDM/LongBench@2e00731f8d0bff23dc4325161044d0ed8af94c1e` |

> [!NOTE]
> **既知の制約・議論あり:** このケースは論文・実装上の既知の制約または先行研究で議論されている性質です。
<!-- AUTO-CASE-META:END -->

[固定版の採点器](https://github.com/THUDM/LongBench/blob/2e00731f8d0bff23dc4325161044d0ed8af94c1e/LongBench/metrics.py#L80-L87)は、予測のうち #、//、バッククォートを含む行を飛ばす。文字列や演算子として使われていても対象になる。参照解は同じ処理を受けない。

[配布データ](https://huggingface.co/datasets/THUDM/LongBench/resolve/5e628be450b7e67fb7ae6e201bd6d8f7056f7672/data.zip)の参照解をそのまま予測に使った。ゼロ点はLCCで500行中5行、RepoBench-Pで500行中8行、各E版で300行中8行と3行。分割間で重複しうる。掲載モデルの順位への影響は未検証。

metrics.py を metrics.txt として data.zip と同じ場所に置き、fuzzywuzzy 0.18.0で verify.py を実行する。保存したCSVは問題文とコードを除いた行別記録。

## 検証資料

[verify.py](verify.py)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

![Verification plot](verification.svg)

追加証跡: [results.csv](results.csv)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 採点・表の相違候補（`benchmark-bug-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** Passing exact gold reference code as prediction always matches under LongBench scoring.
- **修正・成立条件:** Applying comment-line filtering symmetrically to prediction and gold preserves exact match.
- **数値確認:** Feeding exact gold reference code as prediction yields score=0.0 on 5/500 lcc, 8/500 repobench-p, 8/300 lcc\_e, and 3/300 repobench-p\_e rows (24/1,600 total).
- **対照条件:** Remaining 1,576/1,600 gold rows score non-zero under the same unmodified scorer, isolating lines containing #, //, or backticks.
- **データ整合性:** results.csv logs 1,600 per-row hashed IDs without copyrighted prompt text across 4 named splits (counts 500/500/300/300).
- **再現コマンド:** Requires LongBench data.zip at dataset revision 5e628be450b7e67fb7ae6e201bd6d8f7056f7672, metrics.py (as metrics.txt), and fuzzywuzzy==0.18.0.
- **形式検証:** [Lean 4](../formal/lean/LongBenchScoring.lean) · [Rocq](../formal/rocq/LongBenchScoring.v)
- **固定参照:** `THUDM/LongBench@2e00731f8d0bff23dc4325161044d0ed8af94c1e`（[出典](https://arxiv.org/abs/2308.14508)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
