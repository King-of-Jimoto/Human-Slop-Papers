# Contributing

Contributions from anywhere are welcome. English is preferred; Japanese is also accepted. This project follows the [Code of Conduct](CODE_OF_CONDUCT.md).

## What belongs here

| Category | Scope | Example |
|---|---|---|
| `math` | Counterexample to a formulation or stated assumption | A claimed minimum that is not the minimum |
| `implementation` | Bug in official reference code | A mask misaligned on cached decoding |
| `numerics` | Framework or kernel precision edge case | An update rounded away in BF16 |
| `benchmark` | Dataset, evaluator, or scoring flaw | A reference answer scored as wrong |

## Evidence rules

Every submission must declare an explicit pass/fail `verdict` (what is refuted/mismatched and what holds under added assumptions) and include concrete numeric evidence and a matched control. Logic-only or premise-only criticism without verifiable checks is not accepted.

1. **Declare an explicit verdict (`verdict` in `case.json` and Issue/PR forms).** State `result`, `false_statement`, `corrected_statement`, and `formal_status`. For `empirical-only` findings, explain why formal verification is out of scope. For `lean4-verified`, set `formal_lean` to the dedicated proof for that case. GitHub Actions runs Lean 4.36.0, Rocq/Coq, and Z3 automatically.
2. **Pin exact sources.** Use an arXiv ID with version and equation or section, a GitHub permalink with a 40-character commit SHA, or an exact package version. Branch links such as `main` are not pinned.
3. **Provide a minimal, self-contained reproducer.** Prefer the pure Python standard library. CPU-only PyTorch is allowed.
4. **Do not commit** copyrighted PDFs, model weights, datasets or other files larger than 1 MB, unsafe SVGs (`<script>`, event handlers, external URLs), or local filesystem paths.
5. **Include a matched control** that isolates the cause, such as an FP32/FP64 reference, a shifted/unshifted pair, or a fixed implementation.
6. **Include numeric verification and a visual artifact (`verification.svg` or `<=1 MB` raster image).** Plot real observed values versus the matched control; embed the image in the case `README.md` and declare it in `case.json` under `evidence.visual`.
7. **Document a data-integrity check (`evidence.data_integrity`).** Verify distinct inputs, hashes, duplicate rows, conflicting labels, or unexpected identical values across supposedly different dates, splits, or conditions (when that anomaly itself is the finding, state the exact matching records and baseline comparison).
8. **State scope and non-claims.** Do not allege misconduct. Do not extrapolate to rankings or published numbers without measuring that effect. Keep a verified counterexample separate from untested real-world impact.
9. **Disclose prior art**, including upstream issues and pull requests.
10. **AI-assisted submissions are welcome** if disclosed and independently verified by a human contributor, who has read the sources and run the reproducer.

## Pull request workflow

1. Scaffold a new top-level folder with `scripts/new_case.py` (recommended for both humans and AI agents; handles `:`, `?`, `/` sanitization and relative links automatically), or copy `templates/case-template/`:

   ```sh
   python3 scripts/new_case.py \
     --title "Your Paper Title" \
     --category math \
     --source-url "https://arxiv.org/abs/0000.00000" \
     --pinned-ref "arXiv:0000.00000v1"
   ```

2. Fill in the folder:
   - `README.md`: claim, counterexample, control, scope. Change the two index links from `../../` to `../`, or the link check fails.
   - `case.json`: must conform to [`schema/case.schema.json`](schema/case.schema.json).
   - `reproduce.py`: assert both the discrepancy and the control.
   - `expected.txt`: saved output, or a documented log.
3. Add the entry to both [`README.md`](README.md) and [`README.en.md`](README.en.md). If you cannot write Japanese, add an English line to `README.md` and say so in the pull request.
4. Regenerate the machine-readable catalog and validate locally before opening a pull request:

   ```sh
   python3 scripts/validate.py --write-catalog
   python3 scripts/audit_claims.py --write-checksums
   python3 scripts/update_readme.py
   python3 scripts/validate.py --check-catalog --check-visuals --audit-claims --check-readme
   python3 scripts/auto_review.py pr --base origin/main --head HEAD --fail-on-block
   python3 scripts/validate.py --case "Your Paper Title"
   python3 scripts/validate.py --run-torch --strict-torch-diff   # if the case uses PyTorch
   ```

   Every pull request and issue is also checked automatically by the [Auto Review](.github/workflows/auto-review.yml) GitHub Actions workflow, which posts an itemized review comment (and requests changes or applies triage labels such as `review:auto-passed` / `status:needs-evidence` when verdict, numeric output, matched control, visual artifact, or pinned references are missing).

   For AI coding agents, see [`AGENTS.md`](AGENTS.md) and [`llms.txt`](llms.txt).

   For a PyTorch case, `--run-torch` can be combined with `--case`.

