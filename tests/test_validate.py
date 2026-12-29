"""Unit tests for scripts/validate.py."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import audit_claims  # noqa: E402
import check_formal_axioms as formal  # noqa: E402
import format_docs  # noqa: E402
import log_replication  # noqa: E402
import new_case  # noqa: E402
import update_readme  # noqa: E402
import validate  # noqa: E402


def write_minimal_repo(root: Path) -> Path:
    """Create a valid minimal repository layout inside root."""
    (root / "README.md").write_text("# Index\n\n- [Sample Case](Sample%20Case/)\n", encoding="utf-8")
    (root / "README.en.md").write_text("# Index\n\n- [Sample Case](Sample%20Case/)\n", encoding="utf-8")
    case = root / "Sample Case"
    case.mkdir()
    (case / "README.md").write_text(
        "# Sample Case\n\n**Counterexample summary.**\n\n"
        "[Source](https://arxiv.org/abs/0000.00000) · [Index](../README.md)\n\n"
        "![Verification plot](verification.svg)\n\n"
        "Detailed explanation with matched control and explicit scope.\n",
        encoding="utf-8",
    )
    (case / "reproduce.py").write_text("assert 1 + 1 == 2\nprint('ok')\n", encoding="utf-8")
    (case / "expected.txt").write_text("ok\n", encoding="utf-8")
    (case / "verification.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="40"></svg>\n',
        encoding="utf-8",
    )
    (case / "case.json").write_text(
        json.dumps(
            {
                "title": "Sample Case",
                "category": "math",
                "source_url": "https://arxiv.org/abs/0000.00000",
                "pinned_ref": "arXiv:0000.00000v1",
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
                    "numeric_check": "Measured value matches exact expected value 2.",
                    "control": "Matched control condition verifies baseline invariant.",
                    "data_integrity": "Verified non-empty output and no duplicate inputs.",
                },
                "verdict": {
                    "result": "counterexample-proven",
                    "formal_status": "lean4-verified",
                    "false_statement": "Sample false statement refuted by explicit witness.",
                    "corrected_statement": "Sample corrected theorem holding under explicit assumptions.",
                    "formal_lean": "formal/lean/Sample.lean",
                    "formal_z3": False,
                },
            }
        ),
        encoding="utf-8",
    )
    (root / "formal" / "lean").mkdir(parents=True, exist_ok=True)
    (root / "formal" / "lean" / "Sample.lean").write_text("theorem ok : True := trivial\n", encoding="utf-8")
    return case


class ValidateTests(unittest.TestCase):
    def test_valid_minimal_repo_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_minimal_repo(root)
            report = validate.run_validation(root)
            self.assertEqual(report.errors, [])

    def test_detects_broken_markdown_link(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case = write_minimal_repo(root)
            (case / "README.md").write_text(
                "# Sample Case\n\n[Source](https://arxiv.org/abs/0000.00000) · [Missing](nope.py)\n",
                encoding="utf-8",
            )
            report = validate.run_validation(root)
            self.assertTrue(any("markdown-links" in e for e in report.errors))

    def test_detects_unindexed_case(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_minimal_repo(root)
            extra = root / "Unlisted Case"
            extra.mkdir()
            (extra / "README.md").write_text(
                "# Unlisted Case\n\n[Source](https://arxiv.org/abs/0000.00001) body text here.\n",
                encoding="utf-8",
            )
            report = validate.run_validation(root)
            self.assertTrue(any("index-coverage:README.md" in e for e in report.errors))

    def test_detects_leaked_local_path_and_forbidden_binary(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case = write_minimal_repo(root)
            (case / "notes.txt").write_text("loaded from /home/alice/secret.pt\n", encoding="utf-8")
            (case / "paper.pdf").write_bytes(b"%PDF-1.4")
            report = validate.run_validation(root)
            hygiene_errors = [e for e in report.errors if e.startswith("artifact-hygiene:")]
            self.assertEqual(len(hygiene_errors), 1)
            self.assertIn("leaked local path", hygiene_errors[0])
            self.assertIn("forbidden binary/archive extension", hygiene_errors[0])

    def test_detects_repro_output_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case = write_minimal_repo(root)
            (case / "expected.txt").write_text("different\n", encoding="utf-8")
            report = validate.run_validation(root)
            self.assertTrue(any("output mismatch" in e for e in report.errors))

    def test_single_case_mode_runs_isolated(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_minimal_repo(root)
            report = validate.run_validation(root, only_case="Sample Case")
            self.assertEqual(report.errors, [])

    def test_template_manifest_passes(self) -> None:
        template_dir = REPO_ROOT / "templates" / "case-template"
        data, errors = validate.validate_case_manifest(template_dir / "case.json")
        self.assertEqual(errors, [])
        self.assertIsNotNone(data)
        self.assertEqual(data["verdict"]["formal_status"], "empirical-only")
        self.assertNotIn("formal_lean", data["verdict"])
        status, details = validate.run_repro_command(
            case_dir=template_dir,
            command=data["repro"]["command"],
            expected_file=data["repro"]["expected_file"],
            output_file=None,
            deterministic=True,
            timeout_sec=30,
            strict_diff=True,
        )
        self.assertEqual(status, "pass", details)

    def test_catches_repro_timeout(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case = write_minimal_repo(root)
            (case / "reproduce.py").write_text("import time; time.sleep(5)\n", encoding="utf-8")
            status, details = validate.run_repro_command(
                case_dir=case,
                command=["python3", "reproduce.py"],
                expected_file="expected.txt",
                output_file=None,
                deterministic=True,
                timeout_sec=1,
                strict_diff=True,
            )
            self.assertEqual(status, "fail")
            self.assertIn("timed out", details)

    def test_rejects_unknown_repro_field_and_bad_types(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case = write_minimal_repo(root)
            manifest = json.loads((case / "case.json").read_text(encoding="utf-8"))
            manifest["title"] = "x"
            manifest["repro"]["deterministic"] = "yes"
            manifest["repro"]["extra_field"] = 123
            (case / "case.json").write_text(json.dumps(manifest), encoding="utf-8")
            _, errors = validate.validate_case_manifest(case / "case.json")
            self.assertTrue(any("title" in e for e in errors))
            self.assertTrue(any("deterministic" in e for e in errors))
            self.assertTrue(any("unknown repro fields" in e for e in errors))

    def test_output_file_must_be_generated_not_stale_copy(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case = write_minimal_repo(root)
            # No-op script should fail if output_file == expected_file was deleted pre-run.
            (case / "reproduce.py").write_text("pass\n", encoding="utf-8")
            status, details = validate.run_repro_command(
                case_dir=case,
                command=["python3", "reproduce.py"],
                expected_file="expected.txt",
                output_file="expected.txt",
                deterministic=True,
                timeout_sec=10,
                strict_diff=True,
            )
            self.assertEqual(status, "fail")
            self.assertIn("not created", details)

    def test_empirical_scaffold_requires_completed_evidence_before_validation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_minimal_repo(root)
            rc = new_case.main(
                [
                    "--root",
                    str(root),
                    "--title",
                    "Example: New Paper?",
                    "--category",
                    "math",
                    "--source-url",
                    "https://arxiv.org/abs/2501.00001",
                    "--pinned-ref",
                    "arXiv:2501.00001v1",
                ]
            )
            self.assertEqual(rc, 0)
            folder = "Example： New Paper？"
            path = root / folder / "case.json"
            manifest, errors = validate.validate_case_manifest(path, root=root)
            self.assertEqual(manifest["verdict"]["formal_status"], "empirical-only")
            self.assertNotIn("formal_lean", manifest["verdict"])
            self.assertTrue(errors and all("placeholder" in error for error in errors))
            sample = json.loads((root / "Sample Case/case.json").read_text())
            manifest["evidence"] = sample["evidence"]
            for key in ("false_statement", "corrected_statement"):
                manifest["verdict"][key] = sample["verdict"][key]
            path.write_text(json.dumps(manifest))
            for index_name in ("README.md", "README.en.md"):
                p = root / index_name
                p.write_text(
                    p.read_text(encoding="utf-8")
                    + "- [Example](Example%EF%BC%9A%20New%20Paper%EF%BC%9F/)\n",
                    encoding="utf-8",
                )
            validate.write_catalog_files(root, validate.iter_case_dirs(root))
            report = validate.run_validation(root, check_catalog=True)
            self.assertEqual(report.errors, [])

    def test_check_catalog_detects_stale_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_minimal_repo(root)
            report = validate.run_validation(root, check_catalog=True)
            self.assertTrue(any("catalog-sync" in e for e in report.errors))

    def test_rejects_missing_evidence_and_unembedded_visual(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case = write_minimal_repo(root)
            (case / "README.md").write_text(
                "# Sample Case\n\n[Source](https://arxiv.org/abs/0000.00000) body without image.\n",
                encoding="utf-8",
            )
            manifest = json.loads((case / "case.json").read_text(encoding="utf-8"))
            manifest["evidence"]["numeric_check"] = "short"
            (case / "case.json").write_text(json.dumps(manifest), encoding="utf-8")
            _, errors = validate.validate_case_manifest(case / "case.json")
            self.assertTrue(any("README.md must embed evidence.visual" in e for e in errors))
            self.assertTrue(any("evidence.numeric_check" in e for e in errors))

    def test_detects_unsafe_svg_and_duplicate_data_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case = write_minimal_repo(root)
            (case / "verification.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>\n',
                encoding="utf-8",
            )
            (case / "a.csv").write_text("k,v\n1,2\n", encoding="utf-8")
            (case / "b.csv").write_text("k,v\n1,2\n", encoding="utf-8")
            report = validate.run_validation(root)
            self.assertTrue(any("unsafe SVG" in e for e in report.errors))
            self.assertTrue(any("duplicate data file SHA-256" in e for e in report.errors))

    def test_repro_cannot_read_expected_file_to_cheat(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case = write_minimal_repo(root)
            (case / "reproduce.py").write_text(
                "from pathlib import Path\nprint(Path('expected.txt').read_text(), end='')\n",
                encoding="utf-8",
            )
            status, details = validate.run_repro_command(
                case_dir=case,
                command=["python3", "reproduce.py"],
                expected_file="expected.txt",
                output_file=None,
                deterministic=True,
                timeout_sec=10,
                strict_diff=True,
            )
            self.assertEqual(status, "fail", details)

    def test_rejects_missing_verdict_and_bad_lean_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case = write_minimal_repo(root)
            manifest = json.loads((case / "case.json").read_text(encoding="utf-8"))
            manifest["verdict"]["formal_lean"] = "formal/lean/DoesNotExist.lean"
            (case / "case.json").write_text(json.dumps(manifest), encoding="utf-8")
            _, errors = validate.validate_case_manifest(case / "case.json", root=root)
            self.assertTrue(any("verdict.formal_lean file not found" in e for e in errors))


    def test_update_readme_sync_and_stale_detection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_minimal_repo(root)
            (root / "replications").mkdir(exist_ok=True)
            (root / "replications" / "README.md").write_text(
                "# Replications\n\n<!-- AUTO-REPLICATIONS:START -->\n<!-- AUTO-REPLICATIONS:END -->\n",
                encoding="utf-8",
            )
            for name in ("README.md", "README.en.md"):
                p = root / name
                p.write_text(
                    p.read_text(encoding="utf-8")
                    + "\n<!-- AUTO-STATS:START -->\n<!-- AUTO-STATS:END -->\n"
                    + "<!-- AUTO-CATALOG:START -->\n<!-- AUTO-CATALOG:END -->\n"
                    + "<!-- AUTO-SECTIONS:START -->\n<!-- AUTO-SECTIONS:END -->\n",
                    encoding="utf-8",
                )

            self.assertEqual(
                update_readme.sync_readmes(root, check_only=True),
                ["README.md", "README.en.md", "replications/README.md"],
            )
            self.assertEqual(update_readme.sync_readmes(root, check_only=False), [])
            self.assertEqual(update_readme.sync_readmes(root, check_only=True), [])
            # Verify generated markdown keeps index coverage valid.
            report = validate.run_validation(root)
            self.assertEqual(report.errors, [])

    def test_severity_schema_validation_and_readme_ordering(self) -> None:
        schema = json.loads((REPO_ROOT / "schema" / "case.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(set(schema["properties"]["severity"]["enum"]), validate.VALID_SEVERITIES)
        self.assertEqual(set(update_readme.SEVERITY_LEVELS), validate.VALID_SEVERITIES)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case = write_minimal_repo(root)
            manifest_path = case / "case.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

            for bad_sev in ("blocker", None, [], {}):
                manifest["severity"] = bad_sev
                manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
                _, errors = validate.validate_case_manifest(manifest_path, root=root)
                self.assertTrue(any("invalid severity" in e for e in errors), (bad_sev, errors))
                with self.assertRaisesRegex(ValueError, "invalid severity"):
                    update_readme.resolve_severity({"_folder": "Bad", "severity": bad_sev}, {})

            manifest["severity"] = "low"
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            _, errors = validate.validate_case_manifest(manifest_path, root=root)
            self.assertEqual(errors, [])

            # Add a second critical case to verify Critical sorts before Low in catalog & sections.
            crit = root / "Zeta Critical Case"
            crit.mkdir()
            for fn in ("README.md", "reproduce.py", "expected.txt", "verification.svg"):
                (crit / fn).write_text((case / fn).read_text(encoding="utf-8"), encoding="utf-8")
            crit_manifest = json.loads(json.dumps(manifest))
            crit_manifest["title"] = "Zeta Critical Case"
            crit_manifest["severity"] = "critical"
            crit_manifest["verdict"]["formal_status"] = "empirical-only"
            del crit_manifest["verdict"]["formal_lean"]
            (crit / "case.json").write_text(json.dumps(crit_manifest), encoding="utf-8")

            (root / "replications").mkdir(exist_ok=True)
            (root / "replications" / "README.md").write_text(
                "# Replications\n\n<!-- AUTO-REPLICATIONS:START -->\n<!-- AUTO-REPLICATIONS:END -->\n",
                encoding="utf-8",
            )
            for name in ("README.md", "README.en.md"):
                (root / name).write_text(
                    "# Index\n\n<!-- AUTO-STATS:START -->\n<!-- AUTO-STATS:END -->\n"
                    "<!-- AUTO-CATALOG:START -->\n<!-- AUTO-CATALOG:END -->\n"
                    "<!-- AUTO-SECTIONS:START -->\n<!-- AUTO-SECTIONS:END -->\n",
                    encoding="utf-8",
                )

            self.assertEqual(update_readme.sync_readmes(root, check_only=False), [])
            readme_en = (root / "README.en.md").read_text(encoding="utf-8")
            self.assertIn("**`Critical`**: **1**", readme_en)
            self.assertIn("`Low`: **1**", readme_en)
            self.assertLess(readme_en.index("Zeta Critical Case"), readme_en.index("Sample Case"))

            with self.assertRaisesRegex(ValueError, "invalid severity"):
                update_readme.resolve_severity({"_folder": "Bad", "severity": "p0"}, {})

    def test_llms_txt_encodes_parentheses_in_folder_names(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_minimal_repo(root)
            paren_dir = root / "Case log(0) test"
            paren_dir.mkdir()
            for fn in ("README.md", "reproduce.py", "expected.txt", "verification.svg", "case.json"):
                (paren_dir / fn).write_text((root / "Sample Case" / fn).read_text(encoding="utf-8"), encoding="utf-8")
            path = paren_dir / "case.json"
            data = json.loads(path.read_text())
            data["verdict"]["formal_status"] = "empirical-only"
            del data["verdict"]["formal_lean"]
            path.write_text(json.dumps(data))
            for idx_name in ("README.md", "README.en.md"):
                p = root / idx_name
                p.write_text(
                    p.read_text(encoding="utf-8") + "- [Case log(0)](Case%20log%280%29%20test/)\n",
                    encoding="utf-8",
                )
            validate.write_catalog_files(root, validate.iter_case_dirs(root))
            catalog_data = json.loads((root / "catalog.json").read_text(encoding="utf-8"))
            self.assertEqual(catalog_data["authorship"], "ai-generated")
            self.assertIs(catalog_data["human_reviewed"], False)
            self.assertIn("without human review", catalog_data["disclaimer"])
            llms = (root / "llms.txt").read_text(encoding="utf-8")
            self.assertIn("Not human-reviewed", llms)
            self.assertIn("candidate leads", llms)
            self.assertIn("(Case%20log%280%29%20test/README.md)", llms)
            report = validate.run_validation(root, check_catalog=True)
            self.assertEqual(report.errors, [])

    @patch.object(log_replication, "repo_commit", return_value="a" * 40)
    def test_replications_validation_and_cli(self, _commit) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_minimal_repo(root)

            rc = log_replication.main(
                [
                    "--root",
                    str(root),
                    "--case",
                    "Sample Case",
                    "--verifier",
                    "@tester",
                    "--outcome",
                    "reproduced",
                    "--command",
                    "python3 reproduce.py",
                    "--output",
                    "verified ok output 12345",
                    "--date",
                    "2026-12-29",
                ]
            )
            self.assertEqual(rc, 0)
            report = validate.run_validation(root)
            self.assertEqual(report.errors, [])

            # Unknown case name and invalid outcome must fail validation.
            bad = root / "replications" / "2026-12-29-bad.json"
            bad.write_text(
                json.dumps(
                    {
                        "case": "Nonexistent Case",
                        "date": "2026-12-29",
                        "verifier": "@bad",
                        "outcome": "maybe",
                        "environment": {"os": "Linux", "python": "3.12", "packages": "stdlib"},
                        "command": "python3 x.py",
                        "observed_output": "some observed output",
                        "matches_baseline": False,
                        "ai_assisted": False,
                    }
                ),
                encoding="utf-8",
            )
            report_bad = validate.run_validation(root)
            self.assertTrue(any("replications" in e and "unknown case folder" in e for e in report_bad.errors))
            self.assertTrue(any("replications" in e and "invalid outcome" in e for e in report_bad.errors))


class AuditTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.case = write_minimal_repo(self.root)
        self.path = self.case / "case.json"
        self.manifest = json.loads(self.path.read_text())

    def test_schema_requirements_and_runtime_agree(self):
        schema = json.loads((REPO_ROOT / "schema/case.schema.json").read_text())
        repro = schema["properties"]["repro"]
        self.assertEqual(repro["properties"]["command"]["minItems"], 1)
        self.assertNotIn("minLength", repro["properties"]["command"])
        rule = repro["allOf"][0]
        self.assertEqual(rule["then"]["required"], ["command"])
        self.assertCountEqual(rule["if"]["properties"]["kind"]["enum"], ["stdlib", "root-stdlib", "torch-cpu"])
        for kind in ("stdlib", "root-stdlib", "torch-cpu"):
            for invalid in ({"kind": kind}, {"kind": kind, "command": []}):
                self.path.write_text(json.dumps({**self.manifest, "repro": invalid}))
                _, errors = validate.validate_case_manifest(self.path, self.root)
                self.assertIn("repro.command", " ".join(errors))
        rule = schema["properties"]["verdict"]["allOf"][0]
        self.assertEqual(rule["if"]["properties"]["formal_status"]["const"], "lean4-verified")
        self.assertEqual(rule["then"]["required"], ["formal_lean"])
        del self.manifest["verdict"]["formal_lean"]
        self.path.write_text(json.dumps(self.manifest))
        _, errors = validate.validate_case_manifest(self.path, self.root)
        self.assertIn("verdict.formal_lean", " ".join(errors))
        schema = json.loads((REPO_ROOT / "schema/replication.schema.json").read_text())
        self.assertIn("repo_commit", schema["required"])
        self.assertIn("run_url", schema["properties"])
        self.assertNotIn("run_url", schema["required"])

    def test_rejects_incomplete_evidence_and_verdict(self):
        for section, field, value in (
            ("verdict", "corrected_statement", "Replace with a conclusion"),
            ("verdict", "false_statement", " Expected invariant fails empirically: x"),
            ("evidence", "numeric_check", "Please replace WITH actual observations"),
            ("evidence", "control", "Control condition isolating x"),
        ):
            with self.subTest(field=field):
                fields = {**self.manifest[section], field: value}
                self.path.write_text(json.dumps({**self.manifest, section: fields}))
                _, errors = validate.validate_case_manifest(self.path, self.root)
                self.assertTrue(any(f"{section}.{field} contains" in e for e in errors), errors)

    def test_duplicate_lean_proofs_fail_across_cases(self):
        other = shutil.copytree(self.case, self.root / "Other")
        report = validate.Report()
        validate.check_manifests(self.root, [self.path, other / "case.json"], False, False, report)
        self.assertIn("duplicate verdict.formal_lean", " ".join(report.errors))

    def test_single_root_stdlib_case_executes_and_compares(self):
        for script, baseline in (("verify.py", "expected.txt"), ("identities.py", "identities.txt")):
            with self.subTest(script=script):
                self.manifest["repro"].update(kind="root-stdlib", command=["python3", script], expected_file=baseline)
                self.path.write_text(json.dumps(self.manifest))
                (self.root / baseline).write_text("expected result\n")
                (self.root / script).write_text("print('wrong result')\n")
                report = validate.run_validation(self.root, only_case=self.case.name)
                self.assertIn(f"output mismatch vs {baseline}", " ".join(report.errors))
                (self.root / script).write_text("print('expected result')\n")
                report = validate.run_validation(self.root, only_case=self.case.name)
                self.assertEqual(report.errors, [])
                self.assertIn(f"matched {baseline}", [c.details for c in report.checks])

    def test_replication_uses_fresh_outputs_and_preserves_originals(self):
        repro = self.manifest["repro"]
        for output in ("expected.txt", "result.txt"):
            with self.subTest(output=output):
                repro["output_file"] = output
                (self.case / output).write_text("original content")
                (self.case / "expected.txt").write_text("original content")
                (self.case / "reproduce.py").write_text(
                    "from pathlib import Path\n"
                    "assert not Path('expected.txt').exists()\n"
                    f"assert not Path({output!r}).exists()\n"
                    "Path('expected.txt').write_text('changed content')\n"
                    f"Path({output!r}).write_text('changed content')\n"
                )
                observed, matches, _ = log_replication.run_case(self.root, self.case.name, self.manifest)
                self.assertEqual(observed, "changed content")
                self.assertFalse(matches)
                for path in (output, "expected.txt"):
                    self.assertEqual((self.case / path).read_text(), "original content")
                (self.case / "reproduce.py").write_text("pass\n")
                with self.assertRaisesRegex(RuntimeError, "not created"):
                    log_replication.run_case(self.root, self.case.name, self.manifest)

    def test_root_replication_and_path_confinement(self):
        self.manifest["repro"].update(kind="root-stdlib", command=["python3", "verify.py"])
        (self.root / "verify.py").write_text(
            "from pathlib import Path\nassert not Path('expected.txt').exists()\n"
            "Path('marker').touch()\nprint('original content')\n"
        )
        (self.root / "expected.txt").write_text("original content\n")
        _, matches, _ = log_replication.run_case(self.root, self.case.name, self.manifest)
        self.assertTrue(matches)
        self.assertFalse((self.root / "marker").exists())
        for filename in ("../expected.txt", str(self.root / "expected.txt")):
            self.manifest["repro"]["output_file"] = filename
            with self.assertRaises(ValueError):
                log_replication.run_case(self.root, self.case.name, self.manifest)
        self.assertEqual((self.root / "expected.txt").read_text(), "original content\n")

    def test_jsonl_keeps_whole_records(self):
        line = json.dumps({"values": [12] * 400})
        self.assertEqual(log_replication.observed_snippet(line), line)
        snippet = log_replication.observed_snippet((line + "\n") * 10)
        self.assertLessEqual(len(snippet), 8192)
        self.assertEqual(snippet.splitlines()[-1], "... [truncated]")
        self.assertEqual(set(snippet.splitlines()[:-1]), {line})
        self.assertEqual(log_replication.observed_snippet("a" * 9000), "... [truncated]")

    @patch.object(log_replication, "repo_commit", return_value="b" * 40)
    def test_manual_status_commit_url_and_no_overwrite(self, _commit):
        base = ["--root", str(self.root), "--case", self.case.name, "--verifier", "@tester",
                "--date", "2024-02-29", "--command", "python3 reproduce.py",
                "--output", "observed output", "--run-url", "https://example.org/run/1"]
        for status, flag in (("not-reproduced", []), ("partial", []), ("reproduced", []),
                             ("partial", ["--matches-baseline"]), ("reproduced", ["--differs-baseline"])):
            self.assertEqual(log_replication.main([*base, "--status", status, *flag]), 0)
        for suffix, expected in zip(("", "-2", "-3", "-4", "-5"), (False, False, True, True, False)):
            path = self.root / "replications" / f"2024-02-29-tester-sample-case{suffix}.json"
            record = json.loads(path.read_text())
            self.assertEqual(record["repo_commit"], "b" * 40)
            self.assertEqual(record["run_url"], "https://example.org/run/1")
            self.assertIs(record["matches_baseline"], expected)

    @patch.object(log_replication, "repo_commit", return_value="c" * 40)
    def test_run_compares_full_output_before_truncating(self, _commit):
        line = json.dumps({"value": "1234567890"})
        (self.case / "expected.txt").write_text((line + "\n") * 500)
        (self.case / "reproduce.py").write_text(f"for i in range(501): print({line!r})\n")
        args = ["--root", str(self.root), "--case", self.case.name, "--verifier", "@tester",
                "--run", "--status", "partial"]
        self.assertEqual(log_replication.main(args), 0)
        record = json.loads(next((self.root / "replications").glob("*.json")).read_text())
        self.assertFalse(record["matches_baseline"])
        self.assertTrue(record["observed_output"].endswith("\n... [truncated]"))
        self.assertEqual(record["command"], "python3 reproduce.py")

    def test_replication_schema_rejects_bad_fields_without_crashing(self):
        folder = self.root / "replications"
        folder.mkdir()
        good = json.loads(next((REPO_ROOT / "replications").glob("*.json")).read_text())
        good["case"] = self.case.name
        for key, value in (("case", []), ("date", "2026-02-31"), ("date", "2026-2-01"),
                           ("repo_commit", "bad"), ("run_url", "http://example.org"), ("run_url", [])):
            with self.subTest(key=key, value=value):
                (folder / "log.json").write_text(json.dumps({**good, key: value}))
                report = validate.Report()
                validate.check_replications(self.root, [self.case], report)
                self.assertIn(key, " ".join(report.errors))

    def test_evidence_includes_logs_excludes_schemas_and_refreshes_counts(self):
        for folder in ("replications", "schema"):
            (self.root / folder).mkdir()
            (self.root / folder / "sample.json").write_text("{}")
        checksums = audit_claims.compute_checksums(self.root)
        self.assertEqual(set(checksums), {"replications/sample.json", "Sample Case/expected.txt"})
        counts = update_readme.compute_counts(self.root, [], [])
        self.assertEqual(counts["checksums"], 2)
        for lang, phrase in (("ja", "全99出力ファイルの SHA-256"), ("en", "99 committed evidence SHA-256 checksums")):
            path = self.root / "README.md"
            path.write_text(phrase + self.markers("STATS", "CATALOG", "SECTIONS"))
            rendered = update_readme.render_readme(path, [], [], counts, {}, lang)
            self.assertIn(phrase.replace("99", "2"), rendered)

    @staticmethod
    def markers(*names):
        return "".join(f"\n<!-- AUTO-{name}:START -->\n<!-- AUTO-{name}:END -->\n" for name in names)

    def test_missing_readmes_and_markers_fail_before_writes(self):
        (self.root / "replications").mkdir()
        targets = {
            "README.md": ("STATS", "CATALOG", "SECTIONS"),
            "README.en.md": ("STATS", "CATALOG", "SECTIONS"),
            "replications/README.md": ("REPLICATIONS",),
        }
        for name, markers in targets.items():
            (self.root / name).write_text(self.markers(*markers))
        for name, markers in targets.items():
            path = self.root / name
            original = path.read_text()
            path.unlink()
            with self.assertRaisesRegex(ValueError, "missing README"):
                update_readme.sync_readmes(self.root, check_only=True)
            for marker in markers:
                for side in ("START", "END"):
                    with self.subTest(name=name, marker=marker, side=side):
                        path.write_text(original.replace(f"AUTO-{marker}:{side}", "removed"))
                        before = (self.root / "README.md").read_text()
                        with self.assertRaisesRegex(ValueError, marker):
                            update_readme.sync_readmes(self.root, check_only=False)
                        self.assertEqual((self.root / "README.md").read_text(), before)
            path.write_text(original)


class ProofTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.lean = self.root / "formal/lean/nested/Sample.lean"
        self.rocq = self.root / "formal/rocq/nested/Sample.v"
        for path in (self.lean, self.rocq):
            path.parent.mkdir(parents=True)
        self.runner = patch.object(formal.subprocess, "run")
        self.run = self.runner.start()
        self.addCleanup(self.runner.stop)
        self.run.return_value = subprocess.CompletedProcess([], 0, "", "")

    def test_forbidden_lean_constructs_in_nested_file(self):
        for construct in (
            "by sorry", "by admit", "by native_decide", "by decide +native", "by decide /- x -/ +native",
            "@[implemented_by unsafeFn]", '@[extern "fn"]', "set_option warn.sorry false",
            "set_option\ndebug.skipKernelTC true", "set_option debug.other true",
            "axiom", "private axiom", "@[simp] axiom", "protected axiom", "unsafe axiom",
        ):
            with self.subTest(construct=construct):
                self.lean.write_text(f"{construct} bad : True\n")
                count, errors = formal.check_lean(self.root)
                self.assertEqual(count, 1)
                self.assertIn("forbidden Lean", " ".join(errors))
        self.run.assert_not_called()

    def test_every_lean_declaration_needs_its_own_output(self):
        self.lean.write_text(
            "/- -- theorem bogus /- sorry -/ axiom bogus -/\n"
            "namespace A\n@[simp] theorem ok : True := trivial\n#print axioms ok\nend A\n"
            "namespace B\nlemma ok : True := trivial\n#print axioms ok\nend B\n"
        )
        self.run.return_value.stdout = "'A.ok' does not depend on any axioms\n" * 2
        self.assertIn("B.ok", " ".join(formal.check_lean(self.root)[1]))
        self.run.return_value.stdout += "'B.ok' depends on axioms: [propext, Classical.choice,\n Quot.sound]\n"
        self.assertEqual(formal.check_lean(self.root), (1, []))

    def test_private_theorem_requires_a_real_print_command(self):
        code = "namespace A\nprivate theorem t : True := trivial\n"
        self.run.return_value.stdout = "'_private.Sample.0.A.t' does not depend on any axioms\n"
        self.lean.write_text(code + "-- #print axioms t\nend A\n")
        self.assertTrue(formal.check_lean(self.root)[1])
        self.lean.write_text(code + "#print axioms t\nend A\n")
        self.assertEqual(formal.check_lean(self.root), (1, []))

    def test_lean_allows_only_standard_axioms(self):
        self.lean.write_text("theorem ok : True := trivial\n#print axioms ok\n")
        for axiom in ("Custom", "sorryAx", "Lean.ofReduceBool", "Lean.trustCompiler", "_native.decide.1"):
            with self.subTest(axiom=axiom):
                self.run.return_value.stdout = f"'ok' depends on axioms: [propext, {axiom}]\n"
                self.assertIn(axiom, " ".join(formal.check_lean(self.root)[1]))
        for output in ("", "'ok' depends on axioms: [propext", "'ok' does not depend on any axioms\nwarning: unused"):
            self.run.return_value.stdout = output
            self.assertTrue(formal.check_lean(self.root)[1])

    def test_forbidden_rocq_constructs_in_nested_file(self):
        for construct in (
            "Admitted.", "Axiom x : True.", "Parameters x : Prop.", "Conjecture x : True.",
            "Variable x : Prop.", "Hypothesis x : True.", "Hypotheses x : True.",
            "Unset Guard Checking.", "Unset Universe\nChecking.", "Require Coq.Logic.Classical.",
            "From Coq Require Import\nArith Logic.Classical_Prop.", "Require Export Classical.",
        ):
            with self.subTest(construct=construct):
                self.rocq.write_text(construct)
                count, errors = formal.check_rocq(self.root)
                self.assertEqual(count, 1)
                self.assertIn("forbidden Rocq", " ".join(errors))
        self.run.assert_not_called()

    def test_rocq_counts_declarations_and_rejects_assumptions(self):
        code = (
            "(* Lemma hidden (* Admitted. *) *)\n"
            "Theorem t : True. Proof. exact I. Qed.\nPrint Assumptions t.\n"
            "Lemma l : True. Proof. exact I. Qed.\nPrint Assumptions l.\n"
            "Corollary c : True. Proof. exact I. Qed.\nPrint Assumptions c.\n"
        )
        self.rocq.write_text(code)
        closed = "Closed under the global context\n"
        for output in (closed, closed * 4, closed * 3 + "Axioms:\nX : True\n"):
            self.run.return_value.stdout = output
            self.assertTrue(formal.check_rocq(self.root)[1])
        self.run.return_value.stdout = closed * 3
        self.assertEqual(formal.check_rocq(self.root), (1, []))
        self.assertEqual(self.run.call_args.args[0][-1], "nested/Sample.v")
        self.rocq.write_text(code.replace("Assumptions c", "Assumptions t"))
        self.assertTrue(formal.check_rocq(self.root)[1])


class WorkflowTests(unittest.TestCase):
    def test_contributor_docs_describe_both_formal_statuses_and_checksum_refresh(self):
        for name in ("CONTRIBUTING.md", "AGENTS.md", ".github/PULL_REQUEST_TEMPLATE.md"):
            text = (REPO_ROOT / name).read_text()
            self.assertIn("empirical-only", text)
            self.assertIn("lean4-verified", text)
        guide = (REPO_ROOT / "CONTRIBUTING.md").read_text()
        self.assertGreaterEqual(guide.count("python3 scripts/audit_claims.py --write-checksums"), 2)

    def test_formal_workflow_uses_bash_and_pinned_installer(self):
        text = (REPO_ROOT / ".github/workflows/formal-verify.yml").read_text()
        self.assertIn("defaults:\n  run:\n    shell: bash", text)
        self.assertNotIn("/master/", text)
        self.assertRegex(text, r"/elan/releases/download/v[\d.]+/")
        self.assertIn("sha256sum --check", text)
        self.assertRegex(text, r"z3-solver==\d+\.\d+\.\d+\.\d+")
        self.assertEqual(text.count("persist-credentials: false"), 3)

    def test_verify_and_auto_review_workflows_are_hardened(self):
        verify_text = (REPO_ROOT / ".github/workflows/verify.yml").read_text()
        self.assertEqual(verify_text.count("persist-credentials: false"), 2)
        self.assertRegex(verify_text, r"torch==\d+\.\d+\.\d+")

        review_text = (REPO_ROOT / ".github/workflows/auto-review.yml").read_text()
        top_section = review_text.split("jobs:", 1)[0]
        self.assertNotIn("write", top_section)
        self.assertIn('--base="$BASE_SHA"', review_text)
        self.assertIn('--head="$HEAD_SHA"', review_text)
        self.assertIn('--pr-title="$PR_TITLE"', review_text)
        self.assertIn('--title="$ISSUE_TITLE"', review_text)
        self.assertIn('--labels="$ISSUE_LABELS"', review_text)

        review_pr_block = review_text.split("  review-pr:\n", 1)[1].split("  post-pr-review:\n", 1)[0]
        self.assertIn("name: Automated PR Review", review_pr_block)
        self.assertIn("persist-credentials: false", review_pr_block)
        self.assertNotIn("write", review_pr_block)

        post_pr_block = review_text.split("  post-pr-review:\n", 1)[1].split("  review-issue:\n", 1)[0]
        self.assertIn("needs.review-pr.result", post_pr_block)
        self.assertIn("body.startsWith(marker)", post_pr_block)
        self.assertIn("report.blocking_count > 0", post_pr_block)

        review_issue_block = review_text.split("  review-issue:\n", 1)[1]
        self.assertIn("ref: ${{ github.event.repository.default_branch }}", review_issue_block)
        self.assertIn("persist-credentials: false", review_issue_block)
        self.assertNotIn("pull-requests:", review_issue_block)

    @unittest.skipUnless(shutil.which("bash"), "workflow shell requires bash")
    def test_sync_recomputes_after_conflict_and_fails_after_retries(self):
        text = (REPO_ROOT / ".github/workflows/auto-update-readme.yml").read_text()
        self.assertNotIn("HEAD:main", text)
        self.assertIn('SYNC_BRANCH="bot/auto-update-readme"', text)
        self.assertIn('"!replications/README.md"', text)
        step = text.split("        run: |\n")[-1]
        fake_commands = """
        GITHUB_REPOSITORY="King-of-Jimoto/Human-Slop-Papers"
        pushes=0
        git() {
          echo "$1"
          case "$1" in
            diff) return 1 ;;
            push) pushes=$((pushes + 1)); test "$pushes" = "$success" ;;
          esac
        }
        python() { echo "$1"; }
        """
        for success, attempts, expected in ((2, 2, 0), (4, 3, 1)):
            script = f"success={success}\n" + fake_commands + step
            proc = subprocess.run(["bash", "-eo", "pipefail", "-c", script], capture_output=True, text=True)
            self.assertEqual(proc.returncode, expected, proc.stderr)
            for command in ("fetch", "checkout", "scripts/format_docs.py", "scripts/validate.py", "scripts/update_readme.py", "push"):
                self.assertEqual(proc.stdout.splitlines().count(command), attempts)

    @unittest.skipUnless(shutil.which("bash"), "workflow shell requires bash")
    def test_papercve_intake_reports_fail_closed_pr_status(self):
        text = (REPO_ROOT / ".github/workflows/papercve-intake.yml").read_text()
        self.assertIn("statuses: write", text)
        self.assertIn(
            "if: always() && github.event_name == 'pull_request_target' && github.event.pull_request.base.ref == github.event.repository.default_branch",
            text,
        )
        self.assertIn(
            "if: github.event_name == 'pull_request_target' && github.event.pull_request.base.ref == github.event.repository.default_branch",
            text,
        )
        marker = "- name: Report PaperCVE archive check status to PR head\n"
        self.assertIn(marker, text)
        step = text.split(marker, 1)[1].split("        run: |\n", 1)[1]
        fake_gh = """
        gh() {
          if [ "$1" = "api" ] && [[ "$2" == *"/pulls/"* ]]; then
            printf '%s\\n' "$LIVE_HEAD"
            return 0
          fi
          printf '%s\\n' "$@" >&2
        }
        """
        cases = (
            ("non_archive_ok", "aaa", "aaa", "success", "false", "false", "skipped", "state=success"),
            ("archive_ok", "aaa", "aaa", "success", "true", "false", "success", "state=success"),
            ("archive_fail", "aaa", "aaa", "success", "true", "false", "failure", "state=failure"),
            ("toctou_moved", "aaa", "bbb", "success", "true", "false", "success", "state=failure"),
            ("stale_before", "aaa", "aaa", "success", "false", "true", "skipped", "state=failure"),
            ("relevance_fail", "aaa", "aaa", "failure", "", "", "skipped", "state=failure"),
        )
        for name, head_sha, live_head, rel_out, relevant, stale, chk_out, expected_state in cases:
            with self.subTest(case=name):
                env = {
                    **os.environ,
                    "GITHUB_REPOSITORY": "King-of-Jimoto/Human-Slop-Papers",
                    "PR_NUMBER": "99",
                    "HEAD_SHA": head_sha,
                    "LIVE_HEAD": live_head,
                    "PR_REL_OUTCOME": rel_out,
                    "PR_RELEVANT": relevant,
                    "PR_STALE": stale,
                    "CHECK_OUTCOME": chk_out,
                    "RUN_URL": "https://github.com/King-of-Jimoto/Human-Slop-Papers/actions/runs/1",
                }
                proc = subprocess.run(
                    ["bash", "-eo", "pipefail", "-c", fake_gh + step],
                    capture_output=True,
                    text=True,
                    env=env,
                )
                self.assertEqual(proc.returncode, 0, proc.stderr)
                self.assertIn(f"repos/King-of-Jimoto/Human-Slop-Papers/statuses/{head_sha}", proc.stderr)
                self.assertIn(expected_state, proc.stderr)
                self.assertIn("context=papercve/archive-check", proc.stderr)


class ReadabilityAndDropdownTests(unittest.TestCase):
    def _make_case(self, root: Path, folder: str, status: str, category: str = "math", severity: str = "high") -> Path:
        base = root / "Sample Case"
        dst = root / folder
        shutil.copytree(base, dst)
        manifest_path = dst / "case.json"
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        data["title"] = folder
        data["category"] = category
        data["status"] = status
        data["severity"] = severity
        data["upstream_links"] = ["https://github.com/org/repo/issues/42"] if status == "upstream-reported" else []
        data["verdict"]["formal_status"] = "empirical-only"
        data["verdict"].pop("formal_lean", None)
        manifest_path.write_text(json.dumps(data), encoding="utf-8")
        return dst

    def test_known_statuses_grouped_into_dropdowns_in_readme_and_catalog(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_minimal_repo(root)
            self._make_case(root, "Known Reported Case", "upstream-reported", category="math", severity="critical")
            self._make_case(root, "Known Fixed Case", "upstream-fixed", category="math", severity="medium")
            self._make_case(root, "Known Impl Only", "known-limitation", category="implementation", severity="high")
            (root / "replications").mkdir(exist_ok=True)
            (root / "replications" / "README.md").write_text(
                "# Replications\n\n<!-- AUTO-REPLICATIONS:START -->\n<!-- AUTO-REPLICATIONS:END -->\n",
                encoding="utf-8",
            )
            for name in ("README.md", "README.en.md"):
                (root / name).write_text(
                    "# Index\n\n<!-- AUTO-STATS:START -->\n<!-- AUTO-STATS:END -->\n"
                    "<!-- AUTO-CATALOG:START -->\n<!-- AUTO-CATALOG:END -->\n"
                    "<!-- AUTO-SECTIONS:START -->\n<!-- AUTO-SECTIONS:END -->\n",
                    encoding="utf-8",
                )

            self.assertEqual(update_readme.sync_readmes(root, check_only=False), [])
            ja = (root / "README.md").read_text(encoding="utf-8")
            en = (root / "README.en.md").read_text(encoding="utf-8")

            # Catalog splits into primary and known dropdowns.
            self.assertIn("未確認候補・数理的性質の一覧表（1 件", ja)
            self.assertIn("既知・既報・後版で修正済の一覧表（3 件：既報 1 / 既知の制約 1 / 後版で修正済 1）", ja)
            self.assertIn("Table of unconfirmed leads & mathematical properties (1 entries", en)
            self.assertIn("Table of known, upstream-reported, or fixed entries (3:", en)

            # Section splits primary inline and known into <details>.
            sec_ja = ja.split(update_readme.SECTIONS_START, 1)[1]
            self.assertIn("<summary>既知・既報・修正済（2 件：既報 1 / 後版で修正済 1）</summary>", sec_ja)
            self.assertLess(sec_ja.index("Sample Case"), sec_ja.index("Known Reported Case"))
            # Subsection with only known items shows fallback note + dropdown.
            self.assertIn("未確認候補はありません", sec_ja)
            self.assertIn("Known Impl Only", sec_ja)

            # All 4 cases remain indexed cleanly.
            report = validate.run_validation(root)
            self.assertEqual(report.errors, [])

    def test_format_docs_migrates_legacy_folds_verdict_splits_paragraphs_and_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_minimal_repo(root)
            known_case = self._make_case(root, "Legacy Known Case", "upstream-reported", category="implementation", severity="critical")
            long_para = (
                "これは最初の非常に長い説明文であり、コードや前提条件の詳細を十分に述べて文字数を確保します（括弧内の句点。は分割しない）。"
                "二つ目の説明文でも同様に条件を補足し、実験設定の前提を明確にします。"
                "三つ目の文では対照条件の結果を比較し、差分がどのように現れるかを示します。"
                "四つ目の文では適用範囲と限界について簡潔に整理して締めくくります。"
            )
            (known_case / "README.md").write_text(
                "# Legacy Known Case\n\n"
                "> [!WARNING]\n> **AI 生成・人手未確認**\n\n"
                "**要約文。**\n\n"
                "[出典](https://arxiv.org/abs/0000.00000) · [一覧](../README.md)\n\n"
                f"{long_para}\n\n"
                "## 検証資料\n\n[reproduce.py](reproduce.py)\n\n"
                "## 検証画像・データ整合性\n\n"
                "![Verification plot](verification.svg)\n\n"
                "- **数値検証:** Raw English numeric check.\n"
                "- **対照条件:** Raw English control.\n"
                "- **データ整合性:** Raw English integrity.\n"
                "- **再生成:** `python3 scripts/generate_visuals.py`\n"
                "追加証跡: [expected.txt](expected.txt)\n\n"
                "## 形式検証・判定（Verdict）\n\n"
                "- **判定:** `impl-mismatch-proven`\n"
                "- **誤り／不一致の命題:** Raw English false statement.\n"
                "- **修正版の正の定理:** Raw English corrected statement.\n",
                encoding="utf-8",
            )

            verdict_case = self._make_case(root, "Verdict Fold Case", "unreported", category="math", severity="high")
            (verdict_case / "README.md").write_text(
                "# Verdict Fold Case\n\n"
                "> [!WARNING]\n> **AI 生成・人手未確認**\n\n"
                "**要約文。**\n\n"
                "[出典](https://arxiv.org/abs/0000.00000) · [一覧](../README.md)\n\n"
                "本文の説明。\n\n"
                "![verification](verification.svg)\n\n"
                "## 判定（Verdict）\n\n"
                "- **判定:** `counterexample-proven`\n"
                "- **誤りの命題:** テスト命題。\n\n"
                "## 再現と検証資料\n\n[reproduce.py](reproduce.py)\n",
                encoding="utf-8",
            )

            changed1 = format_docs.format_all_cases(root, check_only=False)
            self.assertEqual(len(changed1), 3)
            # Second run must be completely idempotent.
            self.assertEqual(format_docs.format_all_cases(root, check_only=True), [])

            known_txt = (known_case / "README.md").read_text(encoding="utf-8")
            self.assertIn(update_readme.CASE_META_START, known_txt)
            self.assertIn(update_readme.CASE_DETAILS_START, known_txt)
            self.assertIn("> [!NOTE]", known_txt)
            self.assertIn("[repo Issue #42](https://github.com/org/repo/issues/42)", known_txt)
            self.assertIn("![Verification plot](verification.svg)", known_txt)
            self.assertIn("追加証跡: [expected.txt](expected.txt)", known_txt)
            self.assertNotIn("## 検証画像・データ整合性", known_txt)
            self.assertNotIn("## 形式検証・判定（Verdict）", known_txt)
            # Long paragraph was split into two paragraphs, keeping parenthesized '。' intact.
            self.assertIn("（括弧内の句点。は分割しない）。二つ目の説明文", known_txt)
            self.assertIn("明確にします。\n\n三つ目の文では", known_txt)

            verdict_txt = (verdict_case / "README.md").read_text(encoding="utf-8")
            self.assertIn("<summary>判定の要約（Verdict・日本語）</summary>", verdict_txt)
            self.assertNotIn("## 判定（Verdict）", verdict_txt)
            self.assertNotIn("> [!NOTE]", verdict_txt)

            # Half-broken case marker must fail closed in update_readme.
            broken = known_txt.replace(update_readme.CASE_META_END, "BROKEN")
            (known_case / "README.md").write_text(broken, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "AUTO-CASE-META"):
                update_readme.render_case_readme(
                    known_case / "README.md",
                    json.loads((known_case / "case.json").read_text(encoding="utf-8")),
                    {},
                )

    def test_format_docs_preserves_lists_fences_hard_breaks_and_bold_spans(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_minimal_repo(root)
            case = self._make_case(root, "Markdown Edge Case", "upstream-reported", category="math", severity="medium")
            # Clear upstream_links to verify softer wording when no links are attached.
            manifest_path = case / "case.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            manifest["upstream_links"] = []
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

            list_cont = (
                "   これは番号付きリスト項目内の非常に長い継続行であり、インデントを維持したまま分割されてはいけません。"
                "二つ目の文も同じリスト項目に属しており、空行が入ると後続の項目がリストから外れてしまいます。"
                "三つ目の文も含めて160文字を超える長さですが、インデント行なのでそのまま残す必要があります。"
            )
            bold_para = (
                "**これは太字スパンの内部にある非常に長い説明文であり、途中で分割すると星印が壊れます。"
                "二つ目の文も太字スパンの内部に含まれており、句点があっても分割してはいけません。"
                "三つ目の文まで全体が一つの太字スパンとして閉じられるため、そのまま維持する必要があります。**"
            )
            (case / "README.md").write_text(
                "# Markdown Edge Case\n\n"
                "> [!WARNING]\n> **AI 生成・人手未確認**\n\n"
                "**要約文。**\n\n"
                "[出典](https://arxiv.org/abs/0000.00000) · [一覧](../README.md)\n\n"
                "1. **項目1:**\n"
                f"{list_cont}\n"
                "2. **項目2:**\n"
                "   そのままリストとして維持される。\n\n"
                f"{bold_para}\n\n"
                "末尾に2スペース改行あり  \n"
                "次の行。\n\n"
                "~~~\n"
                f"{list_cont.lstrip()}\n\n\n"
                "keep trailing spaces   \n"
                "~~~\n\n"
                "![Verification plot](verification.svg)\n\n"
                "## 判定（Verdict）\n\n"
                "```markdown\n"
                "## Not A Section Heading\n"
                "```\n\n"
                "- **判定:** `counterexample-proven`\n\n"
                "## 再現と検証資料\n\n[reproduce.py](reproduce.py)\n",
                encoding="utf-8",
            )

            format_docs.format_all_cases(root, check_only=False)
            self.assertEqual(format_docs.format_all_cases(root, check_only=True), [])
            rendered = (case / "README.md").read_text(encoding="utf-8")

            # List continuation remains intact and indented.
            self.assertIn(f"1. **項目1:**\n{list_cont}\n2. **項目2:**", rendered)
            # Bold span is never split.
            self.assertIn(bold_para, rendered)
            # Hard line break preserved.
            self.assertIn("末尾に2スペース改行あり  \n次の行。", rendered)
            # Tilde fence preserves internal prose, triple newlines, and trailing spaces.
            self.assertIn(f"~~~\n{list_cont.lstrip()}\n\n\nkeep trailing spaces   \n~~~", rendered)
            # Verdict fold respects fenced '## ' heading and closes before '## 再現と検証資料'.
            self.assertIn("```markdown\n## Not A Section Heading\n```\n\n- **判定:** `counterexample-proven`\n\n</details>", rendered)
            # Soft wording when upstream-reported has no upstream_links.
            self.assertIn("既報または関連議論がある項目として分類されています。", rendered)
            self.assertNotIn("関連リンク:", rendered)

            # Missing README must fail closed instead of silently skipping.
            (case / "README.md").unlink()
            with self.assertRaises(FileNotFoundError):
                format_docs.format_all_cases(root, check_only=True)

    def test_escape_markdown_inline_protects_formulas_html_and_markers(self) -> None:
        raw = "Formula 2*pi*10000^k, __init__, <unk>, <pad>, </details>, and `keep *code* <tag>` intact."
        escaped = update_readme.escape_markdown_inline(raw)
        self.assertIn(r"2\*pi\*10000^k", escaped)
        self.assertIn(r"\_\_init\_\_", escaped)
        self.assertIn("&lt;unk&gt;", escaped)
        self.assertIn("&lt;pad&gt;", escaped)
        self.assertIn("&lt;/details&gt;", escaped)
        self.assertIn("`keep *code* <tag>`", escaped)

        for bad in ("text <!-- AUTO-CASE-DETAILS:END -->", "inject AUTO-CASE-META:START here"):
            with self.assertRaisesRegex(ValueError, "AUTO-"):
                update_readme.escape_markdown_inline(bad)


if __name__ == "__main__":
    unittest.main()
