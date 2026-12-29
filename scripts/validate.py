#!/usr/bin/env python3
"""Validate repository structure, links, hygiene, and reproducible checks."""

from __future__ import annotations

import argparse
import ast
import csv
import datetime as dt
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path
from urllib.parse import quote, unquote

SYSTEM_DIRS = frozenset({
    ".git",
    ".github",
    "__pycache__",
    "findings",
    "formal",
    "notes",
    "replications",
    "schema",
    "scripts",
    "templates",
    "tests",
})

FORBIDDEN_EXTENSIONS = frozenset({
    ".bin",
    ".ckpt",
    ".gguf",
    ".h5",
    ".onnx",
    ".parquet",
    ".pdf",
    ".pkl",
    ".pt",
    ".pth",
    ".pyc",
    ".pyo",
    ".safetensors",
    ".tar",
    ".tgz",
    ".zip",
})

TEXT_EXTENSIONS = frozenset({
    ".csv",
    ".json",
    ".jsonl",
    ".log",
    ".md",
    ".py",
    ".sh",
    ".toml",
    ".txt",
    ".yaml",
    ".yml",
})

MAX_FILE_BYTES = 1_000_000
VALID_CATEGORIES = frozenset({"math", "implementation", "numerics", "benchmark"})
VISUAL_EXTENSIONS = frozenset({".svg", ".png", ".jpg", ".jpeg", ".webp"})
UNSAFE_SVG_RE = re.compile(
    r"(?:<script\b|<foreignObject\b|javascript:|on[a-z]+\s*=|(?:xlink:)?href\s*=\s*['\"]https?://)",
    re.IGNORECASE,
)
VALID_STATUSES = frozenset({
    "unreported",
    "upstream-reported",
    "upstream-fixed",
    "mathematical-property",
    "known-limitation",
})
VALID_SEVERITIES = frozenset({"critical", "high", "medium", "low"})
VALID_VERDICT_RESULTS = frozenset({
    "counterexample-proven",
    "impl-mismatch-proven",
    "numeric-boundary-proven",
    "benchmark-bug-proven",
})
VALID_REPLICATION_OUTCOMES = frozenset({"reproduced", "partial", "not-reproduced", "upstream-fixed"})
DATE_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
RUN_URL_RE = re.compile(r"https://[^\s/?#]+(?:[/?#]\S*)?")
PLACEHOLDER_RE = re.compile(
    r"\breplace\s+with\b|^\s*(?:expected invariant fails empirically:|control condition isolating\b)",
    re.IGNORECASE,
)
VALID_REPRO_KINDS = frozenset({"stdlib", "root-stdlib", "torch-cpu", "external-data"})

# Match leaked local filesystem paths outside generic placeholder docs.
LEAKED_PATH_RE = re.compile(
    r"(?:(?:/home/|/Users/)[A-Za-z0-9._-]+/|[A-Za-z]:\\\\Users\\\\[A-Za-z0-9._-]+\\\\)"
)
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
URL_RE = re.compile(r"https://[^\s)>]+")


@dataclass
class CheckResult:
    name: str
    status: str  # "pass", "fail", "skip", "warn"
    details: str = ""


@dataclass
class Report:
    checks: list[CheckResult] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def add(self, name: str, status: str, details: str = "") -> None:
        self.checks.append(CheckResult(name=name, status=status, details=details))
        if status == "fail":
            self.errors.append(f"{name}: {details}")
        elif status == "warn":
            self.warnings.append(f"{name}: {details}")


def iter_case_dirs(root: Path, only_case: str | None = None) -> list[Path]:
    """Return sorted top-level case directories."""
    if only_case:
        target = root / only_case
        if not target.is_dir():
            raise FileNotFoundError(f"Case directory not found: {only_case}")
        return [target]
    return sorted(
        p for p in root.iterdir()
        if p.is_dir() and p.name not in SYSTEM_DIRS and not p.name.startswith(".")
    )


def strip_code_blocks(markdown_text: str) -> str:
    """Remove fenced code blocks and inline code spans before scanning links."""
    no_fences = re.sub(r"```.*?```", "", markdown_text, flags=re.DOTALL)
    return re.sub(r"`[^`]*`", "", no_fences)


def check_markdown_links(root: Path, md_files: list[Path], report: Report) -> None:
    broken: list[str] = []
    checked = 0
    for md_path in md_files:
        text = strip_code_blocks(md_path.read_text(encoding="utf-8"))
        for match in MD_LINK_RE.finditer(text):
            raw_target = match.group(1)
            if raw_target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            path_part = unquote(raw_target.split("#", 1)[0])
            if not path_part:
                continue
            checked += 1
            resolved = (md_path.parent / path_part).resolve()
            try:
                resolved.relative_to(root.resolve())
            except ValueError:
                broken.append(f"{md_path.relative_to(root)} -> {raw_target} (escapes repo root)")
                continue
            if not resolved.exists():
                broken.append(f"{md_path.relative_to(root)} -> {raw_target}")
    if broken:
        report.add("markdown-links", "fail", f"{len(broken)} broken: " + "; ".join(broken[:10]))
    else:
        report.add("markdown-links", "pass", f"verified {checked} relative links")


