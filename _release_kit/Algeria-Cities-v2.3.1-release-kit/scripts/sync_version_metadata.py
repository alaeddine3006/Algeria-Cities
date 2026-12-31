#!/usr/bin/env python3
"""Synchronize the canonical VERSION file across API, GeoJSON manifest, and docs.

Idempotent: running twice produces zero additional diff. Supports --check (CI) and --apply.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


def sync_json_version(path: Path, version: str, apply: bool) -> bool:
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8")
    data = json.loads(text)
    if not isinstance(data, dict):
        return False
    changed = False
    for key in ("version", "dataset_version", "api_version"):
        if key in data and isinstance(data[key], str) and data[key] != version:
            data[key] = version
            changed = True
    if "api" in data and isinstance(data["api"], dict) and "version" in data["api"]:
        if data["api"]["version"] != version:
            data["api"]["version"] = version
            changed = True
    if changed and apply:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return changed


def sync_openapi_yaml(path: Path, version: str, apply: bool) -> bool:
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8")
    pattern = re.compile(
        r"(^info:\s*\n(?:[ \t]+.*\n)*?[ \t]+version:\s*)['\"]?\d+\.\d+\.\d+[^'\"\n]*['\"]?",
        re.MULTILINE,
    )
    new_text, count = pattern.subn(lambda m: f'{m.group(1)}"{version}"', text, count=1)
    if count and new_text != text:
        if apply:
            path.write_text(new_text, encoding="utf-8")
        return True
    return False


def sync_docs_html(path: Path, version: str, apply: bool) -> bool:
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8")
    new_text = re.sub(
        r"(Algeria-Cities\s+v)(\d+\.\d+\.\d+)",
        lambda m: f"{m.group(1)}{version}",
        text,
    )
    if new_text != text:
        if apply:
            path.write_text(new_text, encoding="utf-8")
        return True
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Check or synchronize VERSION across metadata files.")
    parser.add_argument("--repo", default=".", help="Path to repository root")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Exit 1 if any file is out of sync (default)")
    mode.add_argument("--apply", action="store_true", help="Update out-of-sync files in place")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    version_file = repo / "VERSION"
    if not version_file.exists():
        print(f"[FAIL] VERSION file missing at {version_file}")
        return 1

    version = version_file.read_text(encoding="utf-8").strip()
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        print(f"[FAIL] Invalid SemVer in VERSION: {version!r}")
        return 1

    targets = [
        ("json", repo / "api" / "v1" / "meta.json"),
        ("json", repo / "api" / "v1" / "index.json"),
        ("json", repo / "data" / "geojson" / "manifest.json"),
        ("json", repo / "data" / "metadata" / "joradp_legal_audit_2026.json"),
        ("yaml", repo / "api" / "openapi.yaml"),
        ("html", repo / "docs" / "index.html"),
    ]

    drifted: list[str] = []
    for kind, path in targets:
        if not path.exists():
            continue
        if path.name == "joradp_legal_audit_2026.json":
            data = json.loads(path.read_text(encoding="utf-8"))
            if data.get("repository_version") != version:
                drifted.append(str(path.relative_to(repo)))
                if args.apply:
                    data["repository_version"] = version
                    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        elif kind == "json":
            if sync_json_version(path, version, args.apply):
                drifted.append(str(path.relative_to(repo)))
        elif kind == "yaml":
            if sync_openapi_yaml(path, version, args.apply):
                drifted.append(str(path.relative_to(repo)))
        elif kind == "html":
            if sync_docs_html(path, version, args.apply):
                drifted.append(str(path.relative_to(repo)))

    if drifted:
        action = "UPDATED" if args.apply else "DRIFT"
        for item in drifted:
            print(f"[{action}] {item} -> v{version}")
        if not args.apply:
            print("\nRun `python scripts/sync_version_metadata.py --apply` to synchronize.")
            return 1
        print(f"[OK] Synchronized {len(drifted)} file(s) to v{version}.")
        return 0

    print(f"[OK] All tracked metadata files already match VERSION ({version}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
