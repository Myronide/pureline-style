#!/usr/bin/env python3
"""Build and validate the Pureline Code Style specification from docs/code-style/."""

from __future__ import annotations

import argparse
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs" / "code-style"
CORE_DIR = DOCS_DIR / "core"
LANG_DIR = DOCS_DIR / "languages"
SPEC_VERSION = "1.8"
SPEC_PATH = ROOT / f"PURELINE_SPECIFICATION_{SPEC_VERSION}.md"

GENERATED_BANNER = (
    f"<!-- Generated from docs/code-style/ by scripts/pureline_spec.py build. "
    f"Edit the topic and profile files under docs/code-style/ instead of editing this file directly. -->"
)

CORE_SECTIONS: tuple[tuple[str, str], ...] = (
    ("1. Pureline Core", "core/principles.md"),
    ("2. Control Flow", "core/control-flow.md"),
    ("3. Naming", "core/naming.md"),
    ("4. Functions", "core/functions.md"),
    ("5. Classes, Modules, and Folder Density", "core/structure.md"),
    ("6. Formatting", "core/formatting.md"),
    ("7. Comments", "core/comments.md"),
    ("8. Abstractions, Architecture, and Dependencies", "core/architecture.md"),
    ("9. Side Effects and Immutability", "core/state-and-side-effects.md"),
    ("10. Error Handling", "core/error-handling.md"),
    ("11. Lifecycle and Concurrency", "core/lifecycle-and-concurrency.md"),
    ("12. Testing", "core/testing.md"),
    ("13. Security Boundaries", "core/security-boundaries.md"),
    ("14. Performance", "core/performance.md"),
)

PROFILE_ORDER: tuple[str, ...] = (
    "java.md",
    "javascript.md",
    "typescript.md",
    "go.md",
    "crystal.md",
    "emerald.md",
    "emvus.md",
    "rust.md",
    "novus.md",
    "react.md",
    "python.md",
    "qml.md",
    "astro.md",
    "html.md",
    "css.md",
    "csharp.md",
    "angular.md",
    "vue.md",
    "gdscript.md",
    "c.md",
    "cpp.md",
    "lua.md",
    "dart.md",
    "flutter.md",
    "v.md",
    "swift.md",
    "kotlin.md",
)

PROFILE_TREE_LABELS: dict[str, str] = {
    "java.md": "Pureline Java",
    "javascript.md": "Pureline JavaScript",
    "typescript.md": "Pureline TypeScript",
    "go.md": "Pureline Go",
    "crystal.md": "Pureline Crystal",
    "emerald.md": "Pureline Emerald",
    "emvus.md": "Pureline Emvus",
    "rust.md": "Pureline Rust",
    "novus.md": "Pureline Novus",
    "react.md": "Pureline React",
    "python.md": "Pureline Python",
    "qml.md": "Pureline QML",
    "astro.md": "Pureline Astro",
    "html.md": "Pureline HTML",
    "css.md": "Pureline CSS",
    "csharp.md": "Pureline C#",
    "angular.md": "Pureline Angular",
    "vue.md": "Pureline Vue",
    "gdscript.md": "Pureline GDScript",
    "c.md": "Pureline C",
    "cpp.md": "Pureline C++",
    "lua.md": "Pureline Lua",
    "dart.md": "Pureline Dart",
    "flutter.md": "Pureline Flutter",
    "v.md": "Pureline V",
    "swift.md": "Pureline Swift",
    "kotlin.md": "Pureline Kotlin",
}

RULE_HEADING_RE = re.compile(r"^### (PL-([A-Z]+)-(\d{3})) — ", re.M)
CORE_TABLE_RULE_RE = re.compile(r"^\|\s*(PL-CORE-(\d{3}))\s*\|", re.M)
LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
INDEX_ROW_RE = re.compile(
    r"^\|\s*\[[^\]]+\]\((languages/[^)]+\.md)\)\s*\|\s*`(PL-[A-Z]+-\d{3})`–`(PL-[A-Z]+-\d{3})`\s*\|",
    re.M,
)


@dataclass(frozen=True)
class AuditResult:
    errors: tuple[str, ...]
    rule_count: int
    profile_count: int


def strip_page_header(text: str) -> str:
    """Remove the standalone file title and navigation breadcrumb lines."""
    lines = text.splitlines()
    index = 0

    if index < len(lines) and lines[index].startswith("# "):
        index += 1
    while index < len(lines) and not lines[index].strip():
        index += 1
    if index < len(lines) and lines[index].startswith("[Code style guide]"):
        index += 1
    while index < len(lines) and not lines[index].strip():
        index += 1

    return "\n".join(lines[index:]).strip()


def rewrite_relative_links(text: str, source_file: Path) -> str:
    """Rewrite relative Markdown file links so they remain valid from repo root."""

    def replace(match: re.Match[str]) -> str:
        label = match.group(1)
        target = match.group(2)

        if target.startswith(("http://", "https://", "mailto:", "#")):
            return match.group(0)

        path_part, _, fragment = target.partition("#")
        resolved = (source_file.parent / path_part).resolve()
        if not resolved.exists():
            return match.group(0)

        rel = Path(os.path.relpath(resolved, ROOT)).as_posix()
        suffix = f"#{fragment}" if fragment else ""
        return f"[{label}]({rel}{suffix})"

    return LINK_RE.sub(replace, text)