def check_index_coverage(root: Path, case_dirs: list[Path], report: Report) -> None:
    index_files = [root / "README.md"]
    if (root / "README.en.md").exists():
        index_files.append(root / "README.en.md")

    for index_path in index_files:
        text = index_path.read_text(encoding="utf-8")
        linked_dirs: set[str] = set()
        for match in MD_LINK_RE.finditer(strip_code_blocks(text)):
            raw_target = match.group(1)
            if raw_target.startswith(("http://", "https://", "#")):
                continue
            decoded = unquote(raw_target.split("#", 1)[0]).rstrip("/")
            if decoded and "/" not in decoded:
                linked_dirs.add(decoded)
        missing = [d.name for d in case_dirs if d.name not in linked_dirs]
        label = f"index-coverage:{index_path.name}"
        if missing:
            report.add(label, "fail", f"unindexed cases: {', '.join(missing[:10])}")
        else:
            report.add(label, "pass", f"all {len(case_dirs)} cases indexed")


def check_case_structure(root: Path, case_dirs: list[Path], report: Report) -> None:
    issues: list[str] = []
    for case_dir in case_dirs:
        readme = case_dir / "README.md"
        if not readme.is_file():
            issues.append(f"{case_dir.name}: missing README.md")
            continue
        content = readme.read_text(encoding="utf-8").strip()
        if len(content) < 40:
            issues.append(f"{case_dir.name}: README.md is too short")
        if not URL_RE.search(content):
            issues.append(f"{case_dir.name}: README.md has no https:// reference URL")
        if not (case_dir / "case.json").is_file():
            issues.append(f"{case_dir.name}: missing case.json")
    if issues:
        report.add("case-structure", "fail", "; ".join(issues[:10]))
    else:
        report.add("case-structure", "pass", f"checked {len(case_dirs)} case folders")


def check_python_syntax(root: Path, py_files: list[Path], report: Report) -> None:
    errors: list[str] = []
    for py_path in py_files:
        try:
            ast.parse(py_path.read_text(encoding="utf-8"), filename=str(py_path))
        except SyntaxError as exc:
            errors.append(f"{py_path.relative_to(root)}:{exc.lineno}: {exc.msg}")
    if errors:
        report.add("python-syntax", "fail", "; ".join(errors[:10]))
    else:
        report.add("python-syntax", "pass", f"parsed {len(py_files)} Python files")


def check_data_files(root: Path, files: list[Path], report: Report) -> None:
    errors: list[str] = []
    count = 0
    for path in files:
        suffix = path.suffix.lower()
        if suffix == ".json":
            count += 1
            try:
                json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                errors.append(f"{path.relative_to(root)}: {exc}")
        elif suffix == ".jsonl":
            count += 1
            for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if not line.strip():
                    continue
                try:
                    json.loads(line)
                except json.JSONDecodeError as exc:
                    errors.append(f"{path.relative_to(root)}:{lineno}: {exc}")
                    break
        elif suffix == ".csv":
            count += 1
            try:
                with path.open(encoding="utf-8", newline="") as handle:
                    rows = list(csv.reader(handle))
                if not rows:
                    errors.append(f"{path.relative_to(root)}: empty CSV")
            except csv.Error as exc:
                errors.append(f"{path.relative_to(root)}: {exc}")
    if errors:
        report.add("data-files", "fail", "; ".join(errors[:10]))
    else:
        report.add("data-files", "pass", f"validated {count} JSON/JSONL/CSV files")


def check_hygiene(root: Path, files: list[Path], report: Report) -> None:
    issues: list[str] = []
    for path in files:
        rel = path.relative_to(root)
        if path.suffix.lower() in FORBIDDEN_EXTENSIONS:
            issues.append(f"{rel}: forbidden binary/archive extension ({path.suffix})")
        size = path.stat().st_size
        if size > MAX_FILE_BYTES:
            issues.append(f"{rel}: exceeds {MAX_FILE_BYTES} bytes ({size} bytes)")
        if path.suffix.lower() == ".svg":
            svg_text = path.read_text(encoding="utf-8", errors="replace")
            if "<svg" not in svg_text or "</svg>" not in svg_text:
                issues.append(f"{rel}: malformed SVG (missing root <svg> element)")
            elif UNSAFE_SVG_RE.search(svg_text):
                issues.append(f"{rel}: unsafe SVG content detected (script/handler/external href)")
        if path.suffix.lower() in TEXT_EXTENSIONS:
            # Allow this script and its unit tests to reference regex patterns.
            if rel.parts[:1] in {("scripts",), ("tests",)}:
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            match = LEAKED_PATH_RE.search(text)
            if match:
                issues.append(f"{rel}: possible leaked local path ({match.group(0)})")
    if issues:
        report.add("artifact-hygiene", "fail", "; ".join(issues[:10]))
    else:
        report.add("artifact-hygiene", "pass", f"checked {len(files)} files (no blobs, unsafe SVGs, or leaked paths)")


def check_data_integrity(root: Path, files: list[Path], report: Report) -> None:
    """Detect empty evidence files and unexpected cross-file exact SHA-256 duplicates."""
    issues: list[str] = []
    by_sha: dict[str, list[str]] = {}
    checked = 0
    for path in files:
        rel = path.relative_to(root)
        if rel.parts[:1] in {(".agents",), ("findings",), ("scripts",), ("tests",), ("templates",)}:
            continue
        if path.suffix.lower() not in {".json", ".jsonl", ".csv", ".log", ".txt"}:
            continue
        if path.name in {"catalog.json", "llms.txt", "case.json", "expected.txt", "identities.txt", "requirements.lock", "SHA256SUMS", "hashes.txt", "revisions.txt"}:
            continue
        checked += 1
        raw = path.read_bytes()
        if not raw.strip():
            issues.append(f"{rel}: empty data file")
            continue
        digest = hashlib.sha256(raw).hexdigest()
        by_sha.setdefault(digest, []).append(str(rel))

    for digest, paths in sorted(by_sha.items()):
        if len(paths) > 1:
            issues.append(f"duplicate data file SHA-256 ({digest[:12]}): {', '.join(paths)}")

    if issues:
        report.add("data-integrity", "fail", "; ".join(issues[:10]))
    else:
        report.add("data-integrity", "pass", f"checked {checked} evidence data files (no empties or exact cross-file duplicates)")


