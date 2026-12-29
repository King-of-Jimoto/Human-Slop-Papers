# PyTorch clip_grad_norm_（共有勾配の√2水増しと二重縮小）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**共有 `.grad` を含むリストで総ノルムが √2 倍に水増しされ、CPU ではクリップ係数が2回掛かる（二乗縮小）。**

[実装の参照元](https://docs.pytorch.org/docs/stable/generated/torch.nn.utils.clip_grad_norm_.html) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | **`Critical`** | 未確認（未報告候補） | `torch-cpu` | スクリプト中心 | `torch==2.15.0+cu132` |
<!-- AUTO-CASE-META:END -->

CPU上の PyTorch 2.15.0（`torch.nn.utils.clip_grad_norm_`）で、重み共有（Weight Tying）等により同一の `.grad` ストレージを持つパラメータがリストに2回渡ると、2つの誤りが複合する。

1. 総ノルムが $\sqrt{2}$ 倍に水増しされ、本来 `max_norm` 未満の勾配（真のノルム `0.8 < 1.0`）が誤ってクリップ閾値を超える（報告値 `1.131371`）。
2. CPU（`foreach=True`・`foreach=False` 両方）では同じ `.grad` テンソルにクリップ係数 $c$ が**2回**適用され、結果のノルムが $g \cdot c^2$ に二乗縮小される（`0.8` → `0.624999`、`18.0` → `1.0` ではなく `0.027778` で **36倍過小**）。

対照（重複排除した `[p]`）では `0.8` は無変換のまま、`18.0` は正確に `1.000000` へクリップされる。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** clip\_grad\_norm\_ computes the true global L2 norm and rescales gradients by at most max\_norm / total\_norm once, even when tied parameters share gradient storage.
- **修正・成立条件:** Shared parameter/gradient references must be deduplicated before norm aggregation and scaling; passing \[p, p\] (or two parameters sharing one .grad) inflates total\_norm by sqrt(2) and applies clip\_coef twice in-place on CPU.
- **数値確認:** With \[p, p\] on CPU (foreach True/False): true norm 0.8 (&lt; max\_norm 1.0) reports 1.131371 and clips to 0.624999; true norm 18.0 clips to 0.027778 (36x below target 1.0).
- **対照条件:** Deduplicated \[p\] leaves norm 0.8 unchanged at 0.800000 and clips norm 18.0 to exactly 1.000000.
- **データ整合性:** output.txt records exact FP64 norms for both below-threshold (0.8) and above-threshold (18.0) cases across foreach=True and foreach=False.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `torch==2.15.0+cu132`（[出典](https://docs.pytorch.org/docs/stable/generated/torch.nn.utils.clip_grad_norm_.html)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