def split_overview(text: str) -> tuple[str, str]:
    """Split overview.md into Definition and Pureline Summary sections."""
    body = strip_page_header(text)
    marker = "\n---\n\n## Pureline Summary"
    if marker not in body:
        raise ValueError("overview.md must contain a '---' divider before '## Pureline Summary'")

    definition, summary_rest = body.split(marker, 1)
    return definition.strip(), summary_rest.strip()


def render_core_section(heading: str, relative_path: str) -> str:
    source = DOCS_DIR / relative_path
    body = strip_page_header(source.read_text(encoding="utf-8"))
    body = rewrite_relative_links(body, source)

    # Remove a redundant leading H2 when it repeats the chapter name.
    lines = body.splitlines()
    if lines and lines[0].startswith("## "):
        h2_title = lines[0][3:].strip().lower()
        chapter_title = heading.split(". ", 1)[1].strip().lower()
        if h2_title == chapter_title:
            body = "\n".join(lines[1:]).lstrip()

    return f"# {heading}\n\n{body}"


def render_profile_section(filename: str) -> str:
    source = LANG_DIR / filename
    body = strip_page_header(source.read_text(encoding="utf-8"))
    body = rewrite_relative_links(body, source)
    return body


def render_specification() -> str:
    """Compile the full specification Markdown from docs/code-style/."""
    overview_file = DOCS_DIR / "overview.md"
    overview_text = rewrite_relative_links(overview_file.read_text(encoding="utf-8"), overview_file)
    definition, summary = split_overview(overview_text)

    parts: list[str] = [
        f"{GENERATED_BANNER}\n\n# Pureline Specification {SPEC_VERSION}\n\n{definition}",
    ]

    for heading, rel_path in CORE_SECTIONS:
        parts.append(render_core_section(heading, rel_path))

    lang_readme = LANG_DIR / "README.md"
    lang_overview = strip_page_header(lang_readme.read_text(encoding="utf-8"))
    lang_overview = rewrite_relative_links(lang_overview, lang_readme)
    lang_overview = re.sub(r"^## Language Profiles\s*\n+", "", lang_overview, flags=re.M)

    profile_blocks = [f"# 15. Language Profiles\n\n{lang_overview}"]
    for filename in PROFILE_ORDER:
        profile_blocks.append(render_profile_section(filename))
    parts.append("\n\n---\n\n".join(profile_blocks))

    tooling_file = DOCS_DIR / "tooling.md"
    tooling_body = strip_page_header(tooling_file.read_text(encoding="utf-8"))
    tooling_body = rewrite_relative_links(tooling_body, tooling_file)
    tooling_body = re.sub(r"^## Tooling Model\s*\n+", "", tooling_body, flags=re.M)
    parts.append(f"# 16. Tooling, Severity, and Stable Rule IDs\n\n{tooling_body}")

    parts.append(f"# 17. Pureline Summary\n\n{summary}")

    return "\n\n---\n\n".join(parts) + "\n"


def check_rule_ids() -> tuple[list[str], int]:
    errors: list[str] = []
    seen_ids: dict[str, Path] = {}
    by_prefix: dict[str, list[int]] = {}

    principles_file = CORE_DIR / "principles.md"
    principles_text = principles_file.read_text(encoding="utf-8")
    for full_id, number in CORE_TABLE_RULE_RE.findall(principles_text):
        if full_id in seen_ids:
            errors.append(f"Duplicate rule ID {full_id} in {principles_file}")
        seen_ids[full_id] = principles_file
        by_prefix.setdefault("CORE", []).append(int(number))

    for md_file in sorted(DOCS_DIR.rglob("*.md")):
        text = md_file.read_text(encoding="utf-8")
        for full_id, prefix, number in RULE_HEADING_RE.findall(text):
            if full_id in seen_ids:
                errors.append(
                    f"Duplicate rule ID {full_id}: found in {seen_ids[full_id]} and {md_file}"
                )
            seen_ids[full_id] = md_file
            by_prefix.setdefault(prefix, []).append(int(number))

    for prefix, numbers in sorted(by_prefix.items()):
        expected = list(range(1, len(numbers) + 1))
        if sorted(numbers) != expected:
            errors.append(
                f"Non-contiguous numbering for PL-{prefix}: found {sorted(numbers)}, expected {expected}"
            )

    return errors, len(seen_ids)


