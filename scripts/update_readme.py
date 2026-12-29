#!/usr/bin/env python3
"""Update auto-generated stats, dropdown sections, and case metadata across READMEs."""

from __future__ import annotations

import argparse
import collections
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote, urlparse

if __package__:
    from .audit_claims import collect_evidence_files
else:
    from audit_claims import collect_evidence_files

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

STATS_START = "<!-- AUTO-STATS:START -->"
STATS_END = "<!-- AUTO-STATS:END -->"
CATALOG_START = "<!-- AUTO-CATALOG:START -->"
CATALOG_END = "<!-- AUTO-CATALOG:END -->"
SECTIONS_START = "<!-- AUTO-SECTIONS:START -->"
SECTIONS_END = "<!-- AUTO-SECTIONS:END -->"
REPLICATIONS_START = "<!-- AUTO-REPLICATIONS:START -->"
REPLICATIONS_END = "<!-- AUTO-REPLICATIONS:END -->"
CASE_META_START = "<!-- AUTO-CASE-META:START -->"
CASE_META_END = "<!-- AUTO-CASE-META:END -->"
CASE_DETAILS_START = "<!-- AUTO-CASE-DETAILS:START -->"
CASE_DETAILS_END = "<!-- AUTO-CASE-DETAILS:END -->"

DEFAULT_SECTIONS = [
    {"key": "norm_opt", "ja": "正規化・損失・最適化", "en": "Normalization, Loss, and Optimization"},
    {"key": "attn_sae", "ja": "Attention・位置表現・適応・拡散・SAE", "en": "Attention, Positional Encoding, Adaptation, Diffusion, and SAE"},
    {"key": "multimodal", "ja": "マルチモーダル・音声", "en": "Multimodal and Audio"},
    {"key": "cache_gen", "ja": "キャッシュ・マスク・SSM・生成", "en": "Caching, Masking, SSM, and Generation"},
    {"key": "moe_rl", "ja": "MoE・学習処理・RL", "en": "MoE, Training, and RL"},
    {"key": "bench", "ja": "ベンチマーク・採点", "en": "Benchmarks and Scoring"},
    {"key": "tables", "ja": "公開論文の掲載表・算術フォレンジック", "en": "Published Paper Tables and Arithmetic Forensics"},
]

CATEGORY_DEFAULT_SECTION = {
    "numerics": "norm_opt",
    "math": "norm_opt",
    "implementation": "cache_gen",
    "benchmark": "bench",
}

CATEGORY_JA = {
    "implementation": "実装",
    "benchmark": "ベンチマーク・表",
    "math": "数式・証明",
    "numerics": "数値計算",
}

KNOWN_STATUSES = frozenset({"upstream-reported", "known-limitation", "upstream-fixed"})
KNOWN_STATUS_ORDER = ("upstream-reported", "known-limitation", "upstream-fixed")

STATUS_JA = {
    "unreported": "未確認（未報告候補）",
    "upstream-reported": "既報・関連Issueあり",
    "upstream-fixed": "後版で修正済",
    "mathematical-property": "数理的性質",
    "known-limitation": "既知の制約",
}

STATUS_SHORT_JA = {
    "unreported": "未確認",
    "upstream-reported": "既報",
    "upstream-fixed": "後版で修正済",
    "mathematical-property": "数理的性質",
    "known-limitation": "既知の制約",
}

STATUS_EN = {
    "unreported": "unconfirmed / unreported candidate",
    "upstream-reported": "related upstream issue",
    "upstream-fixed": "fixed in later version",
    "mathematical-property": "mathematical property",
    "known-limitation": "known limitation",
}

STATUS_SHORT_EN = {
    "unreported": "unconfirmed",
    "upstream-reported": "upstream issue",
    "upstream-fixed": "fixed later",
    "mathematical-property": "math property",
    "known-limitation": "known limitation",
}

VERDICT_DISPLAY_JA = {
    "impl-mismatch-proven": "実装仕様の相違候補",
    "benchmark-bug-proven": "採点・表の相違候補",
    "counterexample-proven": "数式・証明の反例候補",
    "numeric-boundary-proven": "数値境界の挙動候補",
}

VERDICT_DISPLAY_EN = {
    "impl-mismatch-proven": "candidate impl mismatch",
    "benchmark-bug-proven": "candidate bench/table mismatch",
    "counterexample-proven": "candidate counterexample",
    "numeric-boundary-proven": "candidate numeric boundary",
}

SEVERITY_LEVELS = ("critical", "high", "medium", "low")
SEVERITY_ORDER = {level: idx for idx, level in enumerate(SEVERITY_LEVELS)}
SEVERITY_LABEL = {"critical": "Critical", "high": "High", "medium": "Medium", "low": "Low"}


def is_known_status(status: str) -> bool:
    """Return True if a case status represents known, reported, or fixed items."""
    return status in KNOWN_STATUSES


def resolve_severity(case: dict, case_meta: dict | None = None) -> str:
    """Resolve case severity from case.json, readme_sections.json, or deterministic fallback."""
    folder = case.get("_folder", "")
    if "severity" in case:
        raw = case["severity"]
    elif case_meta and "severity" in case_meta.get(folder, {}):
        raw = case_meta[folder]["severity"]
    else:
        return "high" if case.get("category") in {"implementation", "benchmark"} else "medium"
    if not isinstance(raw, str) or raw not in SEVERITY_ORDER:
        raise ValueError(f"invalid severity {raw!r} for case {folder or case.get('title', '?')}")
    return raw


