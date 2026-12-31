#!/usr/bin/env python3
"""Build a clean, reproducible GitHub Release archive + SHA256SUMS.txt.

Excludes .git, caches, local archives, dist/, editor folders, and temporary artifacts.
Uses fixed ZIP timestamps for reproducible SHA-256 checksums across runs.
"""
from __future__ import annotations

import argparse
import hashlib
import sys
import zipfile
from pathlib import Path

EXCLUDE_DIRS = {
    ".git",
    "__pycache__",
    ".pytest_cache",
    ".venv",
    "venv",
    "node_modules",
    "vendor",
    "dist",
    "build",
    ".vscode",
    ".idea",
}
EXCLUDE_SUFFIXES = {".zip", ".tar", ".gz", ".pyc", ".pyo", ".bak", ".tmp", ".log"}
EXCLUDE_FILES = {".DS_Store", "Thumbs.db", "desktop.ini", "SHA256SUMS.txt"}
FIXED_ZIP_TIME = (2026, 12, 31, 0, 0, 0)


def should_include(path: Path, repo: Path) -> bool:
    rel = path.relative_to(repo)
    if any(part in EXCLUDE_DIRS for part in rel.parts):
        return False
    if path.name in EXCLUDE_FILES:
        return False
    if path.suffix.lower() in EXCLUDE_SUFFIXES:
        return False
    return True


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Package a clean GitHub Release zip and checksum.")
    parser.add_argument("--repo", default=".", help="Path to repository root")
    parser.add_argument("--out-dir", default="dist", help="Output directory for zip & SHA256SUMS.txt")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    version_file = repo / "VERSION"
    if not version_file.exists():
        print(f"[FAIL] Missing VERSION file at {version_file}")
        return 1
    version = version_file.read_text(encoding="utf-8").strip()

    out_dir = Path(args.out_dir)
    if not out_dir.is_absolute():
        out_dir = repo / out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    root_prefix = f"Algeria-Cities-{version}"
    zip_path = out_dir / f"{root_prefix}.zip"
    sums_path = out_dir / "SHA256SUMS.txt"

    entries = sorted(
        p for p in repo.rglob("*") if p.is_file() and should_include(p, repo)
    )
    if not entries:
        print("[FAIL] No files matched for packaging.")
        return 1

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for file_path in entries:
            arcname = f"{root_prefix}/{file_path.relative_to(repo).as_posix()}"
            info = zipfile.ZipInfo(arcname, date_time=FIXED_ZIP_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            mode = 0o755 if file_path.suffix in (".py", ".sh") and file_path.parent.name == "scripts" else 0o644
            info.external_attr = (mode & 0xFFFF) << 16
            zf.writestr(info, file_path.read_bytes())

    digest = sha256_file(zip_path)
    sums_path.write_text(f"{digest}  {zip_path.name}\n", encoding="utf-8")

    size_mb = zip_path.stat().st_size / (1024 * 1024)
    print(f"[OK] Built {zip_path.name} ({len(entries)} files, {size_mb:.2f} MB)")
    print(f"[OK] SHA-256: {digest}")
    print(f"[OK] Checksum written to {sums_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
