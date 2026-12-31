#!/usr/bin/env python3
"""Run all Algeria-Cities validation gates in sequence.

Executes:
  1. scripts/cleanup_repo_hygiene.py --dry-run
  2. scripts/validate.py (if present in the repository)
  3. scripts/audit_joradp_invariants.py
  4. scripts/sync_version_metadata.py --check
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


def run_step(title: str, cmd: list[str], cwd: Path) -> bool:
    print(f"\n---> {title}")
    proc = subprocess.run(cmd, cwd=str(cwd))
    return proc.returncode == 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Unified quality gate for Algeria-Cities.")
    parser.add_argument("--repo", default=".", help="Path to repository root")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    py = sys.executable

    steps: list[tuple[str, list[str]]] = [
        ("1/4 Repository hygiene check", [py, str(repo / "scripts" / "cleanup_repo_hygiene.py"), "--repo", str(repo), "--dry-run"]),
    ]
    existing_validate = repo / "scripts" / "validate.py"
    if existing_validate.exists():
        steps.append(("2/4 Existing repository validator (scripts/validate.py)", [py, str(existing_validate)]))
    else:
        print("\n[SKIP] scripts/validate.py not found in this directory.")

    steps.append(
        ("3/4 JORADP 2026 & ID-persistence audit", [py, str(repo / "scripts" / "audit_joradp_invariants.py"), "--repo", str(repo)])
    )
    steps.append(
        ("4/4 Version metadata parity check", [py, str(repo / "scripts" / "sync_version_metadata.py"), "--repo", str(repo), "--check"])
    )

    failed = []
    for title, cmd in steps:
        if not run_step(title, cmd, repo):
            failed.append(title)

    print("\n========================================")
    if failed:
        print(f"[FAIL] {len(failed)} gate(s) failed:")
        for f in failed:
            print(f"  - {f}")
        return 1

    print("[OK] All quality gates passed. Repository is ready to release.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
