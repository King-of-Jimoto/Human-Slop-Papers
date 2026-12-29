# BitNet GPU（`wqkv` `weight_scale` の3等分インデックス誤り）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**CUDAカーネルが `wqkv`（2560/640/640行）を1280行ずつ3等分してスケールを参照し、1920/3840行で誤ったスケールを掛ける。**

[カーネル定義](https://github.com/microsoft/BitNet/blob/0b341e582afbf9e1011f24744b554c96a3477eb5/gpu/bitnet_kernels/bitnet_kernels.h#L79-L82) · [呼び出し元](https://github.com/microsoft/BitNet/blob/0b341e582afbf9e1011f24744b554c96a3477eb5/gpu/bitnet_kernels/bitnet_kernels.cu#L4-L5) · [変換処理](https://github.com/microsoft/BitNet/blob/0b341e582afbf9e1011f24744b554c96a3477eb5/gpu/convert_checkpoint.py#L42-L52) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | **`Critical`** | 未確認（未報告候補） | `stdlib` | [Lean 4](../formal/lean/BitNetWQKVIndex.lean) | `microsoft/BitNet@0b341e582afbf9e1011f24744b554c96a3477eb5` |
<!-- AUTO-CASE-META:END -->

`microsoft/BitNet`（commit `0b341e58`）の `convert_checkpoint.py:42-50` は `wqkv` を Q（2560行）・K（640行）・V（640行）の順で連結し、`wqkv_scale = [s_q, s_k, s_v, 0]` を保存する。しかし `bitnet_kernels.h:80` は `ws_idx = out_idx / (N / ws_num)`（`3840 / 3 = 1280`）で均等分割する。

実モデル `layer-0` スケール（`q=1.21875, k=1.796875, v=2.296875`）での影響：

- 誤スケール行数: **1920 / 3840 行**（行 `1280..3199`）
- Q後半（`1280..2559`）が `s_k` を参照（比 **`1.474359`**）
- K全行（`2560..3199`）が `s_v` を参照（比 **`1.278261`**）
- `ws[3] = 0` は未使用。`gpu/test.py` は `ws = ones(6)` を使うためこの誤りを検出できない。

調査時点で該当 issue は未確認。

![Verification plot](verification.svg)

## 検証資料

[repro.py](repro.py)（ロジック最小反例） · [output.txt](output.txt)

実行環境と注意点は[検算手順](../REPRODUCE.md)を参照。

- **形式検証（Lean 4）:** [Lean 4](../formal/lean/BitNetWQKVIndex.lean)

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `lean4-verified`）
- **対象命題（誤り／不一致候補）:** ladder\_int8xint2\_kernel with ws\_num=3 applies s\_q, s\_k and s\_v to the Q, K and V rows of the concatenated wqkv matrix (2560/640/640 rows).
- **修正・成立条件:** Scale selection must follow the Q/K/V row boundaries (0..2559, 2560..3199, 3200..3839); the equal-thirds index out\_idx / 1280 gives 1920 of 3840 rows (1280..3199) the wrong scale.
- **数値確認:** 1920/3840 rows (1280..3199) receive the wrong scale: row 1280 ratio=1.474359 (s\_k/s\_q), row 2560 ratio=1.278261 (s\_v/s\_k).
- **対照条件:** Rows 0..1279 and 3200..3839 receive the correct scale (ratio=1.000000); gpu/test.py uses ws=ones(6), masking the bug.
- **データ整合性:** Mirrors bitnet\_kernels.cu:4-5, bitnet\_kernels.h:79-82, and convert\_checkpoint.py:42-52 using real layer-0 scales.
- **再現コマンド:** `python3 repro.py` / 比較基準: `output.txt`
- **形式検証:** [Lean 4](../formal/lean/BitNetWQKVIndex.lean)
- **固定参照:** `microsoft/BitNet@0b341e582afbf9e1011f24744b554c96a3477eb5`（[出典](https://github.com/microsoft/BitNet/blob/0b341e582afbf9e1011f24744b554c96a3477eb5/gpu/bitnet_kernels/bitnet_kernels.h#L79-L82)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
