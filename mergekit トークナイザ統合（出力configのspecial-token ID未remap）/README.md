# mergekit トークナイザ統合（出力configのspecial-token ID未remap）

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このページの記述・解釈・再現コードは AI が作成した確認候補です。前提の見落としや誤読の可能性があるため、必ず原典と再現スクリプトをご自身で確認してください。

**`tokenizer_source` が別モデルのとき、mergekit は出力トークナイザを差し替えるのに、出力 `config.json` の `vocab_size` しか更新しない。`bos_token_id` / `eos_token_id` は base モデルの ID のまま残る。**

[参照実装（pinned commit）](https://github.com/arcee-ai/mergekit/blob/add55c029182bbbc6f45b8867eee160ff0195bfe/mergekit/merge.py#L349-L366) · [一覧](../README.md)

<!-- AUTO-CASE-META:START -->
| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |
|---|---|---|---|---|---|
| 実装 (`implementation`) | `High` | 既報・関連Issueあり | `external-data` | スクリプト中心 | `add55c029182bbbc6f45b8867eee160ff0195bfe` |

> [!NOTE]
> **既報・関連 Issue あり:** このケースは既報または関連議論がある項目として分類されています。
<!-- AUTO-CASE-META:END -->

## 対象命題

pinned commit `add55c029182bbbc6f45b8867eee160ff0195bfe` では:

- 出力 config は `_model_out_config`（`mergekit/merge.py:287-306`）が `base_model` の config から作る（`base_model` が無ければ `referenced_models()[0]`）。
- 出力トークナイザは `tokenizer_source` が別モデルなら、そのモデルのトークナイザを `AutoTokenizer.from_pretrained` で読む（`mergekit/tokenizer/build.py:218-224`）。
- マージ後の config 更新は `_update_config_vocab`（`mergekit/merge.py:349-366`）だけで、設定するのは `vocab_size` のみ。`bos_token_id` / `eos_token_id` を出力トークナイザから写す処理は `merge.py` のマージ経路にない（`tokensurgeon` 以外に `bos_token_id` / `eos_token_id` を触る箇所はない）。

本ケースには2つの再現がある。`reproduce.py` はこの config / tokenizer の書き出し判断を **JSON ベースの最小ミラー**で再現したもので、**mergekit や transformers の実行ではない**。

`real_reproduce.py` は pinned commit の mergekit パッケージと実 transformers を動かして再現する。

- 実物で確認した範囲: 上記行のコードを pinned commit で静的に確認した。加えて `real_reproduce.py` が mergekit 0.1.5（pinned commit の editable install）+ torch 2.16.0+cpu + transformers 5.27.1 で、実 `LlamaConfig` / BPE トークナイザ（語彙42、base bos/eos=1/2、donor bos/eos=40/41）を作り `run_merge` を実行した。`tokenizer_source` に donor モデル参照を指定したマージでは、出力 `config.json` は `bos_token_id=1` / `eos_token_id=2` / `vocab_size=42`、出力トークナイザは `bos_token_id=40` / `eos_token_id=41` / 語彙42 となり、`bos_match=False` / `eos_match=False`。出力語彙では config の eos=2 が `ordinary_1`、トークナイザの eos=41 が `</s>` を指す（`real_expected.txt`）。監査レポート（2026-12-29）は、出力トークナイザの `<s>` が 40、`</s>` が 41 でも `config.json` の `bos_token_id` / `eos_token_id` が 1 / 2 のままになる例を報告している。
- 実物で未確認・追加観測の範囲: `tokenizer_source: union` のマージも実測したが、この合成設定では union 出力の bos/eos は `1/2` で config と一致した（`union_bos_match=True` / `union_eos_match=True`）。union 出力は `vocab_size=81` で、埋め込み行数も 81 と一致しており、本設定では ID 不一致は出なかった（一致を不一致として扱わない）。
- 模倣の範囲: `reproduce.py` は `_update_config_vocab` と `set_config_value` の本体をそのまま写し、`config.json` と `tokenizer_config.json` を実ファイルとして書き出して読み戻したもの。`MiniTokenizer` は transformers の `PreTrainedTokenizerBase` の最小代用であり、実際のシリアライズ形式とは異なる。

## 最小反例

- base モデル: `bos_token_id=1`、`eos_token_id=2`、`vocab_size=8`
- `tokenizer_source` の donor: `bos_token_id=40`、`eos_token_id=41`、`vocab_size=42`
- マージ後の出力 `config.json`: `bos_token_id=1`、`eos_token_id=2`、`vocab_size=42`
- マージ後の出力 `tokenizer_config.json`: `bos_token_id=40`、`eos_token_id=41`、`vocab_size=42`
- 結果: `bos_match=False`、`eos_match=False`。`vocab_size` だけが更新されている。

より具体的には、この出力語彙では config の `eos_token_id=2` は普通トークン `ordinary_2` を指し、トークナイザの EOS は ID 41 の `</s>` である。停止条件が通常トークンに化け得る。

## 対照条件

不足している remap（出力トークナイザの `bos_token_id` / `eos_token_id` を出力 config に写す）を追加すると、`bos_match=True`、`eos_match=True` になる。`vocab_size=42` が config / tokenizer_config / tokenizer.json で一致していることも確認した。

## スコープと限界

- 本ケースは I-05 の (a)（config の special-token ID 未 remap）を中心に扱う。監査レポートが同時に挙げる (b) `tokenizer_source: base` の埋め込みソース無視、(c) Qwen-VL 系の `vocab_size` 取得誤りは本ケースでは再現していない。
- 実 mergekit / transformers の end-to-end 実行は `real_reproduce.py` で実施済み（合成トークナイザ、CPU）。トークン ID と語彙は最小の合成値で、実モデルの語彙ではない。union 経路では本合成設定で bos/eos 不一致が出なかったため、I-05(a) の実物確認は donor 参照経路が主で、union は一致結果として併記する。
- 公開状況: 監査レポートの照合（2026-12-29）では、トークナイザ統合の個別の既知 issue はあるが、本監査の組み合わせは未整理と記載されている。レポートに具体的な issue 番号・URL の列挙がないため、`upstream_links` は空とし、推測でリンクを補わない。
- `formal_status=empirical-only` の理由: 欠陥は保存されるファイル間の ID 整合性という実装上の不変条件で、形式証明の対象というより実行・比較で確かめる性質のため。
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
- **対象命題（誤り／不一致候補）:** When tokenizer\_source names another model, the saved output config and output tokenizer agree on special-token IDs because \_update\_config\_vocab updates what is needed after the tokenizer swap.
- **修正・成立条件:** \_update\_config\_vocab only sets vocab\_size; the output config is copied from base\_model and keeps bos\_token\_id=1/eos\_token\_id=2 while the saved donor tokenizer has bos\_token\_id=40/eos\_token\_id=41, so stop/pad IDs can silently refer to ordinary tokens unless special-token IDs are remapped from the output tokenizer.
- **数値確認:** The output config saved from base\_model keeps bos\_token\_id=1/eos\_token\_id=2 while the output tokenizer saved from tokenizer\_source has bos\_token\_id=40/eos\_token\_id=41; vocab\_size is updated to 42 in both (bos\_match=False, eos\_match=False). In the output vocab, config eos id 2 decodes to ordinary\_2 while tokenizer eos id 41 is &lt;/s&gt;. Real mergekit run (real\_reproduce.py, donor vocab \[&lt;unk&gt;,ordinary\_0..38,&lt;s&gt;,&lt;/s&gt;\]): output config bos\_token\_id=1/eos\_token\_id=2/vocab\_size=42, output tokenizer bos\_token\_id=40/eos\_token\_id=41/vocab\_size=42, bos\_match=False, eos\_match=False, config eos id 2 decodes to ordinary\_1 while tokenizer eos id 41 is &lt;/s&gt;. The union run in this setup matched at 1/2 with vocab\_size=81 and 81 embedding rows.
- **対照条件:** Adding the missing remap (copying the output tokenizer's bos/eos IDs 40/41 into the output config) makes both IDs match (control\_remapped bos\_match=True eos\_match=True).
- **データ整合性:** config.json and tokenizer\_config.json are written to and read back from a temp directory; vocab\_size is consistent (42) across config, tokenizer\_config and tokenizer.json, and assertions check the distinct ID values before and after. The real run asserts config vocab\_size == output tokenizer vocab\_size == 42, distinct bos/eos IDs (1/2 vs 40/41), and prints the decoded tokens from the real output tokenizer.
- **再現コマンド:** `python3 reproduce.py` / 比較基準: `expected.txt`
- **形式検証:** スクリプト再現中心（`empirical-only`）
- **固定参照:** `add55c029182bbbc6f45b8867eee160ff0195bfe`（[出典](https://github.com/arcee-ai/mergekit/blob/add55c029182bbbc6f45b8867eee160ff0195bfe/mergekit/merge.py#L349-L366)）

</details>
<!-- AUTO-CASE-DETAILS:END -->
