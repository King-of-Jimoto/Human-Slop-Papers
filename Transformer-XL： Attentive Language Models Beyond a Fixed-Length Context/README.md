# Transformer-XL: Attentive Language Models Beyond a Fixed-Length Context

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**要旨の「80% and 450% longer」は単一の設定では両立せず、`r=0.1` では 80% と約603% になる可能性がある。**

[原論文](https://arxiv.org/abs/1901.02860) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:1901.02860v3` |
<!-- AUTO-CASE-META:END -->

Dai et al. (`arXiv:1901.02860v3`) の要旨・§1 は、relative effective context length (RECL) が RNN より80%、vanilla Transformer より450% 長いと述べ、§4.3 はこれを `r=0.1`、RECL 900 に結び付けている。

1. **表との不整合:** Table 8 の `r=0.1` では XL-151M=900、QRNN=500、Transformer=128。`900/500-1 = 80.0%` は正しいが、`900/128-1 = 603.1%` で450%ではない。
2. **単一設定で両立しない:** `r=0.5` では (100.0%, 525.0%)、`r=1.0` では (133.3%, 446.9%)。450% は RECL 700（別モデル/別設定）に対応する。
3. **対照条件:** 80% は `r=0.1` で厳密、446.9% は `r=1.0` で450%に丸まる。各数値は再現できるが、同じ設定ではない。

![Verification plot](verification.svg)

## 範囲と限界

見出し数値の算術・設定混在の指摘であり、結果を過小評価する方向の誤りで、手法自体への影響は主張しない。著者 errata は見つからなかった。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Transformer-XL learns dependency 80% longer than RNNs and 450% longer than vanilla Transformers (single RECL setting, arXiv:1901.02860v3 abstract and Section 4.3).
- **修正・成立条件:** At r=0.1 (RECL 900 vs QRNN 500 vs Transformer 128) the figures are 80% longer than QRNN and about 603% longer than vanilla Transformer; 450% corresponds to RECL 700 at a different setting. Formalization is out of scope because this is table arithmetic.
- **数値確認:** Abstract/Section 1 claim RECL 80% longer than RNNs and 450% longer than vanilla Transformers. Table 8 at r=0.1 gives XL-151M=900, QRNN=500, Transformer=128: 900/500-1=80.0% but 900/128-1=603.1%, not 450%. No single (model, r) row yields both: r=0.1 -&gt; (80.0, 603.1), r=0.5 -&gt; (100.0, 525.0), r=1.0 -&gt; (133.3, 446.9). The 450% figure matches RECL 700, a different setting than the one giving 80%.
- **対照条件:** The 80% half is exact at r=0.1 (900 vs 500), and 446.9% at r=1.0 rounds to the claimed 450%; each number is reproducible, just not at the same setting.
- **データ整合性:** Integer arithmetic on the three RECL values printed in Table 8; all rows checked, no external data.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:1901.02860v3`（[出典](https://arxiv.org/abs/1901.02860)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
