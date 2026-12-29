# 検算手順 / Verification Guide

[一覧 (JA)](README.md) · [Index (EN)](README.en.md) · [追試ログ](replications/README.md) · [貢献ガイド](CONTRIBUTING.md)

> [!WARNING]
> **AI 生成・人手未確認（断定ではありません）:** このリポジトリの各ケースと再現スクリプトは AI が作成した確認候補です。必ずご自身でコマンドを実行し、対象バージョンと原典を確認してください。

## 目的別クイックコマンド

Python 3.10 以降（標準ライブラリのみ）で、リポジトリ直下から実行できます。

| 目的 | コマンド | 追加依存 |
|---|---|---|
| リポジトリ全体の一括検証（CI 標準） | `python3 scripts/validate.py --check-catalog --check-visuals --audit-claims --check-readme` | なし |
| 単一ケースのみ検証 | `python3 scripts/validate.py --case "Layer Normalization" --run-torch` | ケース依存 |
| CPU 版 PyTorch ケースを厳格実行 | `python3 scripts/validate.py --run-torch --strict-torch-diff` | PyTorch CPU |
| 全ケース README の自動整形・同期 | `python3 scripts/format_docs.py && python3 scripts/update_readme.py` | なし |
| ハーネスの単体テスト | `python3 -m unittest discover -s tests -v` | なし |

## 再現環境の分類（`repro.kind`）

最新の総件数・内訳は [README.md](README.md) の自動集計表および [catalog.json](catalog.json) を参照してください。

- **`stdlib` / `root-stdlib`（標準ライブラリのみ）:** 上の一括検証コマンドで自動実行されます。
- **`torch-cpu`（CPU 版 PyTorch のみ）:** `--run-torch --strict-torch-diff` で一括実行されます。
- **`external-data`（外部パッケージ・データ要）:** Transformers 5.24.1・SciPy・NumPy 等が必要です。各フォルダを作業ディレクトリとして、個別 README の手順に従い `CUDA_VISIBLE_DEVICES="" python3 repro.py` 等で実行してください（モデル重み・原論文 PDF・評価問題文は同梱しません）。

<details>
<summary>個別スクリプトの手動検算コマンド（標準ライブラリ・数値計算）</summary>

### 外部データを使わない検算（`root-stdlib`）

リポジトリ直下から実行します。差分がなければ保存値と一致します（最初の 6 例は Switch / DeepSeek-V3 / Loss-Free / Differential Transformer / ORPO / DeepScaleR、後の 4 例は RMSNorm / GQA / LoRA / Autoformer）。

```sh
python3 verify.py > actual.txt && diff -u expected.txt actual.txt
python3 identities.py > actual-identities.txt && diff -u identities.txt actual-identities.txt
```

### 低精度数値計算（PyTorch CPU）

記録環境は CPU、PyTorch 2.15.0+cu132（自動混合精度は未使用）。出力ファイルを生成するスクリプトは一時ディレクトリで実行し、保存済み出力と比較します。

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

> 勾配クリッピングは CPU・形状・スレッド数・カーネルで結果が変わり得ます。差分が出たら dtype と実行条件を先に照合してください。

</details>

<details>
<summary>記録環境・前提条件の注記（Transformers / Accelerate / 外部コード）</summary>

- **記録環境:** CPU（`CUDA_VISIBLE_DEVICES=""`）、PyTorch 2.15.0+cu132、Transformers 5.24.1、Accelerate 1.16.0 等。
- **外部ファイル:** 外部ソースを読み込む例では指定コミット SHA やパッケージ版の内容を確認してから使用してください。モデル重み・原論文 PDF・評価用の問題文やコード本体は同梱しません。
- **探索的ログの扱い:** 意図的に選んだ入力による機能検査であり、行数やシード数から実運用での発生率は推定できません。
- **自動検査コマンド一式:**
  ```sh
  python3 scripts/format_docs.py --check
  python3 scripts/update_readme.py --check
  python3 scripts/generate_visuals.py --check
  python3 scripts/audit_claims.py
  ```

</details>