def format_severity_badge(level: str) -> str:
    label = SEVERITY_LABEL[level]
    if level == "critical":
        return f"**`[{label}]`**"
    return f"`[{label}]`"


def format_severity_cell(level: str) -> str:
    label = SEVERITY_LABEL[level]
    if level == "critical":
        return f"**`{label}`**"
    return f"`{label}`"


def encode_folder(name: str) -> str:
    return quote(name, safe="")


def load_section_meta(root: Path) -> dict:
    meta_path = root / "scripts" / "readme_sections.json"
    if meta_path.is_file():
        return json.loads(meta_path.read_text(encoding="utf-8"))
    return {"sections": DEFAULT_SECTIONS, "cases": {}}


def extract_bold_summary(readme_path: Path) -> str:
    if not readme_path.is_file():
        return ""
    text = readme_path.read_text(encoding="utf-8")
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("**") and s.endswith("**") and len(s) > 4:
            return s[2:-2].strip()
    return ""


def load_cases(root: Path) -> list[dict]:
    cases: list[dict] = []
    for path in sorted(root.iterdir()):
        if not path.is_dir() or path.name in SYSTEM_DIRS or path.name.startswith("."):
            continue
        manifest = path / "case.json"
        if not manifest.is_file():
            continue
        data = json.loads(manifest.read_text(encoding="utf-8"))
        data["_folder"] = path.name
        data["_bold_ja"] = extract_bold_summary(path / "README.md")
        cases.append(data)
    return cases


