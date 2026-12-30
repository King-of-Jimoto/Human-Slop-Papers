# mergekit TensorWriter（出力ディレクトリ再利用で古いindexが残る）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**出力先ディレクトリを再利用すると古い `model.safetensors.index.json` が残り、mergekit 自身のローダーと Hugging Face のローダーが別の重みを読む。**

[参照実装（pinned commit）](https://github.com/arcee-ai/mergekit/blob/add55c029182bbbc6f45b8867eee160ff0195bfe/mergekit/io/tensor_writer.py#L42) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `High` | 未確認（未報告候補） | `external-data` | スクリプト中心 | `add55c029182bbbc6f45b8867eee160ff0195bfe` |
<!-- AUTO-CASE-META:END -->

## 対象命題

pinned commit `add55c029182bbbc6f45b8867eee160ff0195bfe` では:

- `TensorWriter.__init__`（`mergekit/io/tensor_writer.py:42`）は `os.makedirs(out_path, exist_ok=True)` だけで、既存ファイルを消さない。
- `finalize()`（`tensor_writer.py:133-183`）は `total_shards > 1` のときだけ `model.safetensors.index.json` を書く（171行）。1 シャードのときは古い index を残したままにする。
- `ShardedTensorIndex.from_disk`（`mergekit/io/lazy_tensor_loader.py:34-80`）は `model.safetensors` が存在しても、`model.safetensors.index.json` があれば index の `weight_map` を読む（54行）。
- Hugging Face の既定の解決順は単一 `model.safetensors` を優先する。

本ケースには2つの再現がある。`reproduce.py` は pinned コードの制御フローを stdlib で模倣したもの、`real_reproduce.py` は pinned commit の mergekit パッケージ自体を実際に動かす再現である。

- 実物で確認した範囲: 上記行のコードを pinned commit で静的に確認した。加えて `real_reproduce.py` が mergekit 0.1.5（pinned commit の editable install）+ torch 2.16.0+cpu + transformers 5.27.1 + safetensors 0.8.0 で `MergeConfiguration` / `run_merge` を実行し、実 `LazyTensorLoader` と実 `LlamaForCausalLM.from_pretrained` の読み出しを比較した。合成 Llama（vocab 42、hidden 32、2層、21テンソル、old=1.0/new=2.0）で、方向A（旧16シャード→新1シャード）は mergekit=1.000000 / HF=2.000000 / 全テンソル max_abs_diff=1.000000、方向B（旧1シャード→新16シャード）は mergekit=2.000000 / HF=1.000000 / diff=1.000000。空ディレクトリ対照は両方向とも 0.000000。実測出力は `real_expected.txt`。監査レポート（2026-12-29）は実重みで最大差 0.0968 を報告している。
- 模倣の範囲: `reproduce.py` は `TensorWriter.finalize` の命名・index 書き出し規則と `ShardedTensorIndex.from_disk` の解決順を Python で再実装し、stdlib 製 F32 safetensors に対して動かしたもの。torch / transformers は未使用。

## 最小反例

合成 F32 テンソル（旧 = 1.0、新 = 2.0）で:

1. 2 シャード + index の旧モデルを書き、同じディレクトリへ 1 シャードの新マージを書く。
2. 結果は `model-00001-of-00002.safetensors`、`model-00002-of-00002.safetensors`、`model.safetensors`、`model.safetensors.index.json` が共存する。
3. mergekit リゾルバは古い index を読み **w=1.000000**、HF リゾルバは新しい単一ファイルを読み **w=2.000000**。最大差 **1.000000**。
4. 逆方向（旧 1 シャード → 新 2 シャード）でも mergekit = 2.000000 / HF = 1.000000 で最大差 **1.000000**。

## 対照条件

新規の空ディレクトリに同じ新マージを書くと、両 consumer が同じファイルを読み、どちらの方向でも `max_abs_diff=0.000000`（`control_a_same_resolver=True` / `control_b_same_resolver=True`）。

## スコープと限界

- 実 mergekit の end-to-end 実行は `real_reproduce.py` で実施済み（合成モデル、CPU、torch 2.16.0+cpu / transformers 5.27.1）。実重みでの 0.0968 は本項では再測定していない。pinned commit の入手方法と実行手順は下記。
- 0.0968 は監査ホストの実重みでの値で、本ケースの合成値 1.0 とは別。本ケースが主張するのは機構（解決順と残存ファイル）であり、特定の数値ではない。
- 公開状況: 監査レポートの照合（2026-12-29）では mergekit の issue / PR に該当報告なし。本ケース作成時に追加の網羅検索はしていない。
- `formal_status=empirical-only` の理由: 欠陥はファイルシステム上の残存ファイルとローダーの優先順位に依存する運用上の不変条件で、代数的主張として形式化する対象ではないため。
- AI 使用: 本ケースは AI（Hermes Agent）が監査レポートと pinned コードから作成した。人手レビューは未実施。研究不正の断定はしない。

![Verification plot](verification.svg)

## 検証資料

[case.json](case.json) · [reproduce.py](reproduce.py) · [expected.txt](expected.txt) · [real_reproduce.py](real_reproduce.py) · [real_expected.txt](real_expected.txt) · [verification.svg](verification.svg)

`reproduce.py` は Python 3.10+ の stdlib のみで動く。pinned commit の取得:

```sh
git clone https://github.com/arcee-ai/mergekit
git -C mergekit checkout add55c029182bbbc6f45b8867eee160ff0195bfe
```

実行:

```sh
python3 reproduce.py   # expected.txt と一致
```

実 mergekit での再現（CPU、Python 3.12.3 / torch 2.16.0+cpu / transformers 5.27.1 / safetensors 0.8.0 / pydantic 2.14.4 で確認）:

```sh
python3 -m venv .venv
.venv/bin/pip install --index-url https://download.pytorch.org/whl/cpu torch==2.16.0
.venv/bin/pip install -e <checkout of arcee-ai/mergekit at add55c029182bbbc6f45b8867eee160ff0195bfe>
.venv/bin/python real_reproduce.py   # real_expected.txt と一致
```

<!-- AUTO-CASE-DETAILS:START -->
<details>
<summary>判定・検証メタデータ（case.json 自動同期）</summary>

- **機械分類:** 実装仕様の相違候補（`impl-mismatch-proven` / `empirical-only`）
- **対象命題（誤り／不一致候補）:** Reusing a merge output directory yields one model directory whose consumers agree: after a 2-shard merge followed by a 1-shard merge, both mergekit and Hugging Face loaders read the newly written model.safetensors.
- **修正・成立条件:** TensorWriter never deletes prior files and writes an index only for multi-shard merges, so a stale model.safetensors.index.json survives; ShardedTensorIndex.from\_disk follows any existing index while transformers prefers the single model.safetensors, and the two read different weights until the old index/shards are removed or a fresh output directory is used.
- **数値確認:** Synthetic F32 tensors (old=1.0, new=2.0): after 2-shard-&gt;1-shard re-merge, mergekit resolver reads the stale index shard (w=1.000000) while the HF resolver reads new model.safetensors (w=2.000000), max\_abs\_diff=1.000000; reverse direction (old 1-shard -&gt; new 2-shard) gives mergekit w=2.000000 vs HF w=1.000000, max\_abs\_diff=1.000000. Real mergekit run (real\_reproduce.py, synthetic 42-vocab 2-layer Llama, 21 tensors, 16-shard vs 1-shard): direction A mergekit\_q\_proj\_mean=1.000000 vs hf\_q\_proj\_mean=2.000000, direction B mergekit=2.000000 vs HF=1.000000, max\_abs\_diff\_all\_tensors=1.000000; both empty-directory controls 0.000000.
- **対照条件:** Fresh empty output directories for both directions: both consumers resolve to the same file and read w=2.000000, max\_abs\_diff=0.000000 (control\_a\_same\_resolver=True, control\_b\_same\_resolver=True).
- **データ整合性:** Actual stdlib safetensors files are written to a temp directory; after reuse the directory contains two old shards, the new model.safetensors and the stale model.safetensors.index.json; old and new values are distinct and both tensor keys (w,b) are present. The script asserts the exact file list and values. The real run writes genuine mergekit safetensors, compares all 21 tensors between LazyTensorLoader and LlamaForCausalLM, and asserts stale-index/single-file coexistence and distinct values.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `add55c029182bbbc6f45b8867eee160ff0195bfe`（[出典](https://github.com/arcee-ai/mergekit/blob/add55c029182bbbc6f45b8867eee160ff0195bfe/mergekit/io/tensor_writer.py#L42)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
