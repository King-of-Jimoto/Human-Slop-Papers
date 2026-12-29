# Contributing

[Index (EN)](README.en.md) · [一覧 (JA)](README.md) · [Reproduce](REPRODUCE.md) · [Agent Guide](AGENTS.md) · [Code of Conduct](CODE_OF_CONDUCT.md)

Contributions from anywhere are welcome — both new leads and reports that an entry is wrong or fixed. English is preferred; Japanese is also accepted.

## What Belongs Here

| Category | Scope | Example |
|---|---|---|
| `math` | Counterexample to a formulation or stated assumption | A claimed minimum that is not the minimum |
| `implementation` | Bug in official reference code | A mask misaligned on cached decoding |
| `numerics` | Framework or kernel precision edge case | An update rounded away in BF16 |
| `benchmark` | Dataset, evaluator, or scoring flaw | A reference answer scored as wrong |

## Evidence Rules (Required)

Every submission must include a clear pass/fail `verdict`, concrete numeric output, a matched control, a visual plot, and a data-integrity check. Logic-only or premise-only criticism without verifiable checks is not accepted.

1. **Explicit verdict (`verdict` in `case.json`):** Set `result`, `false_statement`, `corrected_statement`, and `formal_status`.
   - Use `empirical-only` when formal verification is out of scope and explain why.
   - Use `lean4-verified` with a case-specific `formal_lean` proof; CI runs Lean 4.36.0, Rocq/Coq, and Z3 automatically.
2. **Pinned references:** Pin an arXiv ID + version/section, a 40-char GitHub commit SHA, or an exact package version (never moving branches like `main`).
3. **Minimal reproducer & matched control:** Prefer pure Python stdlib (CPU-only PyTorch is allowed) and include a control isolating the cause (e.g., FP32/FP64 reference or fixed code).
4. **Visual & data-integrity evidence:** Embed `verification.svg` (or `<=1 MB` raster image) in `README.md`, declare `evidence.visual`, and document `evidence.data_integrity` (distinct inputs, hashes, duplicate/conflicting rows).
5. **Scope, prior art & hygiene:** Disclose prior upstream issues/PRs and AI assistance (with independent human verification). Never commit PDFs, model weights, files >1 MB, unsafe SVGs, or local paths, and never allege misconduct or extrapolate unmeasured benchmark rankings.

## Pull Request Workflow

1. **Scaffold a case folder** with `scripts/new_case.py` (handles `:`, `?`, `/` sanitization and relative links automatically):

   ```sh
   python3 scripts/new_case.py \
     --title "Your Paper Title" \
     --category math \
     --source-url "https://arxiv.org/abs/0000.00000" \
     --pinned-ref "arXiv:0000.00000v1"
   ```

2. **Fill in the case files:** `README.md`, `case.json` ([`schema/case.schema.json`](schema/case.schema.json)), `reproduce.py`, `expected.txt`, and `verification.svg`. (If copying `templates/case-template/`, change `../../` index links to `../`.)
3. **Sync generated docs and validate locally:**

   ```sh
   python3 scripts/format_docs.py
   python3 scripts/validate.py --write-catalog
   python3 scripts/audit_claims.py --write-checksums
   python3 scripts/update_readme.py
   python3 scripts/validate.py --check-catalog --check-visuals --audit-claims --check-readme
   python3 scripts/auto_review.py pr --base origin/main --head HEAD --fail-on-block
   python3 scripts/validate.py --case "Your Paper Title"
   python3 scripts/validate.py --run-torch --strict-torch-diff   # if using PyTorch
   ```

   Every PR and Issue is also checked automatically by [Auto Review](.github/workflows/auto-review.yml). For AI coding agents, see [`AGENTS.md`](AGENTS.md) and [`llms.txt`](llms.txt).

<details>
<summary><code>case.json</code> field reference &amp; protected branch checks</summary>

### `case.json` Fields

| Field | Allowed Values |
|---|---|
| `status` | `unreported`, `upstream-reported`, `upstream-fixed`, `mathematical-property`, `known-limitation` |
| `severity` | `critical`, `high`, `medium`, `low` |
| `repro.kind` | `stdlib`, `root-stdlib`, `torch-cpu`, `external-data` (`external-data` is skipped in CI; document pinned prerequisites in `README.md`) |

### Protected Branches & Required Checks

- `main` is protected by a repository ruleset requiring pull requests, maintainer review, and passing CI checks (`Verify`, `Formal Verify`, `PaperCVE Evidence Rules`, `Automated PR Review`, and `papercve/archive-check`).
- The `records` evidence-mirror branch blocks deletion and force pushes.
- Security vulnerabilities follow [SECURITY.md](SECURITY.md).

</details>

## Using GitHub Issues (No PR Required)

- **New candidate finding:** Open the **Submit a finding** issue form.
- **Independent replication:** Open **Log a replication**, or run `python3 scripts/log_replication.py --case "<folder>" --verifier "@you" --run` (see [replications/README.md](replications/README.md)).
- **Dispute, correction, or upstream fix:** Open **Dispute or update an entry**.
- **Structured PaperCVE audit (English JSON):** Open **PaperCVE Audit Finding** (`[audit] ` prefix) per [`.agents/skills/papercve/SKILL.md`](.agents/skills/papercve/SKILL.md) and [`.agents/skills/papercve/references/records.md`](.agents/skills/papercve/references/records.md).

<details>
<summary>PaperCVE coexistence workflow details</summary>

- Non-PaperCVE bilingual Issues (`[Finding]`, `[Replication]`, `[Update]`) and standard case-folder PRs run through `auto-review.yml`.
- PaperCVE `[audit]` Issues, `/verify` and `/review` comments, and `findings/<N>.json` archive PRs run through `papercve-intake.yml`.
- Maintainers record decisions via `/review accept|resolve|withdraw|reopen KEY [ID]` and archive reviewed records under [`findings/`](findings/README.md).
- Use `scripts/papercve_bridge.py` to convert between `case.json` manifests and PaperCVE records or inspect pinned upstream sources (`mekiki` / GitHub / PyPI / Hugging Face / arXiv).

</details>

## 日本語クイックスタート

1. `python3 scripts/new_case.py`（または `templates/case-template/` のコピー）で、論文名・演算名の最上位フォルダを作成する。テンプレートを直接コピーした場合は一覧リンクの `../../` を `../` に直す。
2. `README.md`・`case.json`・`reproduce.py`・`expected.txt`・`verification.svg` を記入する。
   - `empirical-only` では形式化が範囲外である理由を書き、`lean4-verified` ではこのケース専用の証明を `formal_lean` に指定する。
   - 出典は arXiv の版と式番号・40 桁コミット SHA・正確なパッケージ版で固定し、対照条件・実測プロット・データ整合性チェック・主張しない範囲を明記する。
3. 以下のコマンドで整形・カタログ更新・一括検証を通してから PR を作成する（Issue フォームからの報告・追試・誤り指摘も歓迎）：

   ```sh
   python3 scripts/format_docs.py && python3 scripts/validate.py --write-catalog && python3 scripts/audit_claims.py --write-checksums && python3 scripts/update_readme.py && python3 scripts/validate.py --check-catalog --check-visuals --audit-claims --check-readme
   ```

> PDF・モデル重み・1 MB 超ファイル・ローカルパスはコミットしないでください。研究不正の指摘や未測定の順位影響の断定は行わず、AI を使用した場合は明記して人手で独立確認してください。