def load_replications(root: Path) -> list[dict]:
    rep_dir = root / "replications"
    if not rep_dir.is_dir():
        return []
    records: list[dict] = []
    for path in sorted(rep_dir.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        data["_file"] = path.name
        records.append(data)
    return records


def compute_counts(root: Path, cases: list[dict], replications: list[dict], meta: dict | None = None) -> dict:
    case_meta = (meta or {}).get("cases", {})
    cats = collections.Counter(c["category"] for c in cases)
    severities = collections.Counter(resolve_severity(c, case_meta) for c in cases)
    statuses = collections.Counter(c["status"] for c in cases)
    repros = collections.Counter(c["repro"]["kind"] for c in cases)
    verdicts = collections.Counter(c["verdict"]["result"] for c in cases)
    formal_status = collections.Counter(c["verdict"].get("formal_status", "empirical-only") for c in cases)
    rep_outcomes = collections.Counter(r["outcome"] for r in replications)
    known_total = sum(1 for c in cases if is_known_status(c["status"]))
    active_total = len(cases) - known_total
    lean_files = sorted((root / "formal" / "lean").rglob("*.lean")) if (root / "formal" / "lean").is_dir() else []
    rocq_files = sorted((root / "formal" / "rocq").rglob("*.v")) if (root / "formal" / "rocq").is_dir() else []
    z3_cases = sum(1 for c in cases if c["verdict"].get("formal_z3"))
    z3_script = root / "formal" / "z3" / "verify_all.py"
    if z3_script.is_file():
        z3_text = z3_script.read_text(encoding="utf-8")
        z3_topics = len(re.findall(r"^\s*#\s*\d+\.\s+", z3_text, re.MULTILINE))
        z3_checks = len(re.findall(r"^\s*check_(?:sat|valid)\(", z3_text, re.MULTILINE))
    else:
        z3_topics = 0
        z3_checks = 0
    linked_lean = sum(1 for c in cases if c["verdict"].get("formal_lean"))
    linked_rocq = sum(1 for c in cases if c["verdict"].get("formal_rocq"))
    return {
        "total": len(cases),
        "active_total": active_total,
        "known_total": known_total,
        "checksums": len(collect_evidence_files(root)),
        "cats": cats,
        "severities": severities,
        "statuses": statuses,
        "repros": repros,
        "verdicts": verdicts,
        "formal_status": formal_status,
        "lean_files": len(lean_files),
        "rocq_files": len(rocq_files),
        "linked_lean": linked_lean,
        "linked_rocq": linked_rocq,
        "z3_cases": z3_cases,
        "z3_topics": z3_topics,
        "z3_checks": z3_checks,
        "replications_total": len(replications),
        "rep_outcomes": rep_outcomes,
        "replicated_cases": len({r["case"] for r in replications}),
    }


def esc_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ").strip()


MARKER_TOKEN_RE = re.compile(r"<!--\s*AUTO-|AUTO-(?:STATS|CATALOG|SECTIONS|REPLICATIONS|CASE-META|CASE-DETAILS):")
INLINE_ESCAPE_RE = re.compile(r"([\\*_[\]~<>])")
CODE_SPAN_RE = re.compile(r"(`+)(.+?)\1")


def _escape_plain_segment(segment: str) -> str:
    def _sub(match: re.Match[str]) -> str:
        ch = match.group(1)
        if ch == "<":
            return "&lt;"
        if ch == ">":
            return "&gt;"
        return "\\" + ch

    return INLINE_ESCAPE_RE.sub(_sub, segment)


def escape_markdown_inline(text: str) -> str:
    """Escape raw inline Markdown/HTML metacharacters outside code spans and reject markers."""
    normalized = re.sub(r"\s*\r?\n\s*", " ", text).strip()
    if MARKER_TOKEN_RE.search(normalized):
        raise ValueError("auto-generated field must not contain AUTO-* marker tokens")
    parts: list[str] = []
    pos = 0
    for match in CODE_SPAN_RE.finditer(normalized):
        if match.start() > pos:
            parts.append(_escape_plain_segment(normalized[pos:match.start()]))
        parts.append(match.group(0))
        pos = match.end()
    if pos < len(normalized):
        parts.append(_escape_plain_segment(normalized[pos:]))
    return "".join(parts)


def format_known_breakdown(items: list[dict], lang: str) -> str:
    """Summarize counts of known statuses in a fixed order."""
    cnt = collections.Counter(c["status"] for c in items)
    labels = STATUS_SHORT_JA if lang == "ja" else STATUS_SHORT_EN
    parts = [f"{labels[st]} {cnt[st]}" for st in KNOWN_STATUS_ORDER if cnt[st]]
    return " / ".join(parts)


def render_stats_block(counts: dict, lang: str) -> str:
    c = counts
    sev = c["severities"]
    stdlib_total = c["repros"]["stdlib"] + c["repros"]["root-stdlib"]
    if lang == "ja":
        lines = [
            "| 項目 | 件数・内訳 |",
            "|---|---|",
            "| 作成・確認状況 | **AI による自動作成のみ（人手レビュー未実施）** |",
            f"| 収録件数（優先／既知の区分） | 全 **{c['total']} 件** — 未確認・数理的性質 **{c['active_total']} 件**（本文表示） / 既知・既報・修正済 **{c['known_total']} 件**（ドロップダウン格納） |",
            f"| 区分内訳 | 実装 {c['cats']['implementation']} / ベンチマーク・表 {c['cats']['benchmark']} / 数式・証明 {c['cats']['math']} / 数値計算 {c['cats']['numerics']} |",
            f"| AI 仮影響度（参考目安） | **`Critical`**: **{sev['critical']}** / `High`: **{sev['high']}** / `Medium`: **{sev['medium']}** / `Low`: **{sev['low']}** |",
            f"| 機械チェック済み証明 | Lean 4 連携 **{c['formal_status']['lean4-verified']}** 件 / スクリプト中心 {c['formal_status']['empirical-only']} 件（Lean 4: {c['lean_files']}・Rocq: {c['rocq_files']}・Z3: {c['z3_topics']} テーマ {c['z3_checks']} 検査） |",
            f"| 再現環境 | Python 標準ライブラリのみ {stdlib_total} / PyTorch CPU {c['repros']['torch-cpu']} / 外部パッケージ・データ要 {c['repros']['external-data']} |",
            f"| 上流状況の内訳 | 未確認 {c['statuses']['unreported']} / 数理的性質 {c['statuses']['mathematical-property']} / 既報（関連 Issue あり） {c['statuses']['upstream-reported']} / 既知の制約 {c['statuses']['known-limitation']} / 後版で修正済 {c['statuses']['upstream-fixed']} |",
            f"| 独立追試ログ ([`replications/`](replications/README.md)) | **{c['replications_total']} 件**（{c['replicated_cases']} ケース：再現 {c['rep_outcomes']['reproduced']} / 一部再現 {c['rep_outcomes']['partial']} / 非再現 {c['rep_outcomes']['not-reproduced']} / 修正済 {c['rep_outcomes']['upstream-fixed']}） |",
            "",
            "<details>",
            "<summary>AI 仮影響度ランクの目安（人手未確認・断定ではありません）</summary>",
            "",
            "> このランク（`Critical` / `High` / `Medium` / `Low`）は **AI が自動で付けた参考目安**であり、人間による確認は入っていません。「仮に最小再現条件どおりの挙動が起きる場合に想定される技術的影響の大きさ」を示すもので、欠陥の断定・実運用での発生頻度・研究不正の評価ではありません。",
            "",
            "| 仮影響度 | 目安 |",
            "|---|---|",
            "| **`Critical`** | 警告なしに計算・メモリ・KV キャッシュが壊れ得る、更新・採点方向が反転し得る、文書間で情報が漏れ得る、または主要定理・主要アルゴリズム式に反例候補がある |",
            "| `High` | 主要な機能・マスク・キャッシュ・評価ハーネス、または論文の主要式・掲載表に仕様不一致や数値不整合の可能性がある |",
            "| `Medium` | 低精度丸め・特定のオプション組合せ・境界条件・局所的な表の数値ずれ・付録の証明ステップの不整合など、条件付きで生じ得る |",
            "| `Low` | 既知の理論的境界や docstring・表記の食い違いなど、限定的な注記にとどまる可能性がある |",
            "",
            "</details>",
        ]
    else:
        lines = [
            "| Metric | Count / Breakdown |",
            "|---|---|",
            "| Authorship & review | **AI-generated only (not human-reviewed)** |",
            f"| Entries (primary vs. known) | **{c['total']} total** — **{c['active_total']}** unconfirmed leads & math properties (shown inline) / **{c['known_total']}** known, reported, or fixed (collapsed into dropdowns) |",
            f"| Categories | implementation {c['cats']['implementation']} / benchmark & tables {c['cats']['benchmark']} / math & proofs {c['cats']['math']} / numerics {c['cats']['numerics']} |",
            f"| Tentative AI impact tier | **`Critical`**: **{sev['critical']}** / `High`: **{sev['high']}** / `Medium`: **{sev['medium']}** / `Low`: **{sev['low']}** |",
            f"| Machine-checked proofs | Lean 4 linked **{c['formal_status']['lean4-verified']}** / script-only {c['formal_status']['empirical-only']} (Lean 4: {c['lean_files']} files, Rocq: {c['rocq_files']} files, Z3: {c['z3_topics']} topics / {c['z3_checks']} checks) |",
            f"| Reproducer setup | Python stdlib only {stdlib_total} / PyTorch CPU {c['repros']['torch-cpu']} / external packages or data {c['repros']['external-data']} |",
            f"| Status breakdown | unconfirmed {c['statuses']['unreported']} / math property {c['statuses']['mathematical-property']} / upstream issue {c['statuses']['upstream-reported']} / known limitation {c['statuses']['known-limitation']} / fixed later {c['statuses']['upstream-fixed']} |",
            f"| Independent replications ([`replications/`](replications/README.md)) | **{c['replications_total']}** ({c['replicated_cases']} cases: reproduced {c['rep_outcomes']['reproduced']} / partial {c['rep_outcomes']['partial']} / not reproduced {c['rep_outcomes']['not-reproduced']} / fixed {c['rep_outcomes']['upstream-fixed']}) |",
            "",
            "<details>",
            "<summary>Tentative AI impact tier rubric (not human-reviewed, not definitive)</summary>",
            "",
            "> These tiers (`Critical` / `High` / `Medium` / `Low`) were **assigned automatically by AI without human review**. They estimate potential technical impact *if* a candidate behavior holds as modeled; they are not confirmed defect ratings, real-world frequency estimates, or misconduct claims.",
            "",
            "| Tier | Indicative Criteria |",
            "|---|---|",
            "| **`Critical`** | Potential silent computation, memory, or KV-cache corruption; possible update, rejection, or scoring reversal; potential cross-document leakage; or candidate counterexample to a headline theorem or core algorithm equation |",
            "| `High` | Potential specification mismatch, mismatched or failing feature/mask/cache/scorer path, or notable discrepancy in a headline equation or table |",
            "| `Medium` | Conditional precision/rounding behavior, narrow option interaction, localized table discrepancy, or possible appendix proof-step gap |",
            "| `Low` | Known theoretical boundary caveat, potential docstring or notation mismatch, or narrow specification note |",
            "",
            "</details>",
        ]
    return "\n".join([STATS_START, *lines, STATS_END])


def format_rep_cell(reps: list[dict]) -> str:
    if not reps:
        return "—"
    cnt = collections.Counter(r["outcome"] for r in reps)
    parts: list[str] = []
    if cnt["reproduced"]:
        parts.append(f"{cnt['reproduced']} reproduced")
    if cnt["partial"]:
        parts.append(f"{cnt['partial']} partial")
    if cnt["not-reproduced"]:
        parts.append(f"{cnt['not-reproduced']} not-repro")
    if cnt["upstream-fixed"]:
        parts.append(f"{cnt['upstream-fixed']} fixed")
    return " / ".join(parts)


def render_catalog_table(
    cases: list[dict],
    by_case: dict[str, list[dict]],
    lang: str,
    case_meta: dict,
    summary: str,
) -> list[str]:
    if lang == "ja":
        header = "| # | 仮影響度 | ケース | 区分 | 機械分類 | 形式チェック | 追試 | 再現環境 | 状況 |"
    else:
        header = "| # | Tentative Tier | Case | Category | Auto Class | Formal Check | Replications | Repro | Status |"

    rows = [
        "<details>",
        f"<summary>{summary}</summary>",
        "",
        header,
        "|---:|---|---|---|---|---|---|---|---|",
    ]
    for idx, c in enumerate(cases, 1):
        folder_url = encode_folder(c["_folder"])
        title = esc_cell(c["title"])
        sev_cell = format_severity_cell(resolve_severity(c, case_meta))
        v = c["verdict"]
        formal_links: list[str] = []
        if v.get("formal_lean"):
            formal_links.append(f"[Lean]({v['formal_lean']})")
        if v.get("formal_rocq"):
            formal_links.append(f"[Rocq]({v['formal_rocq']})")
        if v.get("formal_z3"):
            formal_links.append("[Z3](formal/z3/verify_all.py)")
        formal_cell = " · ".join(formal_links) if formal_links else ("スクリプト中心" if lang == "ja" else "script-only")
        rep_cell = format_rep_cell(by_case.get(c["_folder"], []))
        verdict_cell = (
            VERDICT_DISPLAY_JA.get(v["result"], v["result"])
            if lang == "ja"
            else VERDICT_DISPLAY_EN.get(v["result"], v["result"])
        )
        status_cell = (
            STATUS_SHORT_JA.get(c["status"], c["status"])
            if lang == "ja"
            else STATUS_SHORT_EN.get(c["status"], c["status"])
        )
        rows.append(
            f"| {idx} | {sev_cell} | [{title}]({folder_url}/) | `{c['category']}` | {verdict_cell} | {formal_cell} | {rep_cell} | `{c['repro']['kind']}` | {status_cell} |"
        )
    rows.extend(["", "</details>"])
    return rows


def render_catalog_block(cases: list[dict], replications: list[dict], lang: str, meta: dict | None = None) -> str:
    case_meta = (meta or {}).get("cases", {})
    by_case: dict[str, list[dict]] = collections.defaultdict(list)
    for r in replications:
        by_case[r["case"]].append(r)

    ordered = sorted(cases, key=lambda c: (SEVERITY_ORDER[resolve_severity(c, case_meta)], c["_folder"]))
    active_cases = [c for c in ordered if not is_known_status(c["status"])]
    known_cases = [c for c in ordered if is_known_status(c["status"])]

    blocks: list[str] = [CATALOG_START]
    if active_cases:
        summary = (
            f"未確認候補・数理的性質の一覧表（{len(active_cases)} 件・AI 仮影響度順・人手未確認）"
            if lang == "ja"
            else f"Table of unconfirmed leads & mathematical properties ({len(active_cases)} entries, sorted by tentative AI tier)"
        )
        blocks.extend(render_catalog_table(active_cases, by_case, lang, case_meta, summary))
    if known_cases:
        if active_cases:
            blocks.append("")
        breakdown = format_known_breakdown(known_cases, lang)
        summary = (
            f"既知・既報・後版で修正済の一覧表（{len(known_cases)} 件：{breakdown}）"
            if lang == "ja"
            else f"Table of known, upstream-reported, or fixed entries ({len(known_cases)}: {breakdown})"
        )
        blocks.extend(render_catalog_table(known_cases, by_case, lang, case_meta, summary))
    if not active_cases and not known_cases:
        blocks.append("_No entries yet._")
    blocks.append(CATALOG_END)
    return "\n".join(blocks)


def render_replications_table(replications: list[dict]) -> str:
    if not replications:
        return "\n".join([REPLICATIONS_START, "_No independent replication logs recorded yet._", REPLICATIONS_END])
    lines = [
        REPLICATIONS_START,
        "| Date | Verifier | Case | Outcome | Environment | Baseline Match | Log |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in sorted(replications, key=lambda x: (x["date"], x["_file"]), reverse=True):
        case_url = "../" + encode_folder(r["case"]) + "/"
        env = r["environment"]
        env_s = esc_cell(f"{env['os']} / Py {env['python']} / {env['packages']}")
        match_s = "yes" if r["matches_baseline"] else "diff"
        lines.append(
            f"| `{r['date']}` | `{esc_cell(r['verifier'])}` | [{esc_cell(r['case'])}]({case_url}) | `{r['outcome']}` | {env_s} | `{match_s}` | [{r['_file']}]({r['_file']}) |"
        )
    lines.append(REPLICATIONS_END)
    return "\n".join(lines)


PAPER_SUBSECTIONS = [
    {"key": "paper_math", "ja": "数式・定理・証明の反例候補", "en": "Candidate Equation, Theorem, and Proof Counterexamples"},
    {"key": "paper_tables", "ja": "公開論文の掲載表・数値の整合性候補", "en": "Candidate Paper Table and Arithmetic Discrepancies"},
    {"key": "paper_numerics", "ja": "数値計算の境界挙動候補", "en": "Candidate Numerical Precision & Boundary Behaviors"},
]

HARNESS_BENCH_FOLDERS = frozenset({
    "BIG-Bench Hard（lm-eval-harnessのbbh_cot_fewshot抽出切り詰め）",
    "EvalPlus（Mbpp 164・295の恒真式パス）",
    "Instruction-Following Evaluation for Large Language Models",
    "LiveCodeBench（入力エコー除外による分母縮小・pass@k未ガード）",
    "LongBench： A Bilingual, Multitask Benchmark for Long Context Understanding",
    "MMLU-Pro： A More Robust and Challenging Multi-Task Language Understanding Benchmark",
    "RULER： What's the Real Context Size of Your Long-Context Language Models？",
    "SimpleQA（openai simple-evalsの判定反転）",
})


def classify_top_group(case: dict, case_meta: dict) -> tuple[str, str | None]:
    """Split cases into two top-level groups: paper-level errors vs implementation/harness bugs."""
    cat = case["category"]
    folder = case["_folder"]
    m = case_meta.get(folder, {})
    if cat == "math":
        return ("paper", "paper_math")
    if cat == "numerics":
        return ("paper", "paper_numerics")
    if cat == "benchmark":
        if m.get("section") == "tables":
            return ("paper", "paper_tables")
        if folder not in HARNESS_BENCH_FOLDERS and "arxiv.org" in case.get("source_url", ""):
            return ("paper", "paper_tables")
        return ("impl", "bench")
    return ("impl", None)


def render_case_bullet(c: dict, case_meta: dict, lang: str) -> str:
    folder = c["_folder"]
    folder_url = encode_folder(folder)
    m = case_meta.get(folder, {})
    v = c["verdict"]
    sev_badge = format_severity_badge(resolve_severity(c, case_meta))
    badges: list[str] = []
    if v.get("formal_lean"):
        badges.append("Lean 4")
    if v.get("formal_rocq"):
        badges.append("Rocq")
    if v.get("formal_z3"):
        badges.append("Z3")
    if lang == "ja":
        badges.append(STATUS_SHORT_JA.get(c["status"], c["status"]))
        label = m.get("label_ja") or c["title"]
        summary = m.get("summary_ja") or c["_bold_ja"] or v["false_statement"]
        badge_str = f"（{' · '.join(badges)}）"
    else:
        badges.append(STATUS_SHORT_EN.get(c["status"], c["status"]))
        label = m.get("label_en") or c["title"]
        summary = m.get("summary_en") or v["false_statement"]
        badge_str = f" ({' · '.join(badges)})"
    return f"- {sev_badge} [{label}]({folder_url}/){badge_str} — {summary}"


def render_subsection(title: str, items: list[dict], case_meta: dict, lang: str) -> list[str]:
    ordered = sorted(items, key=lambda c: (SEVERITY_ORDER[resolve_severity(c, case_meta)], c["_folder"]))
    primary = [c for c in ordered if not is_known_status(c["status"])]
    known = [c for c in ordered if is_known_status(c["status"])]

    if known:
        sub_heading = (
            f"### {title}（未確認・数理的性質 {len(primary)} / 既知・既報・修正済 {len(known)}）"
            if lang == "ja"
            else f"### {title} ({len(primary)} active / {len(known)} known)"
        )
    else:
        sub_heading = f"### {title}（{len(primary)}）" if lang == "ja" else f"### {title} ({len(primary)})"

    lines = [sub_heading, ""]
    if primary:
        lines.extend(render_case_bullet(c, case_meta, lang) for c in primary)
        lines.append("")
    elif known:
        note = (
            "_未確認候補はありません。既知・既報・修正済の項目は下のドロップダウンにまとめています。_"
            if lang == "ja"
            else "_No unconfirmed leads in this subsection; known, reported, or fixed entries are grouped below._"
        )
        lines.extend([note, ""])

    if known:
        breakdown = format_known_breakdown(known, lang)
        summary = (
            f"既知・既報・修正済（{len(known)} 件：{breakdown}）"
            if lang == "ja"
            else f"Known, upstream-reported, or fixed ({len(known)}: {breakdown})"
        )
        lines.extend(["<details>", f"<summary>{summary}</summary>", ""])
        lines.extend(render_case_bullet(c, case_meta, lang) for c in known)
        lines.extend(["", "</details>", ""])
    return lines


def render_sections_block(cases: list[dict], meta: dict, lang: str) -> str:
    sections = meta.get("sections", DEFAULT_SECTIONS)
    case_meta = meta.get("cases", {})
    impl_sections = [s for s in sections if s["key"] != "tables"]
    valid_impl_keys = {s["key"] for s in impl_sections}

    paper_grouped: dict[str, list[dict]] = {s["key"]: [] for s in PAPER_SUBSECTIONS}
    impl_grouped: dict[str, list[dict]] = {s["key"]: [] for s in impl_sections}

    for c in cases:
        group, forced_sub = classify_top_group(c, case_meta)
        if group == "paper":
            paper_grouped[forced_sub or "paper_math"].append(c)
        else:
            m = case_meta.get(c["_folder"], {})
            sec_key = forced_sub or m.get("section")
            if sec_key not in valid_impl_keys:
                sec_key = CATEGORY_DEFAULT_SECTION.get(c["category"], impl_sections[0]["key"])
                if sec_key not in valid_impl_keys:
                    sec_key = impl_sections[0]["key"]
            impl_grouped[sec_key].append(c)

    paper_all = [c for items in paper_grouped.values() for c in items]
    impl_all = [c for items in impl_grouped.values() for c in items]
    paper_total = len(paper_all)
    impl_total = len(impl_all)

    lines = [SECTIONS_START]

    if paper_total:
        paper_known = sum(1 for c in paper_all if is_known_status(c["status"]))
        paper_active = paper_total - paper_known
        lines.append('<a id="paper-cases"></a>')
        lines.append("")
        top_heading = (
            f"## 1. 論文の数式・表に関する確認候補（全 {paper_total} 件）"
            if lang == "ja"
            else f"## 1. Candidate Paper-Level Discrepancies ({paper_total} total)"
        )
        section_note = (
            f"> _未確認・数理的性質 **{paper_active} 件**を本文に表示し、既知・既報・後版で修正済 **{paper_known} 件**は各小節のドロップダウンに格納しています。すべて AI 作成・人手未確認の候補ですので、原典と再現コードをご確認ください。_"
            if lang == "ja"
            else f"> _Showing **{paper_active}** unconfirmed leads & math properties inline; **{paper_known}** known, reported, or fixed items are collapsed per subsection. All summaries and tiers are AI-generated without human review._"
        )
        lines.extend([top_heading, "", section_note, ""])
        for sec in PAPER_SUBSECTIONS:
            items = paper_grouped[sec["key"]]
            if not items:
                continue
            lines.extend(render_subsection(sec["ja"] if lang == "ja" else sec["en"], items, case_meta, lang))

    if impl_total:
        impl_known = sum(1 for c in impl_all if is_known_status(c["status"]))
        impl_active = impl_total - impl_known
        lines.append('<a id="impl-cases"></a>')
        lines.append("")
        top_heading = (
            f"## 2. 公開実装・評価ハーネスに関する確認候補（全 {impl_total} 件）"
            if lang == "ja"
            else f"## 2. Candidate Implementation & Evaluation Harness Discrepancies ({impl_total} total)"
        )
        section_note = (
            f"> _未確認・数理的性質 **{impl_active} 件**を本文に表示し、既知・既報・後版で修正済 **{impl_known} 件**は各小節のドロップダウンに格納しています。いずれも対象バージョン依存の確認候補（AI 作成・人手未確認）です。_"
            if lang == "ja"
            else f"> _Showing **{impl_active}** unconfirmed leads inline; **{impl_known}** known, reported, or fixed items are collapsed per subsection. All entries are AI-generated without human review; verify pinned versions yourself._"
        )
        lines.extend([top_heading, "", section_note, ""])
        for sec in impl_sections:
            items = impl_grouped[sec["key"]]
            if not items:
                continue
            lines.extend(render_subsection(sec["ja"] if lang == "ja" else sec["en"], items, case_meta, lang))

    while lines and lines[-1] == "":
        lines.pop()
    lines.append(SECTIONS_END)
    return "\n".join(lines)


def format_upstream_link(url: str, idx: int) -> str:
    """Create a concise readable markdown link label for an upstream URL."""
    parsed = urlparse(url)
    m = re.search(r"/([^/]+)/(issues|pull)/(\d+)", parsed.path)
    if parsed.netloc == "github.com" and m:
        kind = "PR" if m.group(2) == "pull" else "Issue"
        return f"[{m.group(1)} {kind} #{m.group(3)}]({url})"
    m_arxiv = re.search(r"/(?:abs|pdf)/([0-9]+\.[0-9]+(?:v\d+)?)", parsed.path)
    if "arxiv.org" in parsed.netloc and m_arxiv:
        return f"[arXiv:{m_arxiv.group(1)}]({url})"
    host = parsed.netloc or f"link {idx}"
    return f"[{host} ({idx})]({url})"


def render_case_meta_block(case: dict, case_meta: dict) -> str:
    """Render the auto-synced top summary card for a case README."""
    v = case["verdict"]
    sev_cell = format_severity_cell(resolve_severity(case, case_meta))
    cat_label = f"{CATEGORY_JA.get(case['category'], case['category'])} (`{case['category']}`)"
    status_label = STATUS_JA.get(case["status"], case["status"])
    repro_kind = f"`{case['repro']['kind']}`"
    pinned_ref = f"`{esc_cell(case['pinned_ref'])}`"

    formal_links: list[str] = []
    if v.get("formal_lean"):
        formal_links.append(f"[Lean 4](../{v['formal_lean']})")
    if v.get("formal_rocq"):
        formal_links.append(f"[Rocq](../{v['formal_rocq']})")
    if v.get("formal_z3"):
        formal_links.append("[Z3](../formal/z3/verify_all.py)")
    formal_cell = " · ".join(formal_links) if formal_links else "スクリプト中心"

    lines = [
        CASE_META_START,
        "| 区分 | AI 仮影響度 | 状況 | 再現環境 | 形式検証 | 対象版・参照元 |",
        "|---|---|---|---|---|---|",
        f"| {cat_label} | {sev_cell} | {status_label} | {repro_kind} | {formal_cell} | {pinned_ref} |",
    ]

    if is_known_status(case["status"]):
        upstream = case.get("upstream_links", [])
        note_head = {
            "upstream-reported": "既報・関連 Issue あり",
            "known-limitation": "既知の制約・議論あり",
            "upstream-fixed": "後版で修正済",
        }[case["status"]]
        if case["status"] == "upstream-reported" and not upstream:
            note_body = "このケースは既報または関連議論がある項目として分類されています。"
        else:
            note_body = {
                "upstream-reported": "このケースは上流リポジトリや先行議論で関連報告が確認されている既知の項目です。",
                "known-limitation": "このケースは論文・実装上の既知の制約または先行研究で議論されている性質です。",
                "upstream-fixed": "このケースは後続バージョンで修正または条件が補完されています（記録は対象版時点の検証です）。",
            }[case["status"]]
        if upstream:
            formatted = " · ".join(format_upstream_link(u, i) for i, u in enumerate(upstream, 1))
            note_body += f" 関連リンク: {formatted}"
        lines.extend([
            "",
            "> [!NOTE]",
            f"> **{note_head}:** {note_body}",
        ])

    lines.append(CASE_META_END)
    return "\n".join(lines)


def render_case_details_block(case: dict) -> str:
    """Render collapsible machine-readable verdict and evidence details for a case README."""
    v = case["verdict"]
    ev = case["evidence"]
    repro = case["repro"]

    verdict_ja = VERDICT_DISPLAY_JA.get(v["result"], v["result"])
    formal_parts: list[str] = []
    if v.get("formal_lean"):
        formal_parts.append(f"[Lean 4](../{v['formal_lean']})")
    if v.get("formal_rocq"):
        formal_parts.append(f"[Rocq](../{v['formal_rocq']})")
    if v.get("formal_z3"):
        formal_parts.append("[Z3](../formal/z3/verify_all.py)")
    formal_line = " · ".join(formal_parts) if formal_parts else "スクリプト再現中心（`empirical-only`）"

    if repro.get("command"):
        cmd_str = " ".join(repro["command"])
        if MARKER_TOKEN_RE.search(cmd_str):
            raise ValueError("repro.command must not contain AUTO-* marker tokens")
        if repro["kind"] == "root-stdlib":
            repro_line = f"`{cmd_str}`（リポジトリ直下で実行）"
        else:
            repro_line = f"`{cmd_str}`"
        if repro.get("expected_file"):
            if MARKER_TOKEN_RE.search(repro["expected_file"]):
                raise ValueError("repro.expected_file must not contain AUTO-* marker tokens")
            repro_line += f" / 比較基準: `{repro['expected_file']}`"
    else:
        raw_notes = repro.get("notes")
        repro_line = (
            escape_markdown_inline(raw_notes)
            if raw_notes
            else "外部パッケージ・データが必要（[検算手順](../REPRODUCE.md)を参照）"
        )

    if MARKER_TOKEN_RE.search(case["pinned_ref"]):
        raise ValueError("pinned_ref must not contain AUTO-* marker tokens")

    lines = [
        CASE_DETAILS_START,
        "<details>",
        "<summary>判定・検証メタデータ（case.json 自動同期）</summary>",
        "",
        f"- **機械分類:** {verdict_ja}（`{v['result']}` / `{v['formal_status']}`）",
        f"- **対象命題（誤り／不一致候補）:** {escape_markdown_inline(v['false_statement'])}",
        f"- **修正・成立条件:** {escape_markdown_inline(v['corrected_statement'])}",
        f"- **数値確認:** {escape_markdown_inline(ev['numeric_check'])}",
        f"- **対照条件:** {escape_markdown_inline(ev['control'])}",
        f"- **データ整合性:** {escape_markdown_inline(ev['data_integrity'])}",
        f"- **再現コマンド:** {repro_line}",
        f"- **形式検証:** {formal_line}",
        f"- **固定参照:** `{case['pinned_ref']}`（[出典]({case['source_url']})）",
    ]
    upstream = case.get("upstream_links", [])
    if upstream:
        formatted = " · ".join(format_upstream_link(u, i) for i, u in enumerate(upstream, 1))
        lines.append(f"- **上流・先行議論:** {formatted}")
    lines.extend(["", "</details>", CASE_DETAILS_END])
    return "\n".join(lines)


def replace_block(text: str, start: str, end: str, replacement: str) -> str:
    si = text.find(start)
    ei = text.find(end)
    if text.count(start) != 1 or text.count(end) != 1 or ei < si:
        raise ValueError(f"missing or invalid marker pair: {start} ... {end}")
    return text[:si] + replacement + text[ei + len(end):]


def render_readme(readme_path: Path, cases: list[dict], replications: list[dict], counts: dict, meta: dict, lang: str) -> str:
    if not readme_path.is_file():
        raise ValueError(f"missing README: {readme_path.name}")
    text = readme_path.read_text(encoding="utf-8")
    text = replace_block(text, STATS_START, STATS_END, render_stats_block(counts, lang))
    text = replace_block(text, CATALOG_START, CATALOG_END, render_catalog_block(cases, replications, lang, meta=meta))
    text = replace_block(text, SECTIONS_START, SECTIONS_END, render_sections_block(cases, meta, lang))
    if lang == "ja":
        return re.sub(r"全\d+出力ファイルの SHA-256", f"全{counts['checksums']}出力ファイルの SHA-256", text)
    return re.sub(r"\d+ committed evidence SHA-256 checksums", f"{counts['checksums']} committed evidence SHA-256 checksums", text)


def render_case_readme(readme_path: Path, case: dict, case_meta: dict) -> str | None:
    """Refresh auto-managed blocks in a case README if markers are present."""
    if not readme_path.is_file():
        return None
    text = readme_path.read_text(encoding="utf-8")
    has_meta = CASE_META_START in text or CASE_META_END in text
    has_details = CASE_DETAILS_START in text or CASE_DETAILS_END in text
    if not (has_meta or has_details):
        return None
    updated = text
    if has_meta:
        updated = replace_block(updated, CASE_META_START, CASE_META_END, render_case_meta_block(case, case_meta))
    if has_details:
        updated = replace_block(updated, CASE_DETAILS_START, CASE_DETAILS_END, render_case_details_block(case))
    return updated


def sync_readmes(root: Path, check_only: bool) -> list[str]:
    cases = load_cases(root)
    replications = load_replications(root)
    meta = load_section_meta(root)
    case_meta = meta.get("cases", {})
    counts = compute_counts(root, cases, replications, meta=meta)
    targets = ((root / "README.md", "ja"), (root / "README.en.md", "en"))
    updates: dict[Path, str] = {}
    for path, lang in targets:
        updates[path] = render_readme(path, cases, replications, counts, meta, lang)

    rep_readme = root / "replications" / "README.md"
    if not rep_readme.is_file():
        raise ValueError("missing README: replications/README.md")
    updates[rep_readme] = replace_block(
        rep_readme.read_text(encoding="utf-8"), REPLICATIONS_START, REPLICATIONS_END,
        render_replications_table(replications),
    )

    for c in cases:
        case_readme = root / c["_folder"] / "README.md"
        rendered = render_case_readme(case_readme, c, case_meta)
        if rendered is not None:
            updates[case_readme] = rendered

    stale: list[str] = []
    for path, updated in updates.items():
        if updated != path.read_text(encoding="utf-8"):
            if check_only:
                stale.append(path.relative_to(root).as_posix())
            else:
                path.write_text(updated, encoding="utf-8")
    return stale


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Update or verify auto-generated README tables, sections, and case metadata.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--check", action="store_true", help="Fail if README.md, README.en.md, or synced case READMEs are stale.")
    args = parser.parse_args(argv)

    root = args.root.resolve()
    try:
        stale = sync_readmes(root, check_only=args.check)
    except ValueError as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1

    if args.check:
        if stale:
            print(f"[FAIL] out-of-date README files ({', '.join(stale)}); run: python3 scripts/update_readme.py", file=sys.stderr)
            return 1
        print("[PASS] README.md, README.en.md, replications/README.md, and synced case READMEs are in sync")
    else:
        print("Updated README.md, README.en.md, replications/README.md, and synced case READMEs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