def validate_case_manifest(manifest_path: Path, root: Path | None = None) -> tuple[dict | None, list[str]]:
    """Validate a case.json file against the repository contract."""
    errors: list[str] = []
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return None, [f"invalid JSON: {exc}"]
    if not isinstance(data, dict):
        return None, ["manifest root must be a JSON object"]

    required = ("title", "category", "source_url", "pinned_ref", "status", "repro", "evidence", "verdict")
    for key in required:
        if key not in data:
            errors.append(f"missing required field '{key}'")

    allowed = set(required) | {"upstream_links", "papercve", "severity"}
    extra = set(data.keys()) - allowed
    if extra:
        errors.append(f"unknown fields: {sorted(extra)}")

    if not isinstance(data.get("title"), str) or len(data["title"].strip()) < 2:
        errors.append("title must be a string with at least 2 characters")
    if data.get("category") not in VALID_CATEGORIES:
        errors.append(f"invalid category: {data.get('category')!r}")
    if data.get("status") not in VALID_STATUSES:
        errors.append(f"invalid status: {data.get('status')!r}")
    if "severity" in data and (not isinstance(data["severity"], str) or data["severity"] not in VALID_SEVERITIES):
        errors.append(f"invalid severity: {data.get('severity')!r}")
    if not isinstance(data.get("source_url"), str) or not data["source_url"].startswith("https://"):
        errors.append("source_url must start with https://")
    if not isinstance(data.get("pinned_ref"), str) or len(data["pinned_ref"].strip()) < 2:
        errors.append("pinned_ref must be a non-empty version, commit SHA, or arXiv ID")

    if "upstream_links" in data:
        links = data["upstream_links"]
        if not isinstance(links, list) or not all(
            isinstance(u, str) and u.startswith("https://") for u in links
        ):
            errors.append("upstream_links must be a list of https:// URLs")

    if "papercve" in data:
        pcve = data["papercve"]
        if not isinstance(pcve, dict):
            errors.append("papercve must be an object")
        else:
            req_pcve = {"id", "issue", "revision"}
            allowed_pcve = req_pcve | {"finding_file"}
            missing_pcve = sorted(req_pcve - set(pcve.keys()))
            extra_pcve = sorted(set(pcve.keys()) - allowed_pcve)
            if missing_pcve:
                errors.append(f"papercve missing required fields: {missing_pcve}")
            if extra_pcve:
                errors.append(f"unknown papercve fields: {extra_pcve}")
            pid = pcve.get("id")
            if not isinstance(pid, str) or not re.fullmatch(r"PaperCVE-[1-9][0-9]*", pid):
                errors.append("papercve.id must match PaperCVE-<issue_id>")
            pissue = pcve.get("issue")
            if type(pissue) is not int or pissue < 1:
                errors.append("papercve.issue must be a positive integer")
            prev = pcve.get("revision")
            if not isinstance(prev, str) or not re.fullmatch(r"[0-9a-f]{64}", prev):
                errors.append("papercve.revision must be a 64-char hex digest")
            if "finding_file" in pcve:
                ffile = pcve["finding_file"]
                if not isinstance(ffile, str) or not re.fullmatch(r"findings/[1-9][0-9]*\.json", ffile):
                    errors.append("papercve.finding_file must match findings/<issue-number>.json")
                elif root is not None:
                    fpath = root / ffile
                    if not fpath.is_file():
                        errors.append(f"papercve.finding_file not found: {ffile}")
                    else:
                        import papercve_bridge  # noqa: E402

                        arch, arch_errs = papercve_bridge.validate_archive_file(fpath, root=root)
                        if arch_errs or arch is None:
                            errors.append(f"papercve.finding_file invalid: {'; '.join(arch_errs)}")
                        else:
                            if arch["id"] != pid:
                                errors.append(f"papercve.id ({pid}) does not match {ffile} ({arch['id']})")
                            if arch["issue"] != pissue:
                                errors.append(f"papercve.issue ({pissue}) does not match {ffile} ({arch['issue']})")
                            if arch["revision"] != prev:
                                errors.append(f"papercve.revision does not match {ffile}")

    repro = data.get("repro")
    if not isinstance(repro, dict):
        errors.append("repro must be an object")
    else:
        allowed_repro = {"kind", "command", "expected_file", "output_file", "deterministic", "timeout_sec", "notes"}
        extra_repro = set(repro.keys()) - allowed_repro
        if extra_repro:
            errors.append(f"unknown repro fields: {sorted(extra_repro)}")
        kind = repro.get("kind")
        if kind not in VALID_REPRO_KINDS:
            errors.append(f"invalid repro.kind: {kind!r}")
        if kind in {"stdlib", "root-stdlib", "torch-cpu"}:
            cmd = repro.get("command")
            if not isinstance(cmd, list) or not cmd or not all(isinstance(c, str) and c for c in cmd):
                errors.append("repro.command must be a non-empty list of strings")
        if "expected_file" in repro:
            if not isinstance(repro["expected_file"], str) or not repro["expected_file"]:
                errors.append("repro.expected_file must be a non-empty string")
            else:
                base_dir = root if (kind == "root-stdlib" and root is not None) else manifest_path.parent
                if not (base_dir / repro["expected_file"]).is_file():
                    errors.append(f"repro.expected_file not found: {repro['expected_file']}")
        if "output_file" in repro and (not isinstance(repro["output_file"], str) or not repro["output_file"]):
            errors.append("repro.output_file must be a non-empty string")
        if "deterministic" in repro and not isinstance(repro["deterministic"], bool):
            errors.append("repro.deterministic must be a boolean")
        if "notes" in repro and not isinstance(repro["notes"], str):
            errors.append("repro.notes must be a string")
        if "timeout_sec" in repro:
            t = repro["timeout_sec"]
            if isinstance(t, bool) or not isinstance(t, int) or not (1 <= t <= 300):
                errors.append("repro.timeout_sec must be an integer in [1, 300]")

    for section in ("evidence", "verdict"):
        fields = data.get(section)
        if isinstance(fields, dict):
            for key, value in fields.items():
                if isinstance(value, str) and PLACEHOLDER_RE.search(value):
                    errors.append(f"{section}.{key} contains placeholder or boilerplate text")

    evidence = data.get("evidence")
    if not isinstance(evidence, dict):
        errors.append("evidence must be an object with visual, numeric_check, control, and data_integrity")
    else:
        req_ev = ("visual", "numeric_check", "control", "data_integrity")
        extra_ev = set(evidence.keys()) - set(req_ev)
        if extra_ev:
            errors.append(f"unknown evidence fields: {sorted(extra_ev)}")
        visual = evidence.get("visual")
        if not isinstance(visual, str) or Path(visual).suffix.lower() not in VISUAL_EXTENSIONS:
            errors.append(f"evidence.visual must be a relative image path ({', '.join(sorted(VISUAL_EXTENSIONS))})")
        else:
            visual_path = manifest_path.parent / visual
            if not visual_path.is_file():
                errors.append(f"evidence.visual file not found: {visual}")
            readme_path = manifest_path.parent / "README.md"
            if readme_path.is_file():
                readme_text = strip_code_blocks(readme_path.read_text(encoding="utf-8"))
                img_pattern = re.compile(r"!\[[^\]]*\]\(" + re.escape(visual) + r"(?:\s+\"[^\"]*\")?\)")
                if not img_pattern.search(readme_text):
                    errors.append(f"README.md must embed evidence.visual via ![...]({visual})")
        for key in ("numeric_check", "control", "data_integrity"):
            val = evidence.get(key)
            if not isinstance(val, str) or len(val.strip()) < 10:
                errors.append(f"evidence.{key} must be a non-empty description (>=10 chars)")

    verdict = data.get("verdict")
    if not isinstance(verdict, dict):
        errors.append("verdict must be an object with result, formal_status, false_statement, and corrected_statement")
    else:
        allowed_v = {"result", "formal_status", "false_statement", "corrected_statement", "formal_lean", "formal_rocq", "formal_z3"}
        extra_v = set(verdict.keys()) - allowed_v
        if extra_v:
            errors.append(f"unknown verdict fields: {sorted(extra_v)}")
        if verdict.get("result") not in VALID_VERDICT_RESULTS:
            errors.append(f"invalid verdict.result: {verdict.get('result')!r}")
        fstatus = verdict.get("formal_status")
        if fstatus not in {"lean4-verified", "empirical-only"}:
            errors.append(f"invalid verdict.formal_status: {fstatus!r}")
        for key in ("false_statement", "corrected_statement"):
            val = verdict.get(key)
            if not isinstance(val, str) or len(val.strip()) < 10:
                errors.append(f"verdict.{key} must be a non-empty description (>=10 chars)")
        lean_rel = verdict.get("formal_lean")
        if fstatus == "lean4-verified":
            if not isinstance(lean_rel, str) or not re.match(r"^formal/lean/[A-Za-z0-9_]+\.lean$", lean_rel):
                errors.append("verdict.formal_lean must match formal/lean/<Name>.lean when formal_status is lean4-verified")
            elif root is not None and not (root / lean_rel).is_file():
                errors.append(f"verdict.formal_lean file not found: {lean_rel}")
        elif lean_rel is not None:
            if not isinstance(lean_rel, str) or not re.match(r"^formal/lean/[A-Za-z0-9_]+\.lean$", lean_rel):
                errors.append("verdict.formal_lean must match formal/lean/<Name>.lean")
            elif root is not None and not (root / lean_rel).is_file():
                errors.append(f"verdict.formal_lean file not found: {lean_rel}")
        if "formal_rocq" in verdict:
            rocq_rel = verdict["formal_rocq"]
            if not isinstance(rocq_rel, str) or not re.match(r"^formal/rocq/[A-Za-z0-9_]+\.v$", rocq_rel):
                errors.append("verdict.formal_rocq must match formal/rocq/<Name>.v")
            elif root is not None and not (root / rocq_rel).is_file():
                errors.append(f"verdict.formal_rocq file not found: {rocq_rel}")
        if "formal_z3" in verdict and not isinstance(verdict["formal_z3"], bool):
            errors.append("verdict.formal_z3 must be a boolean")
    return data, errors


