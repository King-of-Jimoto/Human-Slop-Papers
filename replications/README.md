# Independent Replications / 追試ログ

> [!WARNING]
> **AI 生成ケースの独立追試を歓迎します:** このリポジトリの元ケースは AI が作成した確認候補（人手未確認）です。再現した報告だけでなく、再現しなかった報告・前提違いの指摘・最新版での修正確認も同様に重要です。

[Index (JA)](../README.md) · [Index (EN)](../README.en.md) · [Schema](../schema/replication.schema.json) · [CLI Helper](../scripts/log_replication.py)

既存ケースを別の環境・OS・ハードウェア・ライブラリ版で追試（再現した／しなかった／最新版で修正済みを確認）した記録を置くディレクトリです。1追試＝1 JSON ファイル（`YYYY-MM-DD-<handle>-<slug>.json`）です。同名の記録がある場合、末尾に `-2`、`-3` を付けて保存します。

## 1. Issue で気軽に追試報告する（PR不要）

GitHub の **Issues → New issue → Log a replication (追試報告)** を選んで、対象ケース・結果・環境・コマンド・実測出力を貼るだけで完了します。

## 2. PR で追試ログを追加する（1コマンド）

`stdlib` / `root-stdlib` / `torch-cpu` ケースは `--run` で自動実行＋出力記録できます：

```sh
python3 scripts/log_replication.py \
  --case "Switch Transformers： Scaling to Trillion Parameter Models with Simple and Efficient Sparsity" \
  --verifier "@your-handle" \
  --outcome reproduced \
  --run

python3 scripts/audit_claims.py --write-checksums
python3 scripts/update_readme.py
python3 scripts/validate.py --check-catalog --check-visuals --audit-claims --check-readme
```

`external-data` ケースや別バージョン検証の場合は `--command` と `--output` を手動指定します：

```sh
python3 scripts/log_replication.py \
  --case "Layer Normalization" \
  --verifier "@your-handle" \
  --outcome reproduced \
  --packages "torch==2.16.0+cpu" \
  --hardware "Apple M3 CPU" \
  --command "python3 layer.py" \
  --output "width=4096 bf16 norm=10861.16015625; fp32 norm=0.0"
```

Git の HEAD を `repo_commit` に記録します。公開実行ログがある場合は `--run-url https://…` を指定できます。`--run` は一時コピーで再現コードを実行し、元の保存値と比較します。手動記録では `reproduced` の場合のみ一致を既定とし、`--matches-baseline` または `--differs-baseline` で明示できます。

## 記録済み追試一覧（自動更新）

<!-- AUTO-REPLICATIONS:START -->
| Date | Verifier | Case | Outcome | Environment | Baseline Match | Log |
|---|---|---|---|---|---|---|
| `2026-12-29` | `ci-baseline` | [Switch Transformers： Scaling to Trillion Parameter Models with Simple and Efficient Sparsity](../Switch%20Transformers%EF%BC%9A%20Scaling%20to%20Trillion%20Parameter%20Models%20with%20Simple%20and%20Efficient%20Sparsity/) | `reproduced` | Linux 7.4.0 (x86_64) / Py 3.14.10 / stdlib-only | `yes` | [2026-12-29-ci-baseline-switch-transformers-scaling-to-trill.json](2026-12-29-ci-baseline-switch-transformers-scaling-to-trill.json) |
| `2026-12-29` | `ci-baseline` | [Layer Normalization](../Layer%20Normalization/) | `reproduced` | Linux 7.4.0 (x86_64) / Py 3.14.10 / torch==2.15.0+cu132, transformers==5.24.1, numpy==2.5.5 | `yes` | [2026-12-29-ci-baseline-layer-normalization.json](2026-12-29-ci-baseline-layer-normalization.json) |
<!-- AUTO-REPLICATIONS:END -->