### `case.json` fields

| Field | Values |
|---|---|
| `status` | `unreported`, `upstream-reported`, `upstream-fixed`, `mathematical-property`, `known-limitation` |
| `repro.kind` | `stdlib`, `root-stdlib`, `torch-cpu`, `external-data` |

`external-data` reproducers are not executed in CI. Describe the required files and pinned versions in the case `README.md`.

## Using GitHub Issues

A full pull request is not required.

- **New candidate finding:** open the "Submit a finding" issue form.
- **Structured PaperCVE audit (English JSON):** open the "PaperCVE Audit Finding" issue form (`[audit] ` prefix) following [`.agents/skills/papercve/SKILL.md`](.agents/skills/papercve/SKILL.md) and [`.agents/skills/papercve/references/records.md`](.agents/skills/papercve/references/records.md). Use `/verify` comments for replications/refutations/fixes. Maintainers record decisions via `/review accept|resolve|withdraw|reopen KEY [ID]` and archive reviewed records under [`findings/`](findings/README.md).
- **Independent replication ("I ran it too"):** open the "Log a replication" issue form, or add a structured JSON file under `replications/` with `python3 scripts/log_replication.py --case "<folder>" --verifier "@you" --run` (see [replications/README.md](replications/README.md)).
- **Dispute, correction, or update** (failed reproduction, upstream fix, methodological caveat, prior art): open the "Dispute or update an entry" issue form.

Non-PaperCVE bilingual Issues (`[Finding]`, `[Replication]`, `[Update]`) and standard case-folder PRs continue to run through `auto-review.yml`; PaperCVE `[audit]` Issues, `/verify`/`/review` comments, and `findings/<N>.json` archive PRs are handled by `papercve-intake.yml`. Use `scripts/papercve_bridge.py` to convert between `case.json` manifests and PaperCVE records or audit pinned upstream sources (`mekiki` / GitHub / PyPI / Hugging Face / arXiv).

### Protected Branches & Required Checks

`main` is protected by a repository ruleset requiring pull requests, maintainer review, and passing CI checks (`Verify`, `Formal Verify`, `PaperCVE Evidence Rules`, `Automated PR Review`, and `papercve/archive-check`). The `records` evidence-mirror branch blocks deletion and force pushes.

Reports that an entry is wrong are as useful as new findings. Security vulnerabilities follow [SECURITY.md](SECURITY.md) instead.

## 日本語クイックスタート

1. `templates/case-template/` を、論文名または演算名を付けた新しい最上位フォルダへコピーする。
2. `README.md`、`case.json`、`reproduce.py`、`expected.txt`、`verification.svg` を埋める。`empirical-only` では形式化が範囲外の理由を説明し、`lean4-verified` ではこのケース専用の証明を `formal_lean` に指定する。テンプレート内の一覧へのリンクは `../../` から `../` に直す。
3. 出典はarXivの版と式番号、40桁のコミットSHA、正確なパッケージ版のいずれかで固定する。条件をそろえた対照、実測値に基づく画像（`verification.svg` 等）、データ整合性チェック（別データ・別日・別条件での不自然な数値一致、重複、ハッシュ、ラベル矛盾等の確認）、主張しない範囲を明記する。
4. ルートの `README.md` と `README.en.md` の両方に項目を追加する。
5. `python3 scripts/validate.py --write-catalog && python3 scripts/audit_claims.py --write-checksums && python3 scripts/update_readme.py && python3 scripts/validate.py --check-catalog --check-visuals --audit-claims --check-readme` を実行してからプルリクエストを作る。

PDF、モデル重み、1 MBを超えるファイル、ローカルのパスはコミットしない。研究不正の指摘はせず、測定していない性能値や順位への影響は述べない。AIを使った場合は明記し、人が独立に検証する。PRにせず、Issueフォームで候補の報告や既存項目への指摘を送ってもよい。
