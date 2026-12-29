# PyTorch RMSNorm

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**FP32・BF16の二乗和オーバーフローで、出力と勾配が警告なしにゼロになる。**

[実装の参照元](https://docs.pytorch.org/docs/stable/generated/torch.nn.RMSNorm.html) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 数値計算 (`numerics`) | **`Critical`** | 未確認（未報告候補） | `torch-cpu` | スクリプト中心 | `torch==2.15.0+cu132` |
<!-- AUTO-CASE-META:END -->

CPU上のPyTorch 2.15.0（`torch.rms_norm` / `nn.RMSNorm`）では、要素数Cと入力二乗の積がFP32上限（約3.4e38）を超えると、`rsqrt(inf) = 0` により出力が厳密に `0.0` になる。`C=16` では `|x|=1.0e18` で `9.999999e-01` だが、`1.8e19` と `2.0e19` では NaN も警告も出ず `0.0` に落ち、逆伝播の勾配最大値も `0.0` になる。

同一のFP32入力で `nn.LayerNorm` は有限値を保つ。`eps` の有無に依存せず、BF16でも内部FP32累積のため同じ機構が働く。

既存の[RMSNorm（固定ε）](../Root%20Mean%20Square%20Layer%20Normalization/)とは別の現象。調査時点でPyTorch本体の該当issueは未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py) · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 数値境界の挙動候補（`numeric-boundary-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** PyTorch RMSNorm returns a correctly normalized output and gradient for any finite FP32 input.
- **修正・成立条件:** The mean square must be computed without overflow (for example by rescaling by max|x|); once C\*x^2 exceeds the FP32 range, rsqrt(inf)=0 silently zeroes output and gradient, while inputs up to 1e18 (C=16) normalize correctly.
- **数値確認:** At C=16 FP32, |x|=1.8e19 and 2.0e19 return out\_absmax=0.0 and backward grad\_absmax=0.0 (exact result 1.0).
- **対照条件:** At |x|=1.0e17 and 1.0e18 RMSNorm returns 0.9999999; nn.LayerNorm stays finite at |x|=1.0e19.
- **データ整合性:** output.txt records 4 magnitude probes plus backward grad and LayerNorm parity check on torch 2.15.0+cu132.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `torch==2.15.0+cu132`（[出典](https://docs.pytorch.org/docs/stable/generated/torch.nn.RMSNorm.html)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