def execute_repro(
    case_dir: Path,
    command: list[str],
    expected_file: str | None,
    output_file: str | None,
    timeout_sec: int,
) -> tuple[str, str | None]:
    """Run in a clean copy and return observed output and the original baseline."""
    for filename in (expected_file, output_file):
        if filename and (Path(filename).is_absolute() or ".." in Path(filename).parts):
            raise ValueError(f"reproducer file must stay inside its directory: {filename}")
    expected = (case_dir / expected_file).read_text(encoding="utf-8") if expected_file else None
    resolved_cmd = list(command)
    if resolved_cmd[0] in {"python", "python3"}:
        resolved_cmd[0] = sys.executable

    env = os.environ.copy()
    env.setdefault("OMP_NUM_THREADS", "1")
    env.setdefault("MKL_NUM_THREADS", "1")
    env.setdefault("PYTHONUTF8", "1")

    with tempfile.TemporaryDirectory() as tmp:
        work_dir = Path(tmp) / "case"
        shutil.copytree(case_dir, work_dir, ignore=shutil.ignore_patterns(".git", "__pycache__", ".venv", "venv"))
        for filename in (expected_file, output_file):
            if filename:
                (work_dir / filename).unlink(missing_ok=True)
        proc = subprocess.run(
            resolved_cmd,
            cwd=work_dir,
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout_sec,
            check=False,
        )
        if proc.returncode != 0:
            err = (proc.stderr or proc.stdout).strip().splitlines()
            tail = " | ".join(err[-3:]) if err else f"exit code {proc.returncode}"
            raise RuntimeError(f"exit {proc.returncode}: {tail}")
        if not output_file:
            return proc.stdout, expected
        actual_path = work_dir / output_file
        if not actual_path.is_file() or not actual_path.resolve().is_relative_to(work_dir):
            raise RuntimeError(f"expected output file not created inside case: {output_file}")
        return actual_path.read_text(encoding="utf-8"), expected


