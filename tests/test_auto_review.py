"""Unit tests for scripts/auto_review.py."""

from __future__ import annotations

import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import auto_review  # noqa: E402
import validate  # noqa: E402

PR_BODY = """## Verdict
- Result: counterexample-proven

## Checklist
- [x] verdict
- [x] numeric
- [x] control
- [x] visual
- [x] integrity
"""

CASE = "Sample Case"
CHANGED = [f"{CASE}/{n}" for n in ("case.json", "README.md", "reproduce.py", "verification.svg")]
CHANGED.append("formal/lean/Sample.lean")


def write_repo(root: Path) -> Path:
    """Creates a minimal repository that satisfies every PR check."""
    for name in ("README.md", "README.en.md"):
        (root / name).write_text("# Index\n\n- [Sample Case](Sample%20Case/)\n", encoding="utf-8")
    case = root / CASE
    case.mkdir()
    (case / "README.md").write_text(
        "# Sample Case\n\n**Counterexample summary.**\n\n"
        "[Source](https://arxiv.org/abs/2401.12345) · [Index](../README.md)\n\n"
        "![Verification plot](verification.svg)\n\nMatched control and explicit scope.\n",
        encoding="utf-8",
    )
    (case / "reproduce.py").write_text("assert 2 * 3 == 6\nprint('ok')\n", encoding="utf-8")
    (case / "expected.txt").write_text("ok\n", encoding="utf-8")
    (case / "verification.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="40"></svg>\n', encoding="utf-8"
    )
    manifest = {
        "title": CASE,
        "category": "math",
        "source_url": "https://arxiv.org/abs/2401.12345",
        "pinned_ref": "arXiv:2401.12345v1",
        "status": "mathematical-property",
        "repro": {
            "kind": "stdlib",
            "command": ["python3", "reproduce.py"],
            "expected_file": "expected.txt",
            "deterministic": True,
            "timeout_sec": 15,
        },
        "evidence": {
            "visual": "verification.svg",
            "numeric_check": "Measured value 6 matches the exact expected value.",
            "control": "Matched control verifies the baseline invariant.",
            "data_integrity": "Non-empty output and no duplicate inputs.",
        },
        "verdict": {
            "result": "counterexample-proven",
            "formal_status": "lean4-verified",
            "false_statement": "Sample false statement refuted by a witness.",
            "corrected_statement": "Sample corrected theorem under explicit assumptions.",
            "formal_lean": "formal/lean/Sample.lean",
        },
    }
    (case / "case.json").write_text(json.dumps(manifest), encoding="utf-8")
    (root / "formal" / "lean").mkdir(parents=True)
    (root / "formal" / "lean" / "Sample.lean").write_text(
        "/- no sorry here -/\ntheorem ok : True := trivial -- axiom free\n", encoding="utf-8"
    )
    validate.write_catalog_files(root, validate.iter_case_dirs(root))
    return case


class PullRequestTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "repo"
        self.root.mkdir()
        self.case = write_repo(self.root)
        self.listing = Path(tmp.name) / "changed.txt"
        self.listing.write_text("\n".join(CHANGED) + "\n", encoding="utf-8")

    def review(self, body: str | None = PR_BODY) -> dict:
        return auto_review.review_pr(self.root, changed_list=self.listing, body=body)

    def blocks(self, result: dict) -> set[tuple[str, str]]:
        return {(f["check"], f["scope"]) for f in result["findings"] if f["severity"] == "block"}

    def edit(self, rel: str, old: str, new: str) -> None:
        path = self.root / rel
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new), encoding="utf-8")

    def test_valid_pr_is_approve_candidate(self) -> None:
        result = self.review()
        self.assertEqual(self.blocks(result), set())
        self.assertEqual(result["verdict"], "APPROVE_CANDIDATE")
        self.assertEqual(result["touched_cases"], [CASE])
        self.assertEqual(result["warning_count"], 0)
        self.assertTrue(result["markdown"].startswith(auto_review.REVIEW_MARKER))

    def test_slop_pr_reports_every_block(self) -> None:
        self.edit(f"{CASE}/README.md", "Matched control and explicit scope.",
                  "Replace with details. https://github.com/o/r/blob/main/x.py\n/home/alice/work/x")
        self.edit("formal/lean/Sample.lean", ":= trivial", ":= by sorry")
        body = "<!-- counterexample-proven -->\n- Result: <!-- impl-mismatch-proven -->\n"
        result = self.review(body)
        self.assertEqual(result["verdict"], "CHANGES_REQUESTED")
        blocks = self.blocks(result)
        for expected in (
            ("placeholder", f"{CASE}/README.md"),
            ("unpinned-url", f"{CASE}/README.md"),
            ("pr-verdict", "PR body"),
            ("privacy-leak", f"{CASE}/README.md"),
            ("formal-static", "formal/lean/Sample.lean"),
        ):
            self.assertIn(expected, blocks)
        self.assertIn("pr-checklist", {f["check"] for f in result["findings"] if f["severity"] == "warn"})
        self.assertNotIn("alice", json.dumps(result))

    def test_own_repo_branch_link_is_allowed(self) -> None:
        self.edit(f"{CASE}/README.md", "explicit scope.",
                  "explicit scope. https://github.com/King-of-Jimoto/Human-Slop-Papers/blob/main/README.md")
        self.assertEqual(self.review()["verdict"], "APPROVE_CANDIDATE")

    def test_vague_ref_vacuous_repro_and_rocq_admitted(self) -> None:
        self.edit(f"{CASE}/case.json", "arXiv:2401.12345v1", "latest")
        (self.root / "formal" / "rocq").mkdir()
        (self.root / "formal" / "rocq" / "S.v").write_text("(* Axiom *)\nProof. Admitted.\n", encoding="utf-8")
        self.listing.write_text("\n".join([*CHANGED, "formal/rocq/S.v"]), encoding="utf-8")
        checks = {check for check, _ in self.blocks(self.review())}
        self.assertLessEqual({"pinned-ref", "formal-static"}, checks)

    def test_vacuous_repro_warns_with_baseline_and_blocks_without(self) -> None:
        (self.case / "reproduce.py").write_text("# assert nothing\nprint('ok')\n", encoding="utf-8")
        warned = {f["check"] for f in self.review()["findings"] if f["severity"] == "warn"}
        self.assertIn("reproducer-rigor", warned)
        self.edit(f"{CASE}/case.json", '"expected_file": "expected.txt", ', "")
        self.assertIn(("reproducer-rigor", f"{CASE}/reproduce.py"), self.blocks(self.review()))

    def test_long_markdown_is_truncated_for_github(self) -> None:
        findings = auto_review.Findings()
        for i in range(400):
            findings.add("pass", f"scope{i}", "check", "x" * 600)
        markdown = auto_review.render_markdown("t", "APPROVE_CANDIDATE", findings, "snippet")
        self.assertLessEqual(len(markdown), 65536)
        self.assertTrue(markdown.endswith("snippet\n"))

    def test_stale_catalog_has_fix_command(self) -> None:
        (self.root / "catalog.json").write_text("{}\n", encoding="utf-8")
        fixes = [f["fix"] for f in self.review()["findings"] if f["check"] == "catalog-sync"]
        self.assertEqual(fixes, ["python3 scripts/validate.py --write-catalog"])

    def test_git_quoted_non_ascii_path_is_decoded(self) -> None:
        quoted = '"' + "".join(f"\\{b:03o}" for b in "ケース".encode()) + '/case.json"'
        self.assertEqual(auto_review.unquote_git_path(quoted), "ケース/case.json")

    def test_git_diff_between_refs_and_fail_on_block(self) -> None:
        def git(*args: str) -> None:
            subprocess.run(
                ["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@example.com",
                 "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", *args],
                check=True, capture_output=True,
            )

        git("init", "-q")
        git("add", "-A")
        git("commit", "-qm", "base")
        self.edit(f"{CASE}/README.md", "explicit scope.", "explicit scope. TODO")
        git("commit", "-qam", "head")
        out = self.root.parent / "out.json"
        argv = ["pr", "--root", str(self.root), "--base", "HEAD~1", "--json-out", str(out)]
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(auto_review.main(argv), 0)
            self.assertEqual(auto_review.main([*argv, "--fail-on-block"]), 1)
        self.assertEqual(json.loads(out.read_text(encoding="utf-8"))["touched_cases"], [CASE])

    def test_bad_ref_blocks(self) -> None:
        result = auto_review.review_pr(self.root, base="no-such-ref")
        self.assertIn(("changed-files", "repository"), self.blocks(result))


