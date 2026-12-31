# EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Table 5 の Oxford-IIIT Pets 行のパラメータ比率「5.6x」は印字パラメータ数からは 3.4x で、Geo-Mean「4.7x」にも波及している可能性がある。**

[原論文](https://arxiv.org/abs/1905.11946) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数式・証明 (`math`) | `Low` | 未確認（未報告候補） | `stdlib` | スクリプト中心 | `arXiv:1905.11946v5` |
<!-- AUTO-CASE-META:END -->

Tan &amp; Le (`arXiv:1905.11946v5`) Table 5 は Oxford-IIIT Pets で ResNet-152 58M に対し EfficientNet-B4 17M (5.6x) とし、左側全体の Geo-Mean を 4.7x、§5.3 本文でも「4.7x average」とする。

1. **数値反例:** `58/17 = 3.41` で 5.6x ではない。整数丸めを最大限許しても `58.5/16.5 = 3.55` までしか届かない。印字比率列の幾何平均は 4.66→4.7 で、誤った 5.6 を使って計算されている。各行の印字パラメータ数から比率を作り直すと幾何平均は 4.37→4.4x になる。
2. **対照条件:** 同じ Table 5 の Food-101 行は `41/17 = 2.41`→2.4x、CIFAR 行は `85/4 = 21.25`→21x、Stanford Cars は `41/10 = 4.1x` でいずれも印字と一致する。Table 2 の PNASNet FLOPs 比率 6.0x も `23/4.2 = 5.48`→5.5x と合わない（対照: AmoebaNet-A の同じ 23B は 5.5x と正しい）。
3. **修正:** Pets 行は約 3.4x、Geo-Mean と本文の平均は約 4.4x。既報 errata は見つからなかった。

![Verification plot](verification.svg)

## 範囲と限界

転記・集計の誤りとして記録し、モデルの精度主張や結論への影響は主張しない。不正の主張もしない。

## 検証資料

- 再現スクリプト: [reproduce.py](reproduce.py)（Python 3 標準ライブラリのみ、決定的）
- 実行出力: [expected.txt](expected.txt)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数式・証明の反例候補（`counterexample-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Table 5 of arXiv:1905.11946v5 prints a 5.6x parameter reduction for Oxford-IIIT Pets (58M vs 17M) and a 4.7x geo-mean average.
- **修正・成立条件:** The Pets ratio is about 3.4x and the geo-mean average about 4.4x. No author errata found. Formalization is out of scope because this is arithmetic on the printed tables.
- **数値確認:** Table 5 Pets: 58M vs 17M is 3.41x, not the printed 5.6x (rounding bound 58.5/16.5=3.55). The printed ratios' geo-mean is 4.66 (printed 4.7x), while ratios recomputed from printed parameter counts give 4.37x. Table 2 PNASNet FLOPs ratio 6.0x also exceeds 23/4.2=5.48 (rounding bound 5.66).
- **対照条件:** Same Table 5: Food-101 41/17=2.41-&gt;2.4x, CIFAR 85/4=21.25-&gt;21x, Stanford Cars 41/10=4.1x all match. AmoebaNet-A at the same 23B FLOPs correctly prints 5.5x.
- **データ整合性:** Ratios and geo-means recomputed from printed values only, with explicit rounding-interval bounds.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `arXiv:1905.11946v5`（[出典](https://arxiv.org/abs/1905.11946)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