def run_repro_command(
    case_dir: Path,
    command: list[str],
    expected_file: str | None,
    output_file: str | None,
    deterministic: bool,
    timeout_sec: int,
    strict_diff: bool,
) -> tuple[str, str]:
    """Execute a case reproducer in an isolated temporary directory."""
    try:
        actual_text, expected_text = execute_repro(case_dir, command, expected_file, output_file, timeout_sec)
    except subprocess.TimeoutExpired:
        return "fail", f"timed out after {timeout_sec}s"
    except (OSError, ValueError, RuntimeError) as exc:
        return "fail", str(exc)
    if expected_text is None:
        return "pass", "exited 0"
    if actual_text == expected_text:
        return "pass", f"matched {expected_file}"

    diff = list(
        difflib.unified_diff(
            expected_text.splitlines(),
            actual_text.splitlines(),
            fromfile=expected_file,
            tofile="actual",
            lineterm="",
        )
    )
    preview = " | ".join(diff[:8])
    if deterministic and strict_diff:
        return "fail", f"output mismatch vs {expected_file}: {preview}"
    return "warn", f"exited 0, output differed from {expected_file} (non-deterministic/env-dependent): {preview}"


def check_root_stdlib_scripts(root: Path, report: Report) -> None:
    for script, expected in (("verify.py", "expected.txt"), ("identities.py", "identities.txt")):
        script_path = root / script
        expected_path = root / expected
        if not script_path.is_file() or not expected_path.is_file():
            continue
        with tempfile.TemporaryDirectory() as tmp:
            work_dir = Path(tmp)
            shutil.copy2(script_path, work_dir / script)
            shutil.copy2(expected_path, work_dir / expected)
            status, details = run_repro_command(
                case_dir=work_dir,
                command=[sys.executable, script],
                expected_file=expected,
                output_file=None,
                deterministic=True,
                timeout_sec=60,
                strict_diff=True,
            )
        report.add(f"stdlib:{script}", status, details)


def check_manifests(
    root: Path,
    manifest_paths: list[Path],
    run_torch: bool,
    strict_torch_diff: bool,
    report: Report,
) -> None:
    torch_available = False
    if run_torch:
        probe = subprocess.run(
            [sys.executable, "-c", "import torch; print(torch.__version__)"],
            capture_output=True,
            text=True,
            check=False,
        )
        torch_available = probe.returncode == 0
        if not torch_available:
            report.add("torch-runtime", "fail", "PyTorch not importable under --run-torch")
            return
        report.add("torch-runtime", "pass", f"torch {probe.stdout.strip()}")

    proof_owners: dict[str, Path] = {}
    for manifest_path in manifest_paths:
        rel_dir = manifest_path.parent.relative_to(root)
        name = f"case:{rel_dir}"
        data, errors = validate_case_manifest(manifest_path, root=root)
        if errors or data is None:
            report.add(name, "fail", "; ".join(errors))
            continue

        proof = data["verdict"].get("formal_lean")
        if proof and proof_owners.setdefault(proof, rel_dir) != rel_dir:
            report.add(name, "fail", f"duplicate verdict.formal_lean {proof} also used by {proof_owners[proof]}")
            continue
        repro = data["repro"]
        kind = repro["kind"]
        if kind == "external-data":
            report.add(name, "pass", "manifest valid (external-data repro not run in CI)")
            continue
        if kind == "torch-cpu" and not run_torch:
            report.add(name, "skip", "manifest valid (pass --run-torch to execute)")
            continue

        status, details = run_repro_command(
            case_dir=root if kind == "root-stdlib" else manifest_path.parent,
            command=repro["command"],
            expected_file=repro.get("expected_file"),
            output_file=repro.get("output_file"),
            deterministic=repro.get("deterministic", True),
            timeout_sec=repro.get("timeout_sec", 60),
            strict_diff=(kind in {"stdlib", "root-stdlib"}) or strict_torch_diff,
        )
        report.add(name, status, details)


