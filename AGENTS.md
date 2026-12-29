# AGENTS.md

Instructions for AI coding agents and automated verification tools working on `Human-Slop-Papers`.

## Repository Purpose

This repository collects minimal, self-contained, reproducible counterexamples for equations in AI papers, reference implementations, numerical kernels, and evaluation harnesses.

- Machine-readable catalog: [`catalog.json`](catalog.json)
- LLM discovery index: [`llms.txt`](llms.txt)
- Case manifest schema: [`schema/case.schema.json`](schema/case.schema.json)
- Human contribution guide: [`CONTRIBUTING.md`](CONTRIBUTING.md)
- PaperCVE portable audit skill: [`.agents/skills/papercve/SKILL.md`](.agents/skills/papercve/SKILL.md)
- PaperCVE reviewed archive: [`findings/README.md`](findings/README.md)

## Quick Commands

Run from the repository root (Python 3.10+ stdlib only unless `--run-torch` is passed):

```sh
# 1. Scaffold a new case folder (avoids broken relative links)
python3 scripts/new_case.py \
  --title "Paper or Operator Title" \
  --category math \
  --source-url "https://arxiv.org/abs/0000.00000" \
  --pinned-ref "arXiv:0000.00000v1" \
  --status mathematical-property \
  --kind stdlib

# 2. Format case READMEs and regenerate catalog.json, llms.txt, and auto-generated README dropdowns/tables
python3 scripts/format_docs.py
python3 scripts/validate.py --write-catalog
python3 scripts/audit_claims.py --write-checksums
python3 scripts/update_readme.py

# 3. Validate the whole repository (CI default)
python3 scripts/format_docs.py --check
python3 scripts/validate.py --check-catalog --check-visuals --audit-claims --check-readme
python3 -m unittest discover -s tests -v

# 4. Validate a single case (add --run-torch for PyTorch CPU cases)
python3 scripts/validate.py --case "Layer Normalization" --run-torch

# 5. Record an independent replication log under replications/
python3 scripts/log_replication.py --case "Layer Normalization" --verifier "@handle" --outcome reproduced --run

# 6. Run the automated PR reviewer locally before opening a PR
python3 scripts/auto_review.py pr --base origin/main --head HEAD --fail-on-block

# 7. PaperCVE structured audit helpers (coexistence mode)
python3 .agents/skills/papercve/scripts/record.py check report.json -R King-of-Jimoto/Human-Slop-Papers
python3 scripts/papercve_bridge.py export --case "Layer Normalization" --allow-draft
python3 scripts/papercve_bridge.py check-archives
python3 scripts/papercve_bridge.py check-upstream --case "Layer Normalization"
```

## PaperCVE Audit Protocol (Coexistence Mode)

Structured PaperCVE submissions coexist with case folders and bilingual Issue forms:

- Follow [`.agents/skills/papercve/SKILL.md`](.agents/skills/papercve/SKILL.md) and [`.agents/skills/papercve/references/records.md`](.agents/skills/papercve/references/records.md) for `[audit]` Issues, `/verify` comments, and `findings/<N>.json` archive PRs (English-only prose validated by `scripts/intake.py` and `pycld2`).
- Agents must never issue `/review` maintainer commands, set outcome labels, or merge/close Issues automatically.
- Link a reviewed `findings/<N>.json` archive to a full case folder via the optional `papercve` block in `case.json` (`id`, `issue`, `revision`, `finding_file`), or scaffold a draft with `scripts/papercve_bridge.py import-draft`.

## Mandatory Rules for Agent Submissions

1. **Pin every reference.** Use an arXiv ID + version/section, a 40-character GitHub commit SHA, or an exact package version. Never link to moving branches (`main`/`master`).
2. **Include an explicit `verdict`, matched control, numeric output, visual artifact, and data-integrity check.** Every case must declare `verdict.{result, formal_status, false_statement, corrected_statement}` and `evidence.{visual, numeric_check, control, data_integrity}` in `case.json` and embed `verification.svg` (or `<=1 MB` raster image) in `README.md`. Use `empirical-only` for empirical or kernel findings and explain why formalization is out of scope. For `lean4-verified`, set `verdict.formal_lean` to a proof unique to the case. Submitted proofs must pass the relevant Lean, Rocq, and Z3 checks. Logic-only or premise-only critiques are rejected.
3. **Never fabricate or overclaim.** Separate verified counterexamples from unmeasured real-world incidence, benchmark rankings, or misconduct claims.
4. **Respect artifact and privacy gates.** Never commit PDFs, model weights, archives, files over 1 MB, unsafe SVGs, `.pyc` files, local filesystem paths (`/home/...`, `/Users/...`), secrets, or internal chat/session IDs.
5. **Update all indexes.** Run `python3 scripts/format_docs.py`, `python3 scripts/validate.py --write-catalog`, and `python3 scripts/update_readme.py` to keep `README.md`, `README.en.md` (including known-item dropdowns), per-case metadata cards/details, `catalog.json`, and `llms.txt` in sync.
6. **Disclose AI assistance.** State clearly in the PR or Issue that AI tools assisted and confirm a human reviewed the pinned source and executed the reproducer.
