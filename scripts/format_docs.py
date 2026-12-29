#!/usr/bin/env python3
"""Deterministically format case READMEs for readability and auto-synced metadata."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

if __package__:
    from . import update_readme as ur
else:
    import update_readme as ur

LEGACY_BOILERPLATE_PREFIXES = (
    "- **数値検証:**",
    "- **対照条件:**",
    "- **データ整合性:**",
    "- **再生成:**",
    "- **判定:**",
    "- **誤り／不一致の命題:**",
    "- **修正版の正の定理:**",
    "- **検証コード:**",
)

SENTENCE_SPLIT_MIN_LEN = 160
MIN_FRAGMENT_LEN = 40
FENCE_OPEN_RE = re.compile(r"^[ ]{0,3}(`{3,}|~{3,})")


def update_fence_state(line: str, fence: tuple[str, int] | None) -> tuple[tuple[str, int] | None, bool]:
    """Track CommonMark backtick/tilde code fences and return (new_state, is_fence_line)."""
    if fence is None:
        m = FENCE_OPEN_RE.match(line)
        if m:
            marker = m.group(1)
            # Backtick info strings cannot contain backticks per CommonMark.
            if marker[0] == "`" and "`" in line[m.end():]:
                return None, False
            return (marker[0], len(marker)), True
        return None, False
    ch, length = fence
    close_re = re.compile(rf"^[ ]{{0,3}}{re.escape(ch)}{{{length},}}[ \t]*$")
    if close_re.match(line):
        return None, True
    return fence, False


def trim_trailing_whitespace(line: str) -> str:
    """Strip trailing spaces while preserving Markdown two-space hard line breaks."""
    if line.endswith("  ") and line.strip():
        return line.rstrip(" \t") + "  "
    return line.rstrip(" \t")


def find_safe_sentence_breaks(paragraph: str) -> list[int]:
    """Return character indices right after '。' outside code, math, bold, parens, and links."""
    breaks: list[int] = []
    in_code = False
    in_math = False
    in_bold_star = False
    in_bold_under = False
    paren_depth = 0
    full_paren_depth = 0
    bracket_depth = 0

    i = 0
    n = len(paragraph)
    while i < n:
        ch = paragraph[i]
        if ch == "`":
            in_code = not in_code
            i += 1
            continue
        if in_code:
            i += 1
            continue
        if ch == "$":
            in_math = not in_math
            i += 1
            continue
        if in_math:
            i += 1
            continue
        if paragraph[i : i + 2] == "**":
            in_bold_star = not in_bold_star
            i += 2
            continue
        if paragraph[i : i + 2] == "__":
            in_bold_under = not in_bold_under
            i += 2
            continue
        if ch == "(":
            paren_depth += 1
        elif ch == ")" and paren_depth > 0:
            paren_depth -= 1
        elif ch == "（":
            full_paren_depth += 1
        elif ch == "）" and full_paren_depth > 0:
            full_paren_depth -= 1
        elif ch == "[":
            bracket_depth += 1
        elif ch == "]" and bracket_depth > 0:
            bracket_depth -= 1
        elif (
            ch == "。"
            and not in_bold_star
            and not in_bold_under
            and paren_depth == 0
            and full_paren_depth == 0
            and bracket_depth == 0
        ):
            if i + 1 < n:
                breaks.append(i + 1)
        i += 1
    return breaks


def split_long_paragraph(paragraph: str) -> list[str]:
    """Split a long standalone Japanese prose paragraph into concise 2-sentence paragraphs."""
    if paragraph != paragraph.lstrip():
        return [paragraph]
    stripped = paragraph.strip()
    if (
        len(stripped) <= SENTENCE_SPLIT_MIN_LEN
        or "\n" in stripped
        or stripped.startswith(("#", ">", "-", "*", "|", "!", "[", "<", "`", "~"))
        or re.match(r"^\d+[.)]\s", stripped)
        or (stripped.startswith("**") and stripped.endswith("**"))
    ):
        return [paragraph]

    breaks = find_safe_sentence_breaks(stripped)
    if len(breaks) < 2:
        return [paragraph]

    sentences: list[str] = []
    prev = 0
    for idx in breaks:
        part = stripped[prev:idx].strip()
        if part:
            sentences.append(part)
        prev = idx
    tail = stripped[prev:].strip()
    if tail:
        sentences.append(tail)

    if len(sentences) < 3:
        return [paragraph]

    chunks: list[str] = []
    buf: list[str] = []
    for sent in sentences:
        buf.append(sent)
        joined = "".join(buf)
        if len(buf) >= 2 and len(joined) >= MIN_FRAGMENT_LEN:
            chunks.append(joined)
            buf = []
    if buf:
        rem = "".join(buf)
        if chunks and len(rem) < MIN_FRAGMENT_LEN:
            chunks[-1] = chunks[-1] + rem
        else:
            chunks.append(rem)
    return chunks if len(chunks) > 1 else [paragraph]


def migrate_legacy_footer(text: str) -> str:
    """Replace duplicated legacy English footer sections while preserving visuals and extra blocks."""
    visual_marker = "\n## 検証画像・データ整合性\n"
    verdict_marker = "\n## 形式検証・判定（Verdict）\n"
    if visual_marker not in text or verdict_marker not in text:
        return text

    v_idx = text.index(visual_marker)
    f_idx = text.index(verdict_marker)
    if f_idx < v_idx:
        return text

    before = text[:v_idx].rstrip()
    tail = text[v_idx:]
    details_idx = tail.find(ur.CASE_DETAILS_START)
    after = ""
    if details_idx != -1:
        after = tail[details_idx:]
        tail = tail[:details_idx]

    preserved_visuals: list[str] = []
    preserved_extra_lines: list[str] = []
    fence: tuple[str, int] | None = None
    for raw_line in tail.splitlines():
        fence, is_fence = update_fence_state(raw_line, fence)
        if fence is not None or is_fence:
            preserved_extra_lines.append(raw_line)
            continue
        stripped = raw_line.strip()
        if not stripped:
            if preserved_extra_lines and preserved_extra_lines[-1] != "":
                preserved_extra_lines.append("")
            continue
        if stripped in {"## 検証画像・データ整合性", "## 形式検証・判定（Verdict）"}:
            continue
        if stripped.startswith(LEGACY_BOILERPLATE_PREFIXES):
            continue
        if stripped.startswith("![") and "](" in stripped:
            preserved_visuals.append(raw_line)
        else:
            preserved_extra_lines.append(raw_line)

    while preserved_extra_lines and preserved_extra_lines[0] == "":
        preserved_extra_lines.pop(0)
    while preserved_extra_lines and preserved_extra_lines[-1] == "":
        preserved_extra_lines.pop()

    parts = [before]
    if preserved_visuals:
        parts.append("\n\n".join(preserved_visuals))
    if preserved_extra_lines:
        parts.append("\n".join(preserved_extra_lines))
    if after:
        parts.append(after.strip())
    return "\n\n".join(p for p in parts if p) + "\n"


def fold_ja_verdict_section(text: str) -> str:
    """Collapse Japanese '## 判定（Verdict）' blocks into a clean dropdown, respecting code fences."""
    lines = text.splitlines()
    out: list[str] = []
    fence: tuple[str, int] | None = None
    i = 0
    n = len(lines)
    folded = False

    while i < n:
        line = lines[i]
        fence, _ = update_fence_state(line, fence)
        if not folded and fence is None and line.strip() == "## 判定（Verdict）":
            j = i + 1
            body_lines: list[str] = []
            inner_fence: tuple[str, int] | None = None
            while j < n:
                cur = lines[j]
                if inner_fence is None and (
                    cur.startswith("## ") or cur.strip() == ur.CASE_DETAILS_START
                ):
                    break
                inner_fence, _ = update_fence_state(cur, inner_fence)
                body_lines.append(cur)
                j += 1
            while body_lines and not body_lines[0].strip():
                body_lines.pop(0)
            while body_lines and not body_lines[-1].strip():
                body_lines.pop()
            if body_lines and body_lines[0].strip().startswith("<details>"):
                out.append(line)
                i += 1
                continue
            out.extend([
                "<details>",
                "<summary>判定の要約（Verdict・日本語）</summary>",
                "",
                *body_lines,
                "",
                "</details>",
                "",
            ])
            folded = True
            i = j
            continue
        out.append(line)
        i += 1
    return "\n".join(out) + ("\n" if text.endswith("\n") else "")


def split_body_paragraphs(text: str) -> str:
    """Break long standalone Japanese paragraphs while preserving fences, lists, and hard breaks."""
    lines = text.splitlines()
    n = len(lines)
    out_lines: list[str] = []
    fence: tuple[str, int] | None = None
    in_details = 0
    in_auto = False
    blank_run = 0

    for idx, line in enumerate(lines):
        fence, is_fence = update_fence_state(line, fence)
        if fence is not None or is_fence:
            blank_run = 0
            out_lines.append(line)
            continue

        stripped = line.strip()
        if stripped in {ur.CASE_META_START, ur.CASE_DETAILS_START}:
            in_auto = True
            blank_run = 0
            out_lines.append(trim_trailing_whitespace(line))
            continue
        if stripped in {ur.CASE_META_END, ur.CASE_DETAILS_END}:
            in_auto = False
            blank_run = 0
            out_lines.append(trim_trailing_whitespace(line))
            continue
        if stripped == "<details>":
            in_details += 1
            blank_run = 0
            out_lines.append(trim_trailing_whitespace(line))
            continue
        if stripped == "</details>":
            in_details = max(0, in_details - 1)
            blank_run = 0
            out_lines.append(trim_trailing_whitespace(line))
            continue

        if not stripped:
            blank_run += 1
            if blank_run <= 1:
                out_lines.append("")
            continue
        blank_run = 0

        if in_auto or in_details > 0:
            out_lines.append(trim_trailing_whitespace(line))
            continue

        prev_is_blank = idx == 0 or not lines[idx - 1].strip()
        next_is_blank = idx == n - 1 or not lines[idx + 1].strip()
        if prev_is_blank and next_is_blank:
            pieces = split_long_paragraph(line)
            if len(pieces) > 1:
                for p_idx, piece in enumerate(pieces):
                    if p_idx > 0:
                        out_lines.append("")
                    out_lines.append(trim_trailing_whitespace(piece))
                continue

        out_lines.append(trim_trailing_whitespace(line))

    while out_lines and out_lines[0] == "":
        out_lines.pop(0)
    while out_lines and out_lines[-1] == "":
        out_lines.pop()
    return "\n".join(out_lines) + "\n"


def ensure_case_meta_block(text: str, case: dict, case_meta: dict) -> str:
    """Insert or refresh the top AUTO-CASE-META block right below the source/index link line."""
    block = ur.render_case_meta_block(case, case_meta)
    if ur.CASE_META_START in text or ur.CASE_META_END in text:
        return ur.replace_block(text, ur.CASE_META_START, ur.CASE_META_END, block)

    lines = text.splitlines()
    insert_after = -1
    for i, line in enumerate(lines[:15]):
        if "[一覧](../README.md)" in line or "[Index" in line:
            insert_after = i
            break
    if insert_after == -1:
        for i, line in enumerate(lines[:10]):
            if line.startswith("# "):
                insert_after = i
                break
    if insert_after == -1:
        return block + "\n\n" + text

    before = "\n".join(lines[: insert_after + 1]).rstrip()
    after = "\n".join(lines[insert_after + 1 :]).lstrip("\n")
    return f"{before}\n\n{block}\n\n{after}"


def ensure_case_details_block(text: str, case: dict) -> str:
    """Insert or refresh the bottom AUTO-CASE-DETAILS collapsible block."""
    block = ur.render_case_details_block(case)
    if ur.CASE_DETAILS_START in text or ur.CASE_DETAILS_END in text:
        return ur.replace_block(text, ur.CASE_DETAILS_START, ur.CASE_DETAILS_END, block)
    return text.rstrip() + "\n\n" + block + "\n"


def format_case_readme_text(text: str, case: dict, case_meta: dict) -> str:
    """Apply all deterministic readability transformations to a case README."""
    updated = migrate_legacy_footer(text)
    updated = fold_ja_verdict_section(updated)
    updated = ensure_case_meta_block(updated, case, case_meta)
    updated = ensure_case_details_block(updated, case)
    updated = split_body_paragraphs(updated)
    return updated


def format_all_cases(root: Path, check_only: bool, only_case: str | None = None) -> list[str]:
    cases = ur.load_cases(root)
    if only_case:
        cases = [c for c in cases if c["_folder"] == only_case]
        if not cases:
            raise FileNotFoundError(f"Case folder not found: {only_case}")
    meta = ur.load_section_meta(root)
    case_meta = meta.get("cases", {})

    changed: list[str] = []
    for c in cases:
        readme_path = root / c["_folder"] / "README.md"
        if not readme_path.is_file():
            raise FileNotFoundError(f"Missing README.md for case: {c['_folder']}")
        original = readme_path.read_text(encoding="utf-8")
        formatted = format_case_readme_text(original, c, case_meta)
        if formatted != original:
            rel = readme_path.relative_to(root).as_posix()
            changed.append(rel)
            if not check_only:
                readme_path.write_text(formatted, encoding="utf-8")
    return changed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Format case READMEs with readable spacing and collapsible metadata.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--case", type=str, default=None, help="Format only a single top-level case folder.")
    parser.add_argument("--check", action="store_true", help="Exit non-zero if any case README would change.")
    args = parser.parse_args(argv)

    root = args.root.resolve()
    try:
        changed = format_all_cases(root, check_only=args.check, only_case=args.case)
    except (FileNotFoundError, ValueError) as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1

    if args.check:
        if changed:
            print(f"[FAIL] {len(changed)} case README(s) need formatting; run: python3 scripts/format_docs.py", file=sys.stderr)
            for item in changed[:10]:
                print(f"  - {item}", file=sys.stderr)
            return 1
        print("[PASS] All case READMEs match deterministic readability format")
    else:
        print(f"Formatted {len(changed)} case README(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