def check_profiles_and_indexes() -> tuple[list[str], int]:
    errors: list[str] = []
    disk_core = sorted(f"core/{p.name}" for p in CORE_DIR.glob("*.md"))
    configured_core = sorted(rel_path for _, rel_path in CORE_SECTIONS)
    if configured_core != disk_core:
        missing_core = sorted(set(disk_core) - set(configured_core))
        extra_core = sorted(set(configured_core) - set(disk_core))
        errors.append(f"CORE_SECTIONS mismatch: missing={missing_core}, extra={extra_core}")

    disk_profiles = sorted(p.name for p in LANG_DIR.glob("*.md") if p.name != "README.md")

    if sorted(PROFILE_ORDER) != disk_profiles:
        missing = sorted(set(disk_profiles) - set(PROFILE_ORDER))
        extra = sorted(set(PROFILE_ORDER) - set(disk_profiles))
        errors.append(f"PROFILE_ORDER mismatch: missing={missing}, extra={extra}")

    guide_readme = (DOCS_DIR / "README.md").read_text(encoding="utf-8")
    indexed_ranges: dict[str, tuple[str, str]] = {}
    for rel_path, start_id, end_id in INDEX_ROW_RE.findall(guide_readme):
        indexed_ranges[Path(rel_path).name] = (start_id, end_id)

    for filename in disk_profiles:
        profile_text = (LANG_DIR / filename).read_text(encoding="utf-8")
        defined_ids = [match.group(1) for match in RULE_HEADING_RE.finditer(profile_text)]
        if not defined_ids:
            errors.append(f"Profile {filename} defines no PL-* rule headings")
            continue

        expected_range = (defined_ids[0], defined_ids[-1])
        actual_range = indexed_ranges.get(filename)
        if actual_range is None:
            errors.append(f"Profile {filename} is missing from docs/code-style/README.md")
        elif actual_range != expected_range:
            errors.append(
                f"docs/code-style/README.md range for {filename} is {actual_range[0]}–{actual_range[1]}, "
                f"expected {expected_range[0]}–{expected_range[1]}"
            )

    lang_tree = (LANG_DIR / "README.md").read_text(encoding="utf-8")
    for filename in disk_profiles:
        label = PROFILE_TREE_LABELS.get(filename)
        if label and label not in lang_tree:
            errors.append(f"docs/code-style/languages/README.md is missing '{label}'")

    if re.search(r"PL-[A-Z]+ rules", lang_tree):
        errors.append("docs/code-style/languages/README.md still contains 'PL-* rules' placeholder stubs")

    return errors, len(disk_profiles)


def check_markdown_hygiene() -> list[str]:
    errors: list[str] = []
    all_md = [ROOT / "README.md", ROOT / "CHANGELOG.md", SPEC_PATH, *sorted(DOCS_DIR.rglob("*.md"))]

    for md_file in all_md:
        if not md_file.exists():
            errors.append(f"Expected file is missing: {md_file}")
            continue

        text = md_file.read_text(encoding="utf-8")
        fence_count = len(re.findall(r"^```", text, re.M))
        if fence_count % 2 != 0:
            errors.append(f"Unbalanced code fences in {md_file.relative_to(ROOT)}")

        for match in LINK_RE.finditer(text):
            target = match.group(2)
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            path_part = target.partition("#")[0]
            resolved = (md_file.parent / path_part).resolve()
            if not resolved.exists():
                errors.append(
                    f"Broken link in {md_file.relative_to(ROOT)}: {target}"
                )

        if md_file.is_relative_to(DOCS_DIR):
            for forbidden in ('"Gast"', '"Profil"', "E-Mail"):
                if forbidden in text:
                    errors.append(
                        f"Non-English example string {forbidden} found in {md_file.relative_to(ROOT)}"
                    )

    return errors


def check_spec_sync() -> list[str]:
    if not SPEC_PATH.exists():
        return [f"{SPEC_PATH.name} does not exist. Run: python3 scripts/pureline_spec.py build"]

    expected = render_specification()
    actual = SPEC_PATH.read_text(encoding="utf-8")
    if actual != expected:
        return [
            f"{SPEC_PATH.name} is out of date with docs/code-style/. "
            "Run: python3 scripts/pureline_spec.py build"
        ]

    return []


def run_audit() -> AuditResult:
    id_errors, rule_count = check_rule_ids()
    profile_errors, profile_count = check_profiles_and_indexes()
    hygiene_errors = check_markdown_hygiene()
    sync_errors = check_spec_sync()

    all_errors = tuple(id_errors + profile_errors + hygiene_errors + sync_errors)
    return AuditResult(errors=all_errors, rule_count=rule_count, profile_count=profile_count)


def build_command() -> int:
    rendered = render_specification()
    SPEC_PATH.write_text(rendered, encoding="utf-8")
    print(f"Built {SPEC_PATH.relative_to(ROOT)} ({len(rendered.splitlines())} lines)")
    return 0


def check_command() -> int:
    result = run_audit()
    if result.errors:
        print("Pureline specification audit FAILED:", file=sys.stderr)
        for error in result.errors:
            print(f"  - {error}", file=sys.stderr)
        return 1

    print(
        f"Pureline specification audit PASSED: "
        f"{result.rule_count} rules across {result.profile_count} language profiles, zero drift."
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build and validate Pureline specification files from docs/code-style/."
    )
    parser.add_argument(
        "command",
        choices=("build", "check"),
        help="'build' generates the consolidated specification; 'check' validates all rules, links, and sync.",
    )
    args = parser.parse_args(argv)

    if args.command == "build":
        return build_command()
    return check_command()


if __name__ == "__main__":
    raise SystemExit(main())