def render_markdown_summary(report: Report) -> str:
    counts = {s: sum(1 for c in report.checks if c.status == s) for s in ("pass", "warn", "skip", "fail")}
    lines = [
        "## Verification Summary",
        "",
        f"- **Pass**: {counts['pass']} | **Warn**: {counts['warn']} | **Skip**: {counts['skip']} | **Fail**: {counts['fail']}",
        "",
        "| Check | Status | Details |",
        "|---|---|---|",
    ]
    icon = {"pass": "PASS", "warn": "WARN", "skip": "SKIP", "fail": "FAIL"}
    for check in report.checks:
        safe_details = check.details.replace("|", "\\|").replace("\n", " ")
        lines.append(f"| `{check.name}` | {icon[check.status]} | {safe_details} |")
    lines.append("")
    return "\n".join(lines)


def collect_repo_files(root: Path, scope_dirs: list[Path] | None = None) -> list[Path]:
    """Return tracked/workspace files excluding .git and __pycache__."""
    roots = scope_dirs if scope_dirs is not None else [root]
    found: list[Path] = []
    for base in roots:
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = sorted(d for d in dirnames if d not in {".git", "__pycache__"})
            for filename in sorted(filenames):
                found.append(Path(dirpath) / filename)
    return found


def build_catalog(root: Path, case_dirs: list[Path]) -> dict:
    """Build deterministic machine-readable catalog from all top-level case manifests."""
    entries = []
    for case_dir in case_dirs:
        manifest_path = case_dir / "case.json"
        if not manifest_path.is_file():
            continue
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        entry = {
            "folder": case_dir.name,
            "title": data["title"],
            "category": data["category"],
            "status": data["status"],
            "source_url": data["source_url"],
            "pinned_ref": data["pinned_ref"],
            "upstream_links": data.get("upstream_links", []),
            "repro_kind": data["repro"]["kind"],
        }
        if "severity" in data:
            entry["severity"] = data["severity"]
        if "papercve" in data:
            entry["papercve"] = data["papercve"]
        entries.append(entry)
    return {
        "schema_version": 1,
        "authorship": "ai-generated",
        "human_reviewed": False,
        "disclaimer": (
            "Exploratory AI-generated candidate findings without human review. "
            "Treat entries as unconfirmed leads and verify against pinned primary sources and reproducers."
        ),
        "count": len(entries),
        "cases": entries,
    }


def render_llms_txt(catalog: dict) -> str:
    """Render llms.txt discovery index from catalog entries."""
    lines = [
        "# Human-Slop-Papers",
        "",
        "> Exploratory AI-generated verification leads and minimal reproducers for AI papers, reference implementations, numerical kernels, and evaluation harnesses. Not human-reviewed and not definitive claims — verify against pinned primary sources and reproducers before citing.",
        "",
        "## Core Entry Points",
        "- [README (English)](README.en.md): English index and quick verification commands",
        "- [README (Japanese)](README.md): Primary Japanese index",
        "- [AGENTS.md](AGENTS.md): Instructions for AI coding agents and automated verifiers",
        "- [CONTRIBUTING.md](CONTRIBUTING.md): Evidence rules, PR workflow, and Issue forms",
        "- [REPRODUCE.md](REPRODUCE.md): Verification commands and pinned versions",
        "- [catalog.json](catalog.json): Machine-readable catalog of all cases",
        "- [schema/case.schema.json](schema/case.schema.json): JSON Schema for per-case manifests",
        "- [scripts/validate.py](scripts/validate.py): Zero-dependency repository and reproducer validator",
        "- [scripts/new_case.py](scripts/new_case.py): CLI scaffolding helper for new cases",
        "- [PaperCVE skill](.agents/skills/papercve/SKILL.md): Portable PaperCVE audit, /verify, and /review protocol",
        "- [findings/README.md](findings/README.md): Maintainer-reviewed PaperCVE evidence archive",
        "- [scripts/papercve_bridge.py](scripts/papercve_bridge.py): Bridge between case.json manifests and PaperCVE records",
        "",
        f"## Cases ({catalog['count']})",
        "> Notice: All entries below were generated and classified by AI without human review; treat them as conditional candidate leads, not confirmed defects.",
    ]
    for entry in catalog["cases"]:
        encoded = quote(entry["folder"], safe="")
        lines.append(
            f"- [{entry['title']}]({encoded}/README.md) "
            f"[{entry['category']} | {entry['status']} | {entry['repro_kind']}] — {entry['source_url']}"
        )
    lines.append("")
    return "\n".join(lines)


