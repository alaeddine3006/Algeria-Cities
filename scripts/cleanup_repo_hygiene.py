#!/usr/bin/env python3
"""Safely tidy root clutter before publishing a GitHub release.

Moves legacy DIFF_*.md and README_HOTFIX.md files into docs/audits/ and flags
unwanted archives or UTF-8 BOM issues on JSON files.
Defaults to --dry-run unless --apply is passed.
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

ARCHIVE_PATTERNS = ("DIFF_*.md", "README_HOTFIX.md")
STRAY_PATTERNS = ("*.zip", "*.tar.gz", "*.bak", "*.tmp", "Thumbs.db", ".DS_Store")


def main() -> int:
    parser = argparse.ArgumentParser(description="Clean up repository root clutter safely.")
    parser.add_argument("--repo", default=".", help="Path to repository root")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="Preview changes only (default)")
    mode.add_argument("--apply", action="store_true", help="Move legacy root docs to docs/audits/")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    audit_dir = repo / "docs" / "audits"

    to_move: list[tuple[Path, Path]] = []
    for pattern in ARCHIVE_PATTERNS:
        for src in sorted(repo.glob(pattern)):
            if src.is_file():
                to_move.append((src, audit_dir / src.name))

    strays: list[Path] = []
    for pattern in STRAY_PATTERNS:
        for p in sorted(repo.rglob(pattern)):
            if ".git" in p.parts or "dist" in p.parts:
                continue
            strays.append(p)

    bom_json: list[Path] = []
    for jp in sorted(repo.rglob("*.json")):
        if ".git" in jp.parts or "node_modules" in jp.parts:
            continue
        try:
            with jp.open("rb") as fh:
                if fh.read(3) == b"\xef\xbb\xbf":
                    bom_json.append(jp)
        except OSError:
            pass

    print(f"=== Repo Hygiene Check ({repo.name}) ===")
    if to_move:
        for src, dst in to_move:
            rel_src = src.relative_to(repo)
            rel_dst = dst.relative_to(repo)
            if args.apply:
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(src), str(dst))
                print(f"[MOVED] {rel_src} -> {rel_dst}")
            else:
                print(f"[PLAN]  {rel_src} -> {rel_dst}")
    else:
        print("[OK] No legacy DIFF_*.md or README_HOTFIX.md files at repository root.")

    if strays:
        for s in strays[:25]:
            print(f"[WARN] Stray artifact detected (ignored via .gitignore): {s.relative_to(repo)}")
    else:
        print("[OK] No stray archive/temp artifacts found.")

    if bom_json:
        for b in bom_json[:25]:
            print(f"[WARN] UTF-8 BOM detected on JSON file: {b.relative_to(repo)}")
    else:
        print("[OK] No UTF-8 BOM detected on JSON files.")

    if to_move and not args.apply:
        print("\nRun with --apply to archive legacy root notes into docs/audits/.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
