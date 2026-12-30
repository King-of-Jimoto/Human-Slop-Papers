# mergekit MergeConfiguration（referenced_modelsの順序がPYTHONHASHSEED依存）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`referenced_models()` が `set` を `list` に変換するため、返るモデルの順序が `PYTHONHASHSEED` に依存する。**

[参照実装（pinned commit）](https://github.com/arcee-ai/mergekit/blob/add55c029182bbbc6f45b8867eee160ff0195bfe/mergekit/config.py#L122-L142) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `Medium` | 未確認（未報告候補） | `external-data` | スクリプト中心 | `add55c029182bbbc6f45b8867eee160ff0195bfe` |
<!-- AUTO-CASE-META:END -->

## 対象命題

pinned commit `add55c029182bbbc6f45b8867eee160ff0195bfe` の `MergeConfiguration.referenced_models()`（`mergekit/config.py:122-142`）は、`ModelReference` を `set` に集めて `return list(models)` する（123行、142行）。

`ModelReference` は pydantic の frozen model（`mergekit/common.py:91-98`）で、そのハッシュは文字列フィールドのハッシュに依存する。CPython の文字列ハッシュはプロセスごとに `PYTHONHASHSEED` で変わるため、`base_model` なしの設定では `referenced_models()` の順序が実行ごとに変わり得る。監査レポート（2026-12-29）は実 mergekit で `PYTHONHASHSEED` 1〜4 が 4 通りの順列になったと記録し、次の利用箇所を挙げている:

- 出力 `config.json` の基盤（`merge.py:287-296`）
- トークナイザ / tagalong の donor（`merge.py:206-210`）
- `chat_template: auto` の同数 tie（`merge.py:164-186`）
- アーキテクチャ推論（`architecture/auto.py`）
- union tokenizer への追加順（`tokenizer/build.py:116`）

本ケースには2つの再現がある。`reproduce.py` は **mergekit を import せず**、`referenced_models()` の本体をそのまま写し、`ModelReference` / `ModelPath` と同じフィールドの pydantic v2 frozen BaseModel を別に定義して実行した**機構の模倣**である。

`real_reproduce.py` は pinned commit の mergekit パッケージを import し、実 `MergeConfiguration.referenced_models()` を子プロセスで実行する。

- 実物で確認した範囲: 上記行のコードを pinned commit で静的に確認し、pydantic v2 の frozen model のハッシュが `PYTHONHASHSEED` に依存することを確認した。加えて `real_reproduce.py` が mergekit 0.1.5（pinned commit の editable install、Python 3.12.3 / pydantic 2.14.4）で実 `MergeConfiguration` を `PYTHONHASHSEED=1..4` の子プロセスから呼び、bbb,aaa,ccc / ccc,aaa,bbb / aaa,bbb,ccc / bbb,aaa,ccc の 3 通り（`distinct_vulnerable_orders=3`）を実測した（`real_expected.txt`）。監査ホストの実 mergekit 実行は 4 通りの順列を報告している。
- 模倣の範囲: `reproduce.py` は pydantic のミラーオブジェクトで子プロセスを 4 つ起動し、シード 1〜4 の順序を観測した（本機は Python 3.14.9 / pydantic 2.14.1 で、3 通りの異なる順序）。mergekit パッケージ自体の呼び出しではない。

## 最小反例

`base_model` なし、`models = [aaa, bbb, ccc]` の設定で、`PYTHONHASHSEED=1,2,3,4` の子プロセスが返した順序:

- seed 1: `bbb,aaa,ccc`
- seed 2: `ccc,aaa,bbb`
- seed 3: `aaa,bbb,ccc`
- seed 4: `bbb,aaa,ccc`

異なる順序は **3 通り**（`distinct_vulnerable_orders=3`）。監査ホストの実 mergekit では 4 シードがすべて異なる順列だった。入力が同じでも、プロセスを変えると `referenced_models()[0]` が変わる。

## 対照条件

同じ走査を「順序を保存する重複排除」で行うと、4 シードすべてで `aaa,bbb,ccc` のまま（`fixed_order_identical_across_seeds=True`）。したがって非決定性の原因は集合化（`set` → `list`）であり、設定やモデル順ではない。

## スコープと限界

- 本ケースの具体的な順列は Python / pydantic のバージョンに依存する。主張する不変条件は「同一設定・同一シードなら同一、シードを変えると順序が変わり得る」ことで、特定の順列そのものではない。
- 監査レポートは 4 通り、本機のミラー実行と実 mergekit 実行はいずれも 3 通りだった。これは実装差ではなく、観測環境の Python / ハッシュ実装とシードの差による。
- 公開状況: 監査レポートの照合（2026-12-29）では公開報告なし。本ケース作成時に追加の網羅検索はしていない。
- `formal_status=empirical-only` の理由: 非決定性は CPython のハッシュランダム化に依存する実行時挙動で、形式化された代数的主張ではないため。
- AI 使用: 本ケースは AI（Hermes Agent）が監査レポートと pinned コードから作成した。人手レビューは未実施。研究不正の断定はしない。

![Verification plot](verification.svg)

## 検証資料

[case.json](case.json) · [reproduce.py](reproduce.py) · [expected.txt](expected.txt) · [real_reproduce.py](real_reproduce.py) · [real_expected.txt](real_expected.txt) · [verification.svg](verification.svg)

`reproduce.py` は Python 3.10+ と pydantic v2（mergekit の依存: `pydantic>=2.10.6,<3`）で動く。pydantic が無い場合は stdlib の frozen dataclass にフォールバックする。pinned commit の取得:

```sh
git clone https://github.com/arcee-ai/mergekit
git -C mergekit checkout add55c029182bbbc6f45b8867eee160ff0195bfe
```

実行:

```sh
python3 reproduce.py   # expected.txt と一致
```

実 mergekit での再現（CPU、Python 3.12.3 / torch 2.16.0+cpu / pydantic 2.14.4 で確認）:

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
- **対象命題（誤り／不一致候補）:** referenced\_models() is deterministic: with base\_model unset, the same configuration returns model references in the same order in every process.
- **修正・成立条件:** referenced\_models() returns list(set(...)) of ModelReference objects; string hashing is seeded by PYTHONHASHSEED, so the order varies per interpreter process and can change the output-config base, donor, chat-template tie, architecture inference and union-tokenizer addition order. An order-preserving dedupe fixes it.
- **数値確認:** With a base\_model-less config \[aaa,bbb,ccc\], separate PYTHONHASHSEED=1,2,3,4 child processes return 3 distinct orders in this local pydantic-mirror run (bbb,aaa,ccc; ccc,aaa,bbb; aaa,bbb,ccc); the audit host using real mergekit reported 4 distinct permutations for seeds 1-4. The ordered-dedupe control returns aaa,bbb,ccc for all 4 seeds. Real mergekit 0.1.5 (real\_reproduce.py, Python 3.12.3 / pydantic 2.14.4) returns the same 3 distinct orders for seeds 1-4 (distinct\_vulnerable\_orders=3).
- **対照条件:** Order-preserving dedup over the identical traversal returns exactly aaa,bbb,ccc under every seed (fixed\_order\_identical\_across\_seeds=True).
- **データ整合性:** All 4 child results are permutations of the same 3 model names with no duplicates or missing entries; each child receives the same config and only PYTHONHASHSEED differs; the script asserts permutation validity.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `add55c029182bbbc6f45b8867eee160ff0195bfe`（[出典](https://github.com/arcee-ai/mergekit/blob/add55c029182bbbc6f45b8867eee160ff0195bfe/mergekit/config.py#L122-L142)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