def write_catalog_files(root: Path, case_dirs: list[Path]) -> None:
    catalog = build_catalog(root, case_dirs)
    (root / "catalog.json").write_text(
        json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (root / "llms.txt").write_text(render_llms_txt(catalog), encoding="utf-8")


def check_catalog_files(root: Path, case_dirs: list[Path], report: Report) -> None:
    catalog = build_catalog(root, case_dirs)
    expected_json = json.dumps(catalog, indent=2, ensure_ascii=False) + "\n"
    expected_llms = render_llms_txt(catalog)
    stale: list[str] = []
    for filename, expected in (("catalog.json", expected_json), ("llms.txt", expected_llms)):
        path = root / filename
        if not path.is_file() or path.read_text(encoding="utf-8") != expected:
            stale.append(filename)
    if stale:
        report.add(
            "catalog-sync",
            "fail",
            f"out of date ({', '.join(stale)}); run: python3 scripts/validate.py --write-catalog",
        )
    else:
        # Also verify every case link in llms.txt parses cleanly without unencoded parentheses/spaces.
        broken_llms: list[str] = []
        in_cases = False
        for line in expected_llms.splitlines():
            if line.startswith("## Cases"):
                in_cases = True
                continue
            if not in_cases or not line.startswith("- ["):
                continue
            m = MD_LINK_RE.search(line)
            if not m:
                broken_llms.append(line[:60])
                continue
            target = unquote(m.group(1))
            if not (root / target).is_file():
                broken_llms.append(m.group(1))
        if broken_llms:
            report.add("catalog-sync", "fail", f"broken llms.txt case links: {', '.join(broken_llms[:5])}")
        else:
            report.add("catalog-sync", "pass", f"catalog.json and llms.txt in sync ({catalog['count']} cases)")


def check_visuals_sync(root: Path, report: Report) -> None:
    gen_script = root / "scripts" / "generate_visuals.py"
    if not gen_script.is_file():
        report.add("visuals-sync", "skip", "scripts/generate_visuals.py not found")
        return
    proc = subprocess.run(
        [sys.executable, str(gen_script), "--root", str(root), "--check"],
        capture_output=True,
        text=True,
        check=False,
    )
    detail = (proc.stdout or proc.stderr).strip()
    report.add("visuals-sync", "pass" if proc.returncode == 0 else "fail", detail)


def check_claims_audit(root: Path, report: Report) -> None:
    audit_script = root / "scripts" / "audit_claims.py"
    if not audit_script.is_file():
        report.add("claims-audit", "skip", "scripts/audit_claims.py not found")
        return
    proc = subprocess.run(
        [sys.executable, str(audit_script), "--root", str(root)],
        capture_output=True,
        text=True,
        check=False,
    )
    detail = (proc.stdout or proc.stderr).strip()
    report.add("claims-audit", "pass" if proc.returncode == 0 else "fail", detail)


def valid_date(value: object) -> bool:
    if not isinstance(value, str) or not DATE_RE.fullmatch(value):
        return False
    try:
        dt.date.fromisoformat(value)
    except ValueError:
        return False
    return True


def check_replications(root: Path, case_dirs: list[Path], report: Report) -> None:
    rep_dir = root / "replications"
    if not rep_dir.is_dir():
        return
    rep_files = sorted(rep_dir.glob("*.json"))
    valid_cases = {d.name for d in case_dirs}
    issues: list[str] = []
    required = {
        "case",
        "date",
        "verifier",
        "outcome",
        "environment",
        "command",
        "observed_output",
        "matches_baseline",
        "ai_assisted",
        "repo_commit",
    }
    allowed = required | {"notes", "run_url"}
    for path in rep_files:
        rel = path.relative_to(root)
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            issues.append(f"{rel}: invalid JSON ({exc})")
            continue
        if not isinstance(data, dict):
            issues.append(f"{rel}: root must be a JSON object")
            continue
        missing = sorted(required - set(data.keys()))
        extra = sorted(set(data.keys()) - allowed)
        if missing:
            issues.append(f"{rel}: missing fields {missing}")
        if extra:
            issues.append(f"{rel}: unknown fields {extra}")
        if not isinstance(data.get("case"), str) or data["case"] not in valid_cases:
            issues.append(f"{rel}: unknown case folder {data.get('case')!r}")
        if not valid_date(data.get("date")):
            issues.append(f"{rel}: date must be a valid YYYY-MM-DD calendar date")
        if not isinstance(data.get("repo_commit"), str) or not re.fullmatch(r"[0-9a-f]{40}", data["repo_commit"]):
            issues.append(f"{rel}: repo_commit must be a full git SHA")
        if "run_url" in data and (not isinstance(data["run_url"], str) or not RUN_URL_RE.fullmatch(data["run_url"])):
            issues.append(f"{rel}: run_url must be an HTTPS URL")
        if not isinstance(data.get("verifier"), str) or len(data["verifier"].strip()) < 2:
            issues.append(f"{rel}: verifier must be >=2 chars")
        if not isinstance(data.get("outcome"), str) or data["outcome"] not in VALID_REPLICATION_OUTCOMES:
            issues.append(f"{rel}: invalid outcome {data.get('outcome')!r}")
        env = data.get("environment")
        if not isinstance(env, dict):
            issues.append(f"{rel}: environment must be an object")
        else:
            env_req = {"os", "python", "packages"}
            env_allowed = env_req | {"hardware"}
            if not env_req.issubset(env.keys()) or not set(env.keys()).issubset(env_allowed):
                issues.append(f"{rel}: environment must have os, python, packages (and optional hardware)")
            elif any(not isinstance(env[k], str) or len(env[k].strip()) < 2 for k in env):
                issues.append(f"{rel}: environment values must be non-empty strings")
        if not isinstance(data.get("command"), str) or len(data["command"].strip()) < 2:
            issues.append(f"{rel}: command must be a non-empty string")
        if not isinstance(data.get("observed_output"), str) or len(data["observed_output"].strip()) < 10:
            issues.append(f"{rel}: observed_output must be >=10 chars")
        if not isinstance(data.get("matches_baseline"), bool):
            issues.append(f"{rel}: matches_baseline must be a boolean")
        if not isinstance(data.get("ai_assisted"), bool):
            issues.append(f"{rel}: ai_assisted must be a boolean")
        if "notes" in data and not isinstance(data["notes"], str):
            issues.append(f"{rel}: notes must be a string")
    if issues:
        report.add("replications", "fail", "; ".join(issues[:10]))
    else:
        report.add("replications", "pass", f"validated {len(rep_files)} independent replication records")


def check_findings_archive(root: Path, report: Report) -> None:
    findings_dir = root / "findings"
    if not findings_dir.is_dir():
        return
    archive_files = sorted(findings_dir.glob("*.json"))
    if not archive_files:
        report.add("papercve-findings", "pass", "validated 0 PaperCVE archive records")
        return
    scripts_dir = str(Path(__file__).resolve().parent)
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
    import papercve_bridge  # noqa: E402

    issues: list[str] = []
    for path in archive_files:
        _, errs = papercve_bridge.validate_archive_file(path, root=root)
        issues.extend(f"{path.relative_to(root)}: {e}" for e in errs)
    if issues:
        report.add("papercve-findings", "fail", "; ".join(issues[:10]))
    else:
        report.add("papercve-findings", "pass", f"validated {len(archive_files)} PaperCVE archive records")


def check_readme_sync(root: Path, report: Report) -> None:
    update_script = root / "scripts" / "update_readme.py"
    if not update_script.is_file():
        report.add("readme-sync", "skip", "scripts/update_readme.py not found")
        return
    proc = subprocess.run(
        [sys.executable, str(update_script), "--root", str(root), "--check"],
        capture_output=True,
        text=True,
        check=False,
    )
    detail = (proc.stdout or proc.stderr).strip()
    report.add("readme-sync", "pass" if proc.returncode == 0 else "fail", detail)


def run_validation(
    root: Path,
    only_case: str | None = None,
    run_torch: bool = False,
    strict_torch_diff: bool = False,
    check_catalog: bool = False,
    check_visuals: bool = False,
    audit_claims: bool = False,
    check_readme: bool = False,
) -> Report:
    report = Report()
    case_dirs = iter_case_dirs(root, only_case=only_case)
    scope_dirs = case_dirs if only_case else None
    all_files = collect_repo_files(root, scope_dirs=scope_dirs)

    md_files = [p for p in all_files if p.suffix.lower() == ".md"]
    py_files = [p for p in all_files if p.suffix.lower() == ".py"]

    check_case_structure(root, case_dirs, report)
    if not only_case:
        check_index_coverage(root, case_dirs, report)
        check_root_stdlib_scripts(root, report)
    check_markdown_links(root, md_files, report)
    check_python_syntax(root, py_files, report)
    check_data_files(root, all_files, report)
    check_hygiene(root, all_files, report)
    check_data_integrity(root, all_files, report)
    if not only_case:
        check_replications(root, case_dirs, report)
        check_findings_archive(root, report)

    manifest_paths = sorted(p for p in all_files if p.name == "case.json")
    if manifest_paths:
        check_manifests(root, manifest_paths, run_torch=run_torch, strict_torch_diff=strict_torch_diff, report=report)

    if check_visuals and not only_case:
        check_visuals_sync(root, report)

    if audit_claims and not only_case:
        check_claims_audit(root, report)

    if check_readme and not only_case:
        check_readme_sync(root, report)

    if check_catalog and not only_case and not report.errors:
        check_catalog_files(root, case_dirs, report)

    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Human-Slop-Papers repository and reproducers.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent, help="Repository root.")
    parser.add_argument("--case", type=str, default=None, help="Validate a single top-level case folder.")
    parser.add_argument("--run-torch", action="store_true", help="Also execute torch-cpu case.json reproducers.")
    parser.add_argument(
        "--strict-torch-diff",
        action="store_true",
        help="Fail when torch-cpu deterministic outputs differ from saved baselines.",
    )
    parser.add_argument("--write-catalog", action="store_true", help="Regenerate catalog.json and llms.txt.")
    parser.add_argument("--check-catalog", action="store_true", help="Fail if catalog.json or llms.txt is stale.")
    parser.add_argument("--check-visuals", action="store_true", help="Fail if any verification.svg differs from scripts/generate_visuals.py.")
    parser.add_argument("--audit-claims", action="store_true", help="Run scripts/audit_claims.py (SHA-256 checksums + raw numeric claim assertions).")
    parser.add_argument("--check-readme", action="store_true", help="Fail if auto-generated README.md/README.en.md blocks are out of date.")
    parser.add_argument("--json-report", type=Path, default=None, help="Write machine-readable JSON report.")
    parser.add_argument("--markdown-summary", type=Path, default=None, help="Write Markdown summary table.")
    args = parser.parse_args(argv)

    root = args.root.resolve()
    if args.write_catalog:
        case_dirs = iter_case_dirs(root)
        write_catalog_files(root, case_dirs)
        print(f"Updated catalog.json and llms.txt ({len(case_dirs)} cases)")
        return 0

    try:
        report = run_validation(
            root=root,
            only_case=args.case,
            run_torch=args.run_torch,
            strict_torch_diff=args.strict_torch_diff,
            check_catalog=args.check_catalog,
            check_visuals=args.check_visuals,
            audit_claims=args.audit_claims,
            check_readme=args.check_readme,
        )
    except FileNotFoundError as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1

    for check in report.checks:
        print(f"[{check.status.upper():4s}] {check.name}: {check.details}")

    if args.json_report:
        args.json_report.write_text(
            json.dumps(
                {
                    "ok": not report.errors,
                    "checks": [asdict(c) for c in report.checks],
                    "errors": report.errors,
                    "warnings": report.warnings,
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )

    if args.markdown_summary:
        args.markdown_summary.write_text(render_markdown_summary(report), encoding="utf-8")

    return 1 if report.errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
