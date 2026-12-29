# RULER: What's the Real Context Size of Your Long-Context Language Models?

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**一部の頻度課題は単語を数えずに位置だけで解ける。**

[課題生成の参照元](https://arxiv.org/abs/2404.06654) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `High` | 未確認（未報告候補） | `external-data` | [Lean 4](../formal/lean/RULERPosition.lean) | `NVIDIA/RULER@db43f92ff634bbce1c33d1fb15858aec4bba509a` |
<!-- AUTO-CASE-META:END -->

[生成器](https://github.com/NVIDIA/RULER/tree/db43f92ff634bbce1c33d1fb15858aec4bba509a/scripts/data/synthetic)に対応するシャッフル順をseed 42で復元する。CWEは並べ替え前の先頭10個、FWEは70%、80%、85%位置の単語を読む。質問文から頻度は計算しない。

[4096版](https://huggingface.co/datasets/SaylorTwift/RULER-4096/tree/d2f1acca2d1c4639cf9fbfbea06ccad664e092bd/data)で探索後、同じ処理を[8192版](https://huggingface.co/datasets/SaylorTwift/RULER-8192-llama-3.1-tokenizer-chat-template/tree/21b6b4ed53d9002848c9d3971074a762fc763755/data)に適用。両版ともCWE、FWEそれぞれ500行で参照集合と一致した。対照は復元側だけseed 43に変更。別の抽出規則を試した4096版のniah_multikey_1では500行とも集合不一致だった。

第三者配布の固定データに限る。2版の独立性や実モデルの利用は確認していない。DuckDBが必要。

[採点関数](https://github.com/NVIDIA/RULER/blob/db43f92ff634bbce1c33d1fb15858aec4bba509a/scripts/eval/synthetic/constants.py)をscoring.txtとして各版のparquetと同じ場所に置き、版ごとにaudit.pyを実行。記録は順に部分文字列スコア、集合一致、対照スコアを含む。

## 検証資料

[audit.py](audit.py)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

![Verification plot](verification.svg)

追加証跡: [4096.csv](4096.csv) · [8192.csv](8192.csv)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 採点・表の相違候補（`benchmark-bug-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** RULER's CWE and FWE tasks require reading and counting the words in the context; their answers cannot be recovered from fixed positions alone.
- **修正・成立条件:** A frequency task measures counting only if answer positions cannot be reconstructed from the public generator and seed; inverting the seed-42 shuffle recovers the reference set on 500/500 rows per task from fixed positions, while the wrong seed 43 does not.
- **数値確認:** Position-only seed-42 extraction hits 100.0% (500/500 set\_equal) on both cwe and fwe in 4096.csv and 8192.csv.
- **対照条件:** Wrong-seed control (seed 43) drops cwe to 49.68% (4096) / 20.14% (8192) and fwe to 0.00% (4096) / 19.33% (8192). On niah/vt tasks seed 43 matches seed 42 (seed-independent).
- **データ整合性:** Cross-split check confirms 4096.csv (4,500 rows, 9 tasks x 500) and 8192.csv (1,000 rows, cwe/fwe x 500 only) differ in seed-43 distributions (cwe: 7/500 equal; fwe: 210/500 shared zeros).
- **再現コマンド:** Requires DuckDB, pinned RULER parquet splits, and constants.py placed as scoring.txt.
- **形式検証:** [Lean 4](../formal/lean/RULERPosition.lean)
- **固定参照:** `NVIDIA/RULER@db43f92ff634bbce1c33d1fb15858aec4bba509a`（[出典](https://arxiv.org/abs/2404.06654)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
