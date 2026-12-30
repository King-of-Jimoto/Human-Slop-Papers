# mergekit TensorWriter（Windowsでfinalizeのos.renameが既存ファイルで失敗する）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**Windows では `finalize` の `os.rename` が既存ファイルで `FileExistsError` になるため、同じディレクトリへの再マージが全計算の後に失敗する。**

[参照実装（pinned commit）](https://github.com/arcee-ai/mergekit/blob/add55c029182bbbc6f45b8867eee160ff0195bfe/mergekit/io/tensor_writer.py#L165-L168) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `High` | 未確認（未報告候補） | `external-data` | スクリプト中心 | `add55c029182bbbc6f45b8867eee160ff0195bfe` |
<!-- AUTO-CASE-META:END -->

## 対象命題

pinned commit `add55c029182bbbc6f45b8867eee160ff0195bfe` の `TensorWriter.finalize`（`mergekit/io/tensor_writer.py:145-168`）は、シャードを HF 形式の名前に変えるために `os.rename(old_path, new_path)` を呼ぶ。1 シャードなら `model-1.safetensors` → `model.safetensors`、複数なら `model-1.safetensors` → `model-00001-of-0000N.safetensors`。

POSIX の `os.rename` は送り先を上書きするが、Windows では送り先が存在すると `FileExistsError`（WinError 183）になる。

本ケースには2つの再現がある。`reproduce.py` は pinned コードの rename 手順を写し **Windows の `os.rename` の意味論を POSIX 上でエミュレート**したもので、**Windows 実機での再実行ではない**。

`real_reproduce.py` は pinned commit の mergekit 自体を POSIX（Linux）で実行し、実 `TensorWriter.finalize` の rename 経路を確認するものである。

- 実物で確認した範囲: 上記行のコードを pinned commit で静的に確認した。加えて `real_reproduce.py` が mergekit 0.1.5（pinned commit の editable install）+ torch 2.16.0+cpu + transformers 5.27.1 で同一ディレクトリに1シャードのマージを2回実行し、2回目の `os.rename('model-1.safetensors' -> 'model.safetensors')` 呼び出し時点で宛先が存在すること（`second_rename_dst_exists=True`）と、POSIX では上書き成功して値が 2.000000 になることを実測した。Linux 上では `FileExistsError` は観測されていない（`windows_file_exists_error_observed_on_this_host=false`）。実測出力は `real_expected.txt`。監査レポート（2026-12-29）は Windows ホストで `FileExistsError: [WinError 183] ... 'model-1.safetensors' -> 'model.safetensors'` を確認している。
- 模倣の範囲: `reproduce.py` は `finalize` の 1 シャード用 rename 手順と、Windows の「送り先が存在すれば例外」という規則を Python で実装し、stdlib 製 F32 safetensors で動かしたもの。POSIX 側は本物の `os.rename` を対照に使った。

## 最小反例

1. 新規ディレクトリに 1 シャードのマージ（w=1.0）を書くと `model.safetensors` ができる（Windows 意味論でも成功）。
2. 同じディレクトリにもう一度 1 シャードのマージ（w=2.0）を書くと、`model-1.safetensors` を書いた後の finalize で `os.rename` が **FileExistsError**。
3. 失敗後、`model.safetensors` は古い **1.000000** のまま、`model-1.safetensors` に新しい **2.000000** が残る（2 ファイル共存）。
4. 対照の POSIX 意味論では同じ 2 回目のマージが成功し、`model.safetensors` は **2.000000** に上書きされ、ファイルは 1 個だけになる。
5. 新規ディレクトリでの Windows 意味論のマージは成功し、**2.000000** の `model.safetensors` ができる。

## 対照条件

同じ手順を本物の POSIX `os.rename` で実行すると 2 回目も成功する（`second_merge=ok`、ファイルは `model.safetensors` のみ、w=2.000000）。また Windows 意味論でも空の新規ディレクトリなら成功する（`merge=ok`、w=2.000000）。

これにより、原因が「送り先の既存ファイル」と「`os.rename` のプラットフォーム差」であることを切り分けた。

## スコープと限界

- 実 mergekit 実行も Linux 上であり、Windows 実機での再実行ではない。`real_reproduce.py` は POSIX で上書き成功する実 rename 経路と「宛先が存在する」トリガ条件を確認し、Windows の `FileExistsError` は既知のプラットフォーム仕様として区別している（Linux では出ないものを出たことにしていない）。
- 監査の Windows 実行は 1 シャードの例だが、複数シャードでも同じシャード数への再マージでは最終名が既存になり同様に失敗する（コード上の帰結であり、本スクリプトでは 1 シャードのみ実演）。
- 公開状況: 監査レポートの照合（2026-12-29）では公開報告なし。本ケース作成時に追加の網羅検索はしていない。
- `formal_status=empirical-only` の理由: 欠陥は OS のファイル API の意味論に依存し、形式証明よりもプラットフォーム別の実行・エミュレーションで確かめる性質のため。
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

実 mergekit での再現（CPU、Linux/POSIX、Python 3.12.3 / torch 2.16.0+cpu / transformers 5.27.1 / safetensors 0.8.0 / pydantic 2.14.4 で確認）:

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
- **対象命題（誤り／不一致候補）:** TensorWriter.finalize can rewrite an existing output directory on any platform: os.rename('model-1.safetensors', 'model.safetensors') succeeds even when model.safetensors already exists.
- **修正・成立条件:** On Windows os.rename raises FileExistsError (WinError 183) when the destination exists, so a second merge with the same shard count aborts in finalize after all compute, leaving the old model.safetensors and a new model-1.safetensors; os.replace (plus unique temporary names) is required for atomic overwrite.
- **数値確認:** Windows-semantics second merge into the same directory writes model-1.safetensors (w=2.000000) and then finalize raises FileExistsError; the old model.safetensors still holds w=1.000000. The POSIX os.rename control succeeds and leaves model.safetensors w=2.000000; the fresh-directory Windows control succeeds with w=2.000000. Real mergekit on Linux (real\_reproduce.py): second rename model-1.safetensors-&gt;model.safetensors had dst\_exists=True and succeeded, leaving model.safetensors q\_proj mean=2.000000; windows\_file\_exists\_error\_observed\_on\_this\_host=false.
- **対照条件:** Same sequence with real POSIX os.rename overwrites the destination (second\_merge=ok, only model.safetensors, w=2.000000); Windows semantics into a fresh directory also succeeds (merge=ok, w=2.000000).
- **データ整合性:** Real on-disk minimal F32 safetensors files in a temp directory; after the failed finalize both model.safetensors (1.0) and the leftover model-1.safetensors (2.0) exist with distinct values, while controls leave one file. The script asserts file lists and values. In the real run the spy confirms the destination exists at the second rename, model-1.safetensors is consumed, and the overwritten model.safetensors holds the new value 2.000000.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `add55c029182bbbc6f45b8867eee160ff0195bfe`（[出典](https://github.com/arcee-ai/mergekit/blob/add55c029182bbbc6f45b8867eee160ff0195bfe/mergekit/io/tensor_writer.py#L165-L168)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
