# PaperCVE 採用記録

[English](README.md) · 日本語 · [一覧 (JA)](../README.md) · [貢献ガイド](../CONTRIBUTING.md)

メンテナ審査を通過した `[audit]` Issue の原文・追試履歴・審査判断を `<Issue番号>.json` として保存します。採用は証拠の記録であり、未修正や異議ありの案件もそのまま残ります。

- **ケースフォルダとの違い:** メンテナ審査済みの `findings/<Issue番号>.json` とは異なり、リポジトリ直下の各ケースフォルダは **AI が作成した人手未確認の確認候補**です。原典と再現コードをご自身で確認してください。
- **ケースとの連携:** 各ケースフォルダの `case.json` の任意フィールド `papercve` から紐づけでき、次のコマンドで下書きを生成できます：
  ```sh
  python3 scripts/papercve_bridge.py import-draft --finding findings/<Issue番号>.json
  ```

<details>
<summary>メンテナ初期セットアップ（初回のみ）</summary>

1. **空の `records` ブランチを作成**して GitHub に push し、`papercve-intake.yml` が `main` と分離して記録 JSON を保存できるようにします：
   ```sh
   git switch --orphan records
   git commit --allow-empty -m "Initialize PaperCVE records branch"
   git push -u origin records
   git switch main
   ```
2. **Bot 所有のインデックス Issue を作成:** GitHub Actions の `PaperCVE Evidence Intake` を `workflow_dispatch`（`init_index=true`）で実行します（`github-actions[bot]` 作成の Issue のみ有効、人間作成の Issue は fail-closed で拒否されます）。必要に応じてリポジトリ変数 `PAPERCVE_INDEX_ISSUE` に Issue 番号を固定してください。
3. **デフォルトブランチ（`main`）のブランチ保護設定:** `scripts/validate.py` と `papercve_bridge.py check-archives` はオフライン構造・整合性を検査します。ライブ受付記録・blob SHA 照合の権威チェックとして、`.github/workflows/papercve-intake.yml`（同ファイル限定のリポジトリ Actions ポリシーで `pull_request_target` を許可）がデフォルトブランチ向け PR の head SHA に報告する `papercve/archive-check` ステータスを、デフォルトブランチの保護ルールでのみ必須にしてください。

</details>

[PaperCVE スキル](../.agents/skills/papercve/SKILL.md) · [記録フォーマット](../.agents/skills/papercve/references/records.md)
