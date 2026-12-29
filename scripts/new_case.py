#!/usr/bin/env python3
"""Scaffold a draft case with evidence fields for the contributor to complete."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

VALID_CATEGORIES = ("math", "implementation", "numerics", "benchmark")
VALID_STATUSES = (
    "unreported",
    "upstream-reported",
    "upstream-fixed",
    "mathematical-property",
    "known-limitation",
)
VALID_KINDS = ("stdlib", "torch-cpu", "external-data")


def folder_name_for_title(title: str) -> str:
    """Convert a paper or operator title into a cross-platform folder name."""
    return title.strip().replace(":", "：").replace("?", "？").replace("/", "／")


def build_readme(title: str, source_url: str, summary: str, kind: str) -> str:
    run_hint = (
        "`python3 reproduce.py`"
        if kind in {"stdlib", "torch-cpu"}
        else "See prerequisites below before running the script."
    )
    return (
        f"# {title}\n\n"
        "> [!WARNING]\n"
        "> **AI-generated / not human-reviewed (not a definitive claim):** Treat this write-up, interpretation, and reproducer as a candidate lead to verify against the primary source.\n\n"
        f"**{summary}**\n\n"
        f"[Source reference]({source_url}) · [Index (EN)](../README.en.md) · [Index (JA)](../README.md)\n\n"
        "<!-- AUTO-CASE-META:START -->\n"
        "<!-- Run `python3 scripts/update_readme.py` after completing case.json. -->\n"
        "<!-- AUTO-CASE-META:END -->\n\n"
        "## Claim / Expected Property\n\n"
        "State the exact equation, algorithm step, or API invariant from the pinned reference.\n\n"
        "## Minimal Counterexample\n\n"
        "Describe the minimal input and the exact discrepancy observed.\n\n"
        "## Matched Control\n\n"
        "Describe the control condition (e.g. exact arithmetic, FP64 reference, or fixed code).\n\n"
        "![Verification plot](verification.svg)\n\n"
        "## Scope and Limitations\n\n"
        "State clearly what this check does **not** claim (e.g. production incidence, published rankings, or author intent).\n\n"
        "## Verification Artifacts\n\n"
        f"[case.json](case.json) · [reproduce.py](reproduce.py) · [expected.txt](expected.txt) · [verification.svg](verification.svg)\n\n"
        f"Run {run_hint}\n\n"
        "<!-- AUTO-CASE-DETAILS:START -->\n"
        "<!-- Run `python3 scripts/update_readme.py` after completing case.json. -->\n"
        "<!-- AUTO-CASE-DETAILS:END -->\n"
    )


def build_manifest(
    title: str,
    category: str,
    source_url: str,
    pinned_ref: str,
    status: str,
    kind: str,
    upstream_links: list[str],
) -> dict:
    repro: dict = {"kind": kind}
    if kind in {"stdlib", "torch-cpu"}:
        repro.update(
            {
                "command": ["python3", "reproduce.py"],
                "expected_file": "expected.txt",
                "deterministic": kind == "stdlib",
                "timeout_sec": 30 if kind == "stdlib" else 60,
            }
        )
    else:
        repro["notes"] = "Document pinned external data/model prerequisites in README.md."
    return {
        "title": title,
        "category": category,
        "source_url": source_url,
        "pinned_ref": pinned_ref,
        "status": status,
        "upstream_links": upstream_links,
        "repro": repro,
        "evidence": {
            "visual": "verification.svg",
            "numeric_check": "Replace with exact measured discrepancy vs expected/reference value.",
            "control": "Replace with matched control condition isolating the cause.",
            "data_integrity": "Replace with duplicate/hash/cross-split or exact arithmetic integrity check.",
        },
        "verdict": {
            "result": "counterexample-proven",
            "formal_status": "empirical-only",
            "false_statement": "Replace with the exact claim or implicit invariant refuted.",
            "corrected_statement": "Replace with the positive theorem holding under explicit assumptions.",
            "formal_z3": False,
        },
    }


def scaffold_case(
    root: Path,
    title: str,
    category: str,
    source_url: str,
    pinned_ref: str,
    status: str,
    kind: str,
    summary: str,
    upstream_links: list[str],
) -> Path:
    """Create a new case folder populated with README.md, case.json, and repro stub."""
    if not source_url.startswith("https://"):
        raise ValueError("source_url must start with https://")
    if any(not u.startswith("https://") for u in upstream_links):
        raise ValueError("every upstream link must start with https://")

    folder = folder_name_for_title(title)
    if not folder or folder in {".", ".."}:
        raise ValueError(f"invalid folder name derived from title: {title!r}")

    case_dir = root / folder
    if case_dir.exists():
        raise FileExistsError(f"case folder already exists: {case_dir}")

    case_dir.mkdir(parents=True)
    (case_dir / "README.md").write_text(
        build_readme(title, source_url, summary, kind), encoding="utf-8"
    )
    (case_dir / "case.json").write_text(
        json.dumps(
            build_manifest(title, category, source_url, pinned_ref, status, kind, upstream_links),
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    (case_dir / "reproduce.py").write_text(
        '"""Minimal counterexample and matched control."""\n\n'
        "def main() -> None:\n"
        "    # Replace with the counterexample and matched control assertion.\n"
        "    assert 1 + 1 == 2\n"
        '    print("ok")\n\n'
        'if __name__ == "__main__":\n'
        "    main()\n",
        encoding="utf-8",
    )
    (case_dir / "expected.txt").write_text("ok\n", encoding="utf-8")
    (case_dir / "verification.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="640" height="240" viewBox="0 0 640 240">'
        '<rect width="640" height="240" fill="#ffffff" rx="8"/>'
        f'<text x="24" y="36" font-family="ui-sans-serif, sans-serif" font-size="14" font-weight="700" fill="#0f172a">{title[:60]}</text>'
        '<text x="24" y="60" font-family="ui-sans-serif, sans-serif" font-size="11" fill="#475569">Replace with measured observed vs control plot.</text>'
        '</svg>\n',
        encoding="utf-8",
    )
    return case_dir


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Scaffold a new Human-Slop-Papers case folder.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--title", required=True, help="Paper, operator, or benchmark title.")
    parser.add_argument("--category", required=True, choices=VALID_CATEGORIES)
    parser.add_argument("--source-url", required=True, help="Canonical https:// reference URL.")
    parser.add_argument("--pinned-ref", required=True, help="Pinned arXiv version, commit SHA, or package version.")
    parser.add_argument("--status", default="unreported", choices=VALID_STATUSES)
    parser.add_argument("--kind", default="stdlib", choices=VALID_KINDS)
    parser.add_argument("--summary", default="One-sentence summary of the candidate discrepancy or boundary condition.")
    parser.add_argument("--upstream-link", action="append", default=[], dest="upstream_links")
    args = parser.parse_args(argv)

    try:
        case_dir = scaffold_case(
            root=args.root.resolve(),
            title=args.title,
            category=args.category,
            source_url=args.source_url,
            pinned_ref=args.pinned_ref,
            status=args.status,
            kind=args.kind,
            summary=args.summary,
            upstream_links=args.upstream_links,
        )
    except (ValueError, FileExistsError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(f"Created {case_dir.name}/")
    print("Next steps:")
    print("  1. Complete case.json, README.md, reproduce.py, expected.txt, and verification.svg.")
    print("  2. Run: python3 scripts/format_docs.py && python3 scripts/validate.py --write-catalog && python3 scripts/audit_claims.py --write-checksums")
    print("  3. Run: python3 scripts/update_readme.py && python3 scripts/validate.py --check-catalog --check-visuals --audit-claims --check-readme")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
