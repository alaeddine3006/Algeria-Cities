#!/usr/bin/env python3
"""Regenerate split JSON, CSV, and SQL exports from the master normalized JSON."""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MASTER_JSON = ROOT / "data" / "json" / "algeria_wilayas_dairas_communes.json"


def sql_str(s: str) -> str:
    return "'" + s.replace("'", "''") + "'"


def sql_num(v) -> str:
    if isinstance(v, int):
        return str(v)
    s = repr(v)
    if "e" in s or "E" in s:
        s = f"{v:.9f}".rstrip("0").rstrip(".")
    return s


def build_inserts(table: str, cols: list[str], rows_tuples: list[tuple[str, ...]], batch_size: int = 100) -> list[str]:
    out = [f"-- Data for {table} ({len(rows_tuples)} rows)"]
    col_str = ", ".join(cols)
    for i in range(0, len(rows_tuples), batch_size):
        batch = rows_tuples[i : i + batch_size]
        out.append(f"INSERT INTO {table} ({col_str}) VALUES")
        for j, tup in enumerate(batch):
            sep = "," if j < len(batch) - 1 else ";"
            out.append(f"    ({', '.join(tup)}){sep}")
        out.append("")
    return out


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    data = json.loads(MASTER_JSON.read_text(encoding="utf-8"))
    wilayas = data["wilayas"]
    dairas = data["dairas"]
    communes = data["communes"]

    # Split JSONs
    for name, rows in [("wilayas", wilayas), ("dairas", dairas), ("communes", communes)]:
        out_path = ROOT / "data" / "json" / f"{name}.json"
        out_path.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # CSVs (UTF-8 BOM for Microsoft Excel compatibility with Arabic)
    write_csv(ROOT / "data" / "csv" / "wilayas.csv", ["id", "nom_fr", "nom_ar"], wilayas)
    write_csv(ROOT / "data" / "csv" / "dairas.csv", ["id", "nom_fr", "nom_ar", "id_wilaya"], dairas)
    write_csv(
        ROOT / "data" / "csv" / "communes.csv",
        ["id", "nom_fr", "nom_ar", "code_commune", "lat", "long", "id_daira"],
        communes,
    )

    w_tuples = [(str(w["id"]), sql_str(w["nom_fr"]), sql_str(w["nom_ar"])) for w in wilayas]
    d_tuples = [(str(d["id"]), sql_str(d["nom_fr"]), sql_str(d["nom_ar"]), str(d["id_wilaya"])) for d in dairas]
    c_tuples = [
        (
            str(c["id"]),
            sql_str(c["nom_fr"]),
            sql_str(c["nom_ar"]),
            str(c["code_commune"]),
            sql_num(c["lat"]),
            sql_num(c["long"]),
            str(c["id_daira"]),
        )
        for c in communes
    ]

    header_common = [
        "-- ============================================================================",
        f"-- Algeria Administrative Divisions ({len(wilayas)} Wilayas, {len(dairas)} Dairas, {len(communes)} Communes)",
    ]

    # MySQL / MariaDB
    mysql = header_common + [
        "-- Normalized Relational SQL Schema & Data (MySQL / MariaDB, UTF-8 / utf8mb4)",
        "-- Source: data/json/algeria_wilayas_dairas_communes.json",
        "-- Note: JSON keys 'lat'/'long' are mapped to 'latitude'/'longitude'.",
        "-- ============================================================================",
        "",
        "SET NAMES utf8mb4;",
        "SET FOREIGN_KEY_CHECKS = 0;",
        "",
        "-- Uncomment to reset existing tables:",
        "-- DROP TABLE IF EXISTS communes;",
        "-- DROP TABLE IF EXISTS dairas;",
        "-- DROP TABLE IF EXISTS wilayas;",
        "",
        "CREATE TABLE wilayas (",
        "    id INT NOT NULL PRIMARY KEY,",
        "    nom_fr VARCHAR(100) NOT NULL,",
        "    nom_ar VARCHAR(100) NOT NULL",
        ") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;",
        "",
        "CREATE TABLE dairas (",
        "    id INT NOT NULL PRIMARY KEY,",
        "    nom_fr VARCHAR(100) NOT NULL,",
        "    nom_ar VARCHAR(100) NOT NULL,",
        "    id_wilaya INT NOT NULL,",
        "    CONSTRAINT fk_dairas_wilaya",
        "        FOREIGN KEY (id_wilaya) REFERENCES wilayas (id)",
        "        ON UPDATE CASCADE ON DELETE RESTRICT",
        ") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;",
        "",
        "CREATE INDEX idx_dairas_wilaya ON dairas (id_wilaya);",
        "",
        "CREATE TABLE communes (",
        "    id INT NOT NULL PRIMARY KEY,",
        "    nom_fr VARCHAR(100) NOT NULL,",
        "    nom_ar VARCHAR(100) NOT NULL,",
        "    code_commune INT NOT NULL,",
        "    latitude DECIMAL(11, 8) NOT NULL,",
        "    longitude DECIMAL(12, 9) NOT NULL,",
        "    id_daira INT NOT NULL,",
        "    CONSTRAINT fk_communes_daira",
        "        FOREIGN KEY (id_daira) REFERENCES dairas (id)",
        "        ON UPDATE CASCADE ON DELETE RESTRICT",
        ") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;",
        "",
        "CREATE INDEX idx_communes_daira ON communes (id_daira);",
        "CREATE INDEX idx_communes_code ON communes (code_commune);",
        "",
        "START TRANSACTION;",
        "",
    ]
    mysql += build_inserts("wilayas", ["id", "nom_fr", "nom_ar"], w_tuples)
    mysql += build_inserts("dairas", ["id", "nom_fr", "nom_ar", "id_wilaya"], d_tuples)
    mysql += build_inserts("communes", ["id", "nom_fr", "nom_ar", "code_commune", "latitude", "longitude", "id_daira"], c_tuples)
    mysql += ["COMMIT;", "SET FOREIGN_KEY_CHECKS = 1;", ""]
    (ROOT / "data" / "sql" / "algeria_mysql.sql").write_text("\n".join(mysql), encoding="utf-8")

    # PostgreSQL
    pg = header_common + [
        "-- Normalized Relational SQL Schema & Data (PostgreSQL, UTF-8)",
        "-- Source: data/json/algeria_wilayas_dairas_communes.json",
        "-- Note: JSON keys 'lat'/'long' are mapped to 'latitude'/'longitude'.",
        "-- ============================================================================",
        "",
        "BEGIN;",
        "",
        "-- Uncomment to reset existing tables:",
        "-- DROP TABLE IF EXISTS communes;",
        "-- DROP TABLE IF EXISTS dairas;",
        "-- DROP TABLE IF EXISTS wilayas;",
        "",
        "CREATE TABLE wilayas (",
        "    id INTEGER PRIMARY KEY,",
        "    nom_fr VARCHAR(100) NOT NULL,",
        "    nom_ar VARCHAR(100) NOT NULL",
        ");",
        "",
        "CREATE TABLE dairas (",
        "    id INTEGER PRIMARY KEY,",
        "    nom_fr VARCHAR(100) NOT NULL,",
        "    nom_ar VARCHAR(100) NOT NULL,",
        "    id_wilaya INTEGER NOT NULL REFERENCES wilayas (id) ON UPDATE CASCADE ON DELETE RESTRICT",
        ");",
        "",
        "CREATE INDEX idx_dairas_wilaya ON dairas (id_wilaya);",
        "",
        "CREATE TABLE communes (",
        "    id INTEGER PRIMARY KEY,",
        "    nom_fr VARCHAR(100) NOT NULL,",
        "    nom_ar VARCHAR(100) NOT NULL,",
        "    code_commune INTEGER NOT NULL,",
        "    latitude NUMERIC(11, 8) NOT NULL,",
        "    longitude NUMERIC(12, 9) NOT NULL,",
        "    id_daira INTEGER NOT NULL REFERENCES dairas (id) ON UPDATE CASCADE ON DELETE RESTRICT",
        ");",
        "",
        "CREATE INDEX idx_communes_daira ON communes (id_daira);",
        "CREATE INDEX idx_communes_code ON communes (code_commune);",
        "",
    ]
    pg += build_inserts("wilayas", ["id", "nom_fr", "nom_ar"], w_tuples)
    pg += build_inserts("dairas", ["id", "nom_fr", "nom_ar", "id_wilaya"], d_tuples)
    pg += build_inserts("communes", ["id", "nom_fr", "nom_ar", "code_commune", "latitude", "longitude", "id_daira"], c_tuples)
    pg += ["COMMIT;", ""]
    (ROOT / "data" / "sql" / "algeria_postgresql.sql").write_text("\n".join(pg), encoding="utf-8")

    # SQLite
    sq = header_common + [
        "-- Normalized Relational SQL Schema & Data (SQLite 3, UTF-8)",
        "-- Source: data/json/algeria_wilayas_dairas_communes.json",
        "-- Note: JSON keys 'lat'/'long' are mapped to 'latitude'/'longitude'.",
        "-- ============================================================================",
        "",
        "PRAGMA foreign_keys = ON;",
        "",
        "BEGIN TRANSACTION;",
        "",
        "-- Uncomment to reset existing tables:",
        "-- DROP TABLE IF EXISTS communes;",
        "-- DROP TABLE IF EXISTS dairas;",
        "-- DROP TABLE IF EXISTS wilayas;",
        "",
        "CREATE TABLE wilayas (",
        "    id INTEGER PRIMARY KEY,",
        "    nom_fr TEXT NOT NULL,",
        "    nom_ar TEXT NOT NULL",
        ");",
        "",
        "CREATE TABLE dairas (",
        "    id INTEGER PRIMARY KEY,",
        "    nom_fr TEXT NOT NULL,",
        "    nom_ar TEXT NOT NULL,",
        "    id_wilaya INTEGER NOT NULL,",
        "    FOREIGN KEY (id_wilaya) REFERENCES wilayas (id) ON UPDATE CASCADE ON DELETE RESTRICT",
        ");",
        "",
        "CREATE INDEX idx_dairas_wilaya ON dairas (id_wilaya);",
        "",
        "CREATE TABLE communes (",
        "    id INTEGER PRIMARY KEY,",
        "    nom_fr TEXT NOT NULL,",
        "    nom_ar TEXT NOT NULL,",
        "    code_commune INTEGER NOT NULL,",
        "    latitude REAL NOT NULL,",
        "    longitude REAL NOT NULL,",
        "    id_daira INTEGER NOT NULL,",
        "    FOREIGN KEY (id_daira) REFERENCES dairas (id) ON UPDATE CASCADE ON DELETE RESTRICT",
        ");",
        "",
        "CREATE INDEX idx_communes_daira ON communes (id_daira);",
        "CREATE INDEX idx_communes_code ON communes (code_commune);",
        "",
    ]
    sq += build_inserts("wilayas", ["id", "nom_fr", "nom_ar"], w_tuples)
    sq += build_inserts("dairas", ["id", "nom_fr", "nom_ar", "id_wilaya"], d_tuples)
    sq += build_inserts("communes", ["id", "nom_fr", "nom_ar", "code_commune", "latitude", "longitude", "id_daira"], c_tuples)
    sq += ["COMMIT;", ""]
    (ROOT / "data" / "sql" / "algeria_sqlite.sql").write_text("\n".join(sq), encoding="utf-8")

    print(f"Exports regenerated: {len(wilayas)} wilayas, {len(dairas)} dairas, {len(communes)} communes.")


if __name__ == "__main__":
    main()