def form(fields: dict[str, str]) -> str:
    return "\n\n".join(f"### {k}\n\n{v}" for k, v in fields.items()) + "\n"


FINDING = {
    auto_review.H_VERDICT: "counterexample-proven (False — explicit counterexample proven)",
    auto_review.H_CATEGORY: "math",
    auto_review.H_REFERENCE: "https://arxiv.org/abs/2401.12345v2 Eq. 3",
    auto_review.H_CLAIM: "Claim: f(x) is monotone. Corrected: monotone only for x > 0.",
    auto_review.H_FORMAL: "```text\nn/a: kernel-only floating point behaviour, no model\n```",
    auto_review.H_REPRODUCER: "```python\n### comment\ndef f(x): return x * x\nassert f(-2) > f(-1)\n```",
    auto_review.H_CONTROL: "Same inputs restricted to x > 0 are monotone.",
    auto_review.H_OUTPUT: "```text\nobserved f(-2)=4 control f(1)=1\n```",
    auto_review.H_VISUAL: "![plot](https://github.com/user-attachments/assets/abc)",
    auto_review.H_INTEGRITY: "Inputs are distinct; 0 duplicate rows.",
}

REPLICATION = {
    auto_review.H_CASE: "Sample Case",
    auto_review.H_OUTCOME: "not-reproduced (再現しなかった / 環境・バージョン差)",
    auto_review.H_REP_ENV: "OS: Linux\nPython: 3.12",
    auto_review.H_COMMAND: "python3 reproduce.py; echo 'x'",
    auto_review.H_OBSERVED: "```text\nobserved value 6\n```",
}

DISPUTE = {
    auto_review.H_ENTRY: "Sample Case",
    auto_review.H_UPDATE_TYPE: "Reproduction failure",
    auto_review.H_PROPOSED: "No verdict change",
    auto_review.H_DETAILS: "Observed 5 vs control 6 at commit abc.",
    auto_review.H_DISPUTE_VISUAL: "SHA-256 of both inputs differ.",
    auto_review.H_DISPUTE_ENV: "Linux, Python 3.12",
}


class IssueTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        write_repo(self.root)

    def review(self, title: str, fields: dict[str, str], labels: list[str] | None = None) -> dict:
        return auto_review.review_issue(self.root, title, form(fields), labels or [])

    def checks(self, result: dict, severity: str = "block") -> set[str]:
        return {f["check"] for f in result["findings"] if f["severity"] == severity}

    def test_valid_finding_passes(self) -> None:
        result = self.review("[Finding] f is not monotone", FINDING)
        self.assertEqual(self.checks(result), set())
        self.assertEqual(result["issue_type"], "finding")
        self.assertEqual(result["verdict"], "TRIAGE_PASSED")
        self.assertIn("review:auto-passed", result["add_labels"])
        self.assertIn("category:math", result["add_labels"])
        self.assertEqual(result["remove_labels"], ["status:needs-evidence"])

    def test_slop_finding_needs_evidence(self) -> None:
        slop = dict(FINDING)
        slop.update({
            auto_review.H_REFERENCE: "https://github.com/o/r/blob/main/a.py",
            auto_review.H_OUTPUT: "The logic is clearly wrong in /home/alice/repo/a.py",
            auto_review.H_VISUAL: "_No response_",
            auto_review.H_CONTROL: "n/a",
            auto_review.H_FORMAL: "n/a",
        })
        result = self.review("[Finding] slop", slop)
        self.assertEqual(result["verdict"], "NEEDS_EVIDENCE")
        self.assertLessEqual(
            {"pinned-reference", "numeric-output", "visual-evidence", "control", "formal", "privacy-leak"},
            self.checks(result),
        )
        self.assertIn("status:needs-evidence", result["add_labels"])
        self.assertIn("review:auto-passed", result["remove_labels"])
        self.assertNotIn("alice", json.dumps(result))

    def test_hypothesis_only_is_not_auto_passed(self) -> None:
        result = self.review("[Finding] idea", {**FINDING, auto_review.H_VERDICT: "hypothesis-only (Unverified)"})
        self.assertIn("status:needs-repro", result["add_labels"])
        self.assertNotIn("review:auto-passed", result["add_labels"])

    def test_replication_of_real_case_has_quoted_snippet(self) -> None:
        result = self.review("[Replication] x", REPLICATION)
        self.assertEqual(result["verdict"], "TRIAGE_PASSED")
        self.assertIn("python3 scripts/log_replication.py", result["markdown"])
        self.assertIn("--case 'Sample Case'", result["markdown"])
        self.assertIn("""--command 'python3 reproduce.py; echo '"'"'x'"'"''""", result["markdown"])
        self.assertIn("--differs-baseline", result["markdown"])

    def test_replication_of_unknown_case_blocks_with_suggestion(self) -> None:
        result = self.review("[Replication] x", {**REPLICATION, auto_review.H_CASE: "Sampel Case"})
        self.assertEqual(result["verdict"], "NEEDS_EVIDENCE")
        message = next(f["message"] for f in result["findings"] if f["check"] == "target-case")
        self.assertIn("Sample Case", message)

    def test_dispute_normal(self) -> None:
        result = self.review("[Update] x", DISPUTE)
        self.assertEqual(result["issue_type"], "dispute")
        self.assertEqual(result["verdict"], "TRIAGE_PASSED")
        self.assertEqual(result["warning_count"], 0)

    def test_dispute_na_visual_only_for_prior_art(self) -> None:
        fields = {**DISPUTE, auto_review.H_DISPUTE_VISUAL: "n/a"}
        self.assertIn("visual-integrity", self.checks(self.review("[Update] x", fields)))
        fields[auto_review.H_UPDATE_TYPE] = "Prior art link"
        self.assertEqual(self.review("[Update] x", fields)["verdict"], "TRIAGE_PASSED")

    def test_detects_type_from_headings_and_generic_fallback(self) -> None:
        self.assertEqual(self.review("untitled", DISPUTE)["issue_type"], "dispute")
        result = auto_review.review_issue(self.root, "help", "free text", [])
        self.assertEqual(result["issue_type"], "generic")
        self.assertIn("template", self.checks(result, "warn"))
        self.assertEqual(result["add_labels"], [])

    def test_cli_accepts_dash_prefixed_titles_via_equals_syntax(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            body_file = Path(tmp) / "body.md"
            json_out = Path(tmp) / "out.json"
            body_file.write_text("free text\n", encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                rc = auto_review.main([
                    "issue",
                    f"--root={self.root}",
                    "--title=--help --root=/nonexistent",
                    f"--body-file={body_file}",
                    "--labels=--bad",
                    f"--json-out={json_out}",
                ])
            self.assertEqual(rc, 0)
            payload = json.loads(json_out.read_text(encoding="utf-8"))
            self.assertEqual(payload["issue_type"], "generic")

            changed_file = Path(tmp) / "changed.txt"
            pr_json_out = Path(tmp) / "pr_out.json"
            pr_body_file = Path(tmp) / "pr_body.md"
            changed_file.write_text("README.md\n", encoding="utf-8")
            pr_body_file.write_text(PR_BODY, encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                pr_rc = auto_review.main([
                    "pr",
                    f"--root={self.root}",
                    f"--changed-files={changed_file}",
                    "--pr-title=--help --fail-on-block",
                    f"--pr-body-file={pr_body_file}",
                    f"--json-out={pr_json_out}",
                ])
            self.assertEqual(pr_rc, 0)
            pr_payload = json.loads(pr_json_out.read_text(encoding="utf-8"))
            self.assertEqual(pr_payload["verdict"], "APPROVE_CANDIDATE")


if __name__ == "__main__":
    unittest.main()
