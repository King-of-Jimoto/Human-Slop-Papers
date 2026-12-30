# Language Models are Unsupervised Multitask Learners

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table 2 のパラメータ数 117M / 345M / 762M / 1542M は誤りで、正しくは 124M / 355M / 774M / 1558M（著者 README で認め済みの既知 errata）。**

[原論文](https://openai.com/index/better-language-models/) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| ベンチマーク・表 (`benchmark`) | `Low` | 後版で修正済 | `stdlib` | スクリプト中心 | `Radford et al. 2019 Table 2` |

> [!NOTE]
> **後版で修正済:** このケースは後続バージョンで修正または条件が補完されています（記録は対象版時点の検証です）。
<!-- AUTO-CASE-META:END -->

Radford et al. (2019) Table 2 は GPT-2 の各サイズのパラメータ数を 117M / 345M / 762M / 1542M と記載している。記載されたアーキテクチャ（語彙 50257、文脈長 1024、埋め込み共有、1層あたり `12d^2+13d`）から再計算すると 124.4M / 354.8M / 774.0M / 1557.6M になる。

1. **数値反例:** 全サイズで印刷値が 5M 以上小さい。
2. **対照条件:** 再計算値は現在広く使われる修正後の GPT-2 サイズと一致する。
3. **修正:** 124M / 355M / 774M / 1558M。著者 README でも誤りと認められている既知 errata として記録する。

![Verification plot](verification.svg)

## 範囲と限界

表の誤植の記録であり、実験結果への影響は主張しない。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Table 2 of Radford et al. 2019 lists GPT-2 parameter counts as 117M, 345M, 762M and 1542M.
- **修正・成立条件:** The counts from the stated architecture are 124.4M, 354.8M, 774.0M and 1557.6M, as the authors later acknowledged. Formalization is out of scope because this is table arithmetic.
- **数値確認:** Table 2 prints 117M/345M/762M/1542M parameters. From the stated architecture (vocab 50257, context 1024, tied embeddings; per layer 12d^2+13d) the counts are 124.4M/354.8M/774.0M/1557.6M. The authors' README later acknowledged the Table 2 counts were wrong.
- **対照条件:** The recomputed 124M/355M/774M/1558M figures match the widely used corrected GPT-2 sizes, isolating the error to the printed Table 2 numbers.
- **データ整合性:** Exact integer arithmetic from the printed layer counts and widths; no external data.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `Radford et al. 2019 Table 2`（[出典](https://openai.com/index/better-language-models/)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
