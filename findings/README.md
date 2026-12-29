# PaperCVE Evidence Archive

English · [日本語](README.ja.md) · [Index (EN)](../README.en.md) · [Contributing](../CONTRIBUTING.md)

Each `<issue-number>.json` preserves a **maintainer-reviewed** PaperCVE finding and its verification history. Archival records the evidence review; a finding may remain disputed or unfixed afterward.

- **Distinction from case folders:** Unlike maintainer-reviewed `findings/<issue-number>.json` archives, the top-level case folders in this repository are **AI-generated candidate leads without human review** and should be verified independently against primary sources.
- **Linking & drafting:** Link an archived finding from `case.json` via the optional `papercve` block, or scaffold a draft manifest with:
  ```sh
  python3 scripts/papercve_bridge.py import-draft --finding findings/<issue-number>.json
  ```

<details>
<summary>Maintainer Setup (One-Time Bootstrap)</summary>

1. **Create the orphan `records` branch** on GitHub so `papercve-intake.yml` can mirror recorded evidence JSON files without touching `main`:
   ```sh
   git switch --orphan records
   git commit --allow-empty -m "Initialize PaperCVE records branch"
   git push -u origin records
   git switch main
   ```
2. **Initialize the bot-owned index Issue:** Run the `PaperCVE Evidence Intake` workflow via `workflow_dispatch` with `init_index=true` (only `github-actions[bot]`-authored Issues are accepted; human-authored Issues are rejected fail-closed). Optionally pin its number in repository variable `PAPERCVE_INDEX_ISSUE`.
3. **Require `papercve/archive-check` on `main`:** `scripts/validate.py` and `scripts/papercve_bridge.py check-archives` verify schema and digest consistency offline, while `.github/workflows/papercve-intake.yml` (`pull_request_target`, allowed via a scoped repository Actions policy for that workflow path only) checks live bot receipts and Git blob SHAs and reports the required commit status `papercve/archive-check` for default-branch PRs. Require it on the default branch only so PRs targeting other branches do not wait indefinitely.

</details>

[PaperCVE skill](../.agents/skills/papercve/SKILL.md) · [Record formats](../.agents/skills/papercve/references/records.md)
