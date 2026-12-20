#!/usr/bin/env python3
"""Validate schema, relational integrity, coordinate bounds, and export parity."""

import csv
import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def fail(msg: str) -> None:
    print(f"[FAIL] {msg}", file=sys.stderr)
    sys.exit(1)


def main() -> None:
    master_path = ROOT / "data" / "json" / "algeria_wilayas_dairas_communes.json"
    master = json.loads(master_path.read_text(encoding="utf-8"))

    for key in ("wilayas", "dairas", "communes"):
        if key not in master or not isinstance(master[key], list):
            fail(f"Missing or invalid top-level key: {key}")

    wilayas = master["wilayas"]
    dairas = master["dairas"]
    communes = master["communes"]

    # Unique IDs
    w_ids = [w["id"] for w in wilayas]
    d_ids = [d["id"] for d in dairas]
    c_ids = [c["id"] for c in communes]
    if len(set(w_ids)) != len(w_ids):
        fail("Duplicate wilaya IDs detected")
    if len(set(d_ids)) != len(d_ids):
        fail("Duplicate daira IDs detected")
    if len(set(c_ids)) != len(c_ids):
        fail("Duplicate commune IDs detected")

    w_set, d_set = set(w_ids), set(d_ids)

    # Non-empty strings and FK checks
    for w in wilayas:
        if not w["nom_fr"].strip() or not w["nom_ar"].strip():
            fail(f"Empty name in wilaya {w}")

    for d in dairas:
        if not d["nom_fr"].strip() or not d["nom_ar"].strip():
            fail(f"Empty name in daira {d}")
        if d["id_wilaya"] not in w_set:
            fail(f"Orphan daira (id_wilaya not found): {d}")

    used_dairas = set()
    for c in communes:
        if not c["nom_fr"].strip() or not c["nom_ar"].strip():
            fail(f"Empty name in commune {c}")
        if c["id_daira"] not in d_set:
            fail(f"Orphan commune (id_daira not found): {c}")
        used_dairas.add(c["id_daira"])
        # Rough bounding box for Algeria
        if not (18.5 <= float(c["lat"]) <= 38.0 and -9.0 <= float(c["long"]) <= 12.5):
            fail(f"Coordinates out of Algeria bounding box: {c}")

    empty_dairas = d_set - used_dairas
    if empty_dairas:
        fail(f"Dairas without any communes: {sorted(empty_dairas)}")

    # Split JSON parity
    for name in ("wilayas", "dairas", "communes"):
        split_data = json.loads((ROOT / "data" / "json" / f"{name}.json").read_text(encoding="utf-8"))
        if split_data != master[name]:
            fail(f"Split JSON mismatch for {name}.json")

    # CSV parity
    for name, expected in [("wilayas", wilayas), ("dairas", dairas), ("communes", communes)]:
        with (ROOT / "data" / "csv" / f"{name}.csv").open("r", encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        if len(rows) != len(expected):
            fail(f"CSV row count mismatch for {name}.csv: {len(rows)} vs {len(expected)}")
        for r, e in zip(rows, expected):
            if int(r["id"]) != e["id"] or r["nom_fr"] != e["nom_fr"] or r["nom_ar"] != e["nom_ar"]:
                fail(f"CSV content mismatch in {name}.csv at id={e['id']}")

    # SQLite import + FK check + row parity
    sqlite_sql = (ROOT / "data" / "sql" / "algeria_sqlite.sql").read_text(encoding="utf-8")
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.executescript(sqlite_sql)
    fk_errors = conn.execute("PRAGMA foreign_key_check;").fetchall()
    if fk_errors:
        fail(f"SQLite foreign key errors: {fk_errors}")

    for table, expected in [("wilayas", wilayas), ("dairas", dairas), ("communes", communes)]:
        cnt = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        if cnt != len(expected):
            fail(f"SQLite count mismatch for {table}: {cnt} vs {len(expected)}")

    # Sample queries smoke test
    sample_sql_path = ROOT / "examples" / "sql" / "sample_queries.sql"
    if sample_sql_path.exists():
        conn.executescript(sample_sql_path.read_text(encoding="utf-8"))

    conn.close()

    # PostgreSQL sanity check (no MySQL-only keywords)
    pg_sql = (ROOT / "data" / "sql" / "algeria_postgresql.sql").read_text(encoding="utf-8")
    for forbidden in ("ENGINE=InnoDB", "SET FOREIGN_KEY_CHECKS", "SET NAMES utf8mb4", "START TRANSACTION"):
        if forbidden in pg_sql:
            fail(f"MySQL-specific syntax found in PostgreSQL file: {forbidden}")

    print(f"[OK] Validated {len(wilayas)} wilayas, {len(dairas)} dairas, {len(communes)} communes across JSON, CSV, and SQL.")


if __name__ == "__main__":
    main()
