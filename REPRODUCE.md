# 検算手順 / Verification Guide

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このリポジトリの各ケースと再現スクリプトは AI が作成した確認候補です。必ずご自身でコマンドを実行し、対象バージョンと原典を確認してください。

## 自動検証ハーネス / Automated Harness

Python 3.10以降の標準ライブラリのみで、構造・相対リンク・構文・JSON/CSV・衛生検査（巨大バイナリやローカルパス混入の検出）・標準ライブラリ検算および `case.json` マニフェストを一括検証できる。

```sh
python3 scripts/update_readme.py --check
python3 scripts/validate.py --check-catalog --check-visuals --audit-claims --check-readme
python3 scripts/generate_visuals.py --check
python3 scripts/audit_claims.py
python3 -m unittest discover -s tests -v
```

特定のフォルダだけを検証する場合、または CPU 版 PyTorch 検算も含めて実行する場合:

```sh
python3 scripts/validate.py --case "Layer Normalization" --run-torch --strict-torch-diff
python3 scripts/validate.py --run-torch --strict-torch-diff
```

## 外部データを使わない検算 / Standalone Stdlib Checks

Python 3.10以降の標準ライブラリで、リポジトリ直下から実行する。差分がなければ保存値と一致する。アサーションを有効にして実行する。

```sh
python3 verify.py > actual.txt && diff -u expected.txt actual.txt
python3 identities.py > actual-identities.txt && diff -u identities.txt actual-identities.txt
```

最初の6例はSwitch、DeepSeek-V3、Loss-Free、Differential Transformer、ORPO、DeepScaleR。後の4例はRMSNorm、GQA、LoRA、Autoformer。上流モデルを起動する処理は含まない。

## 数値計算

記録環境はCPU、PyTorch 2.15.0+cu132。直接低精度で行う検算は自動混合精度を使用しない。下記はリポジトリ直下から実行できる。JSONを保存するスクリプトは一時ディレクトリで実行し、保存済みの出力と比較する。

```sh
set -eu
base="$PWD"
work=$(mktemp -d)
cd "$work"
python3 "$base/Layer Normalization/layer.py" > layer.jsonl
diff -u "$base/Layer Normalization/layer.jsonl" layer.jsonl
python3 "$base/Cross Entropy Loss/ce.py" > ce.log
diff -u "$base/Cross Entropy Loss/ce.log" ce.log
python3 "$base/Cross Entropy Loss/reduce.py" > reduce.jsonl
diff -u "$base/Cross Entropy Loss/reduce.jsonl" reduce.jsonl
clip="$base/On the difficulty of training Recurrent Neural Networks"
python3 "$clip/matrix.py"
diff -u "$clip/matrix.json" matrix.json
python3 "$base/Decoupled Weight Decay Regularization/verify.py"
diff -u "$base/Decoupled Weight Decay Regularization/result.json" result.json
```

勾配クリッピングはCPU、形状、スレッド数、カーネルで結果が変わりうる。差分が出たらdtypeと実行条件を先に照合する。GPUや別バージョンで同じ数値になる保証はない。

## モデル・評価器

Transformersを使う実行記録は5.24.1、Trainerの比較はAccelerate 1.16.0。原則として各フォルダを作業ディレクトリとし、個別記事に示した外部ファイルを配置して python3 で実行する。外部ソースを読み込む例では指定版の内容を確認してから使う。モデル重み、原論文PDF、評価用の問題文やコード本体は同梱しない。

結果には保存済みの探索的ログも含む。入力を意図的に選んだ機能検査なので、行数やシード数から母集団での発生率は推定できない。

## 個別検証フォルダ（Transformers 5.24.1・PyTorch 2.15.0・論文フォレンジック）

各検証フォルダには `repro.py`（複数ある場合は `repro_*.py`）等の再現スクリプトと、記録環境（CPU、`CUDA_VISIBLE_DEVICES=""`、PyTorch 2.15.0+cu132、Transformers 5.24.1 等）で再実行した保存出力（`output.txt` / `expected.txt` / `*.jsonl` 等）を同梱している。最新の総件数・再現種別内訳は [README.md](README.md) の自動集計表および [catalog.json](catalog.json) を参照のこと。

- 標準ライブラリのみで即再現できる例（`repro.kind = "stdlib"` / `"root-stdlib"`）: `python3 scripts/validate.py --check-catalog --check-visuals --audit-claims --check-readme` で一括実行される。
- CPU 版 PyTorch のみで再現できる例（`repro.kind = "torch-cpu"`）: `python3 scripts/validate.py --run-torch --strict-torch-diff` で一括実行される。
- 外部パッケージ（Transformers 5.24.1 や SciPy・NumPy 等）を要する例（`repro.kind = "external-data"`）: 各フォルダを作業ディレクトリとして、個別 README の手順に従い `CUDA_VISIBLE_DEVICES="" python3 repro.py` 等で実行する。外部リポジトリ本体・モデル重み・評価問題文は同梱しない。
- 外部リポジトリ本体を同梱しないロジック最小確認例では、個別の README と `case.json` に元の固定コミット SHA・パッケージ版・該当行を明記している。
