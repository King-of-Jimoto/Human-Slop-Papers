# PaperCVE Evidence Archive

English · [日本語](README.ja.md)

Each `<issue-number>.json` preserves a maintainer-reviewed PaperCVE finding and its verification history. Inclusion records a review of the evidence; a claim can remain disputed or unfixed after archival.

Archived findings can also be linked from top-level case folders via the optional `papercve` block in `case.json` or converted to a draft manifest using `python3 scripts/papercve_bridge.py import-draft --finding findings/<issue-number>.json`. Note that unlike maintainer-reviewed `findings/<issue-number>.json` archives, the top-level case folders in this repository are AI-generated candidate leads without human review and should be verified independently against primary sources.

## Maintainer Setup (One-Time Bootstrap)

1. **Create the orphan `records` branch** on GitHub so `papercve-intake.yml` can mirror recorded evidence JSON files without touching `main`:
   ```sh
   git switch --orphan records
   git commit --allow-empty -m "Initialize PaperCVE records branch"
   git push -u origin records
   git switch main
   ```
2. **Initialize the bot-owned index Issue:** run the `PaperCVE Evidence Intake` workflow via `workflow_dispatch` with `init_index=true` (the index Issue must be authored by `github-actions[bot]`; human-authored Issues are rejected fail-closed). Optionally pin its number in repository variable `PAPERCVE_INDEX_ISSUE`.
3. **Require the live receipt check in default-branch protection (`main`):** `scripts/validate.py` and `scripts/papercve_bridge.py check-archives` verify archive schema and internal digest consistency offline, while `.github/workflows/papercve-intake.yml` (`pull_request_target`, allowed via a scoped repository Actions policy for that workflow path only) verifies `findings/<N>.json` archives against live GitHub bot receipts and Git blob SHAs and reports the required commit status `papercve/archive-check` to the PR head SHA for PRs targeting the default branch. Require `papercve/archive-check` on the default branch only so PRs targeting other branches do not wait indefinitely.

[Contributing](../CONTRIBUTING.md) · [PaperCVE skill](../.agents/skills/papercve/SKILL.md) · [Record formats](../.agents/skills/papercve/references/records.md)
