#!/usr/bin/env python3
"""Regenerate split JSON, UTF-8 BOM CSV, GeoJSON, and SQL (MySQL, PostgreSQL, SQLite) exports from master JSON."""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MASTER_JSON = ROOT / "data" / "json" / "algeria_wilayas_dairas_communes.json"


def sql_str(s):
    if s is None:
        return "NULL"
    return "'" + str(s).replace("'", "''") + "'"


def sql_num(v):
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "1" if v else "0"
    if isinstance(v, int):
        return str(v)
    s = f"{float(v):.6f}".rstrip("0").rstrip(".")
    return s


def build_inserts(table, cols, rows_tuples, batch_size=100):
    if not rows_tuples:
        return [f"-- Data for {table} (0 rows)", ""]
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


def write_csv(path, fieldnames, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows:
            clean = {}
            for k in fieldnames:
                v = r.get(k)
                if v is None:
                    clean[k] = ""
                elif isinstance(v, bool):
                    clean[k] = "1" if v else "0"
                else:
                    clean[k] = v
            writer.writerow(clean)


def main():
    data = json.loads(MASTER_JSON.read_text(encoding="utf-8"))
    wilayas = data["wilayas"]
    dairas = data["dairas"]
    communes = data["communes"]
    bureaux_poste = data["bureaux_poste"]

    # 1. Split JSONs
    for name, rows in [
        ("wilayas", wilayas),
        ("dairas", dairas),
        ("communes", communes),
        ("bureaux_poste", bureaux_poste),
    ]:
        out_path = ROOT / "data" / "json" / f"{name}.json"
        out_path.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 2. CSVs (UTF-8 BOM for Microsoft Excel compatibility with Arabic)
    write_csv(
        ROOT / "data" / "csv" / "wilayas.csv",
        ["id", "nom_fr", "nom_ar", "code_postal_prefixe", "indicatif_tel", "wilaya_code_58", "wilaya_code_48", "annee_creation", "lat", "long"],
        wilayas,
    )
    write_csv(
        ROOT / "data" / "csv" / "dairas.csv",
        ["id", "nom_fr", "nom_ar", "type", "id_wilaya"],
        dairas,
    )
    write_csv(
        ROOT / "data" / "csv" / "communes.csv",
        ["id", "nom_fr", "nom_ar", "code_commune", "code_postal", "lat", "long", "id_daira"],
        communes,
    )
    write_csv(
        ROOT / "data" / "csv" / "bureaux_poste.csv",
        ["id", "code_postal", "code_postal_ancien", "nom_fr", "nom_ar", "classe", "adresse_fr", "adresse_ar", "lat", "long", "is_principal", "id_commune"],
        bureaux_poste,
    )

    # 3. GeoJSON for geolocated post offices
    geo_dir = ROOT / "data" / "geojson"
    geo_dir.mkdir(parents=True, exist_ok=True)
    c_map = {c["id"]: c for c in communes}
    d_map = {d["id"]: d for d in dairas}
    w_map = {w["id"]: w for w in wilayas}

    po_features = []
    for b in bureaux_poste:
        if b["lat"] is None or b["long"] is None:
            continue
        c = c_map[b["id_commune"]]
        d = d_map[c["id_daira"]]
        w = w_map[d["id_wilaya"]]
        po_features.append({
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [b["long"], b["lat"]]},
            "properties": {
                "id": b["id"],
                "code_postal": b["code_postal"],
                "code_postal_ancien": b["code_postal_ancien"],
                "nom_fr": b["nom_fr"],
                "nom_ar": b["nom_ar"],
                "classe": b["classe"],
                "adresse_fr": b["adresse_fr"],
                "is_principal": b["is_principal"],
                "id_commune": c["id"],
                "commune_fr": c["nom_fr"],
                "id_wilaya": w["id"],
                "wilaya_fr": w["nom_fr"],
            },
        })
    (geo_dir / "bureaux_poste.geojson").write_text(
        json.dumps({"type": "FeatureCollection", "features": po_features}, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    # 4. SQL Dumps (MySQL, PostgreSQL, SQLite)
    w_cols = ["id", "nom_fr", "nom_ar", "code_postal_prefixe", "indicatif_tel", "wilaya_code_58", "wilaya_code_48", "annee_creation", "latitude", "longitude"]
    d_cols = ["id", "nom_fr", "nom_ar", "type", "id_wilaya"]
    c_cols = ["id", "nom_fr", "nom_ar", "code_commune", "code_postal", "latitude", "longitude", "id_daira"]
    b_cols = ["id", "code_postal", "code_postal_ancien", "nom_fr", "nom_ar", "classe", "adresse_fr", "adresse_ar", "latitude", "longitude", "is_principal", "id_commune"]

    w_tuples = [
        (
            str(w["id"]), sql_str(w["nom_fr"]), sql_str(w["nom_ar"]),
            sql_str(w["code_postal_prefixe"]), sql_str(w["indicatif_tel"]),
            str(w["wilaya_code_58"]), str(w["wilaya_code_48"]), str(w["annee_creation"]),
            sql_num(w["lat"]), sql_num(w["long"]),
        )
        for w in wilayas
    ]
    d_tuples = [
        (str(d["id"]), sql_str(d["nom_fr"]), sql_str(d["nom_ar"]), sql_str(d["type"]), str(d["id_wilaya"]))
        for d in dairas
    ]
    c_tuples = [
        (
            str(c["id"]), sql_str(c["nom_fr"]), sql_str(c["nom_ar"]),
            str(c["code_commune"]), sql_str(c["code_postal"]),
            sql_num(c["lat"]), sql_num(c["long"]), str(c["id_daira"]),
        )
        for c in communes
    ]

    def b_tuples_for(engine):
        res = []
        for b in bureaux_poste:
            is_p = ("TRUE" if b["is_principal"] else "FALSE") if engine == "pg" else ("1" if b["is_principal"] else "0")
            res.append((
                str(b["id"]), sql_str(b["code_postal"]), sql_str(b["code_postal_ancien"]),
                sql_str(b["nom_fr"]), sql_str(b["nom_ar"]), sql_str(b["classe"]),
                sql_str(b["adresse_fr"]), sql_str(b["adresse_ar"]),
                sql_num(b["lat"]), sql_num(b["long"]), is_p, str(b["id_commune"]),
            ))
        return res

    # MySQL / MariaDB
    mysql_lines = [
        "-- Algeria-Cities v2.1.0 — MySQL / MariaDB (3NF, InnoDB, utf8mb4)",
        "-- 69 Wilayas | 551 Daïras/Circonscriptions | 1,541 Communes | 3,907 Bureaux de Poste",
        "SET NAMES utf8mb4;",
        "SET FOREIGN_KEY_CHECKS = 0;",
        "",
        "DROP TABLE IF EXISTS bureaux_poste;",
        "DROP TABLE IF EXISTS communes;",
        "DROP TABLE IF EXISTS dairas;",
        "DROP TABLE IF EXISTS wilayas;",
        "",
        "CREATE TABLE wilayas (",
        "    id INT UNSIGNED NOT NULL PRIMARY KEY,",
        "    nom_fr VARCHAR(100) NOT NULL,",
        "    nom_ar VARCHAR(100) NOT NULL,",
        "    code_postal_prefixe CHAR(2) NOT NULL,",
        "    indicatif_tel CHAR(3) NOT NULL,",
        "    wilaya_code_58 INT UNSIGNED NOT NULL,",
        "    wilaya_code_48 INT UNSIGNED NOT NULL,",
        "    annee_creation SMALLINT UNSIGNED NOT NULL,",
        "    latitude DECIMAL(9,6) NOT NULL,",
        "    longitude DECIMAL(9,6) NOT NULL",
        ") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;",
        "",
        "CREATE TABLE dairas (",
        "    id INT UNSIGNED NOT NULL PRIMARY KEY,",
        "    nom_fr VARCHAR(100) NOT NULL,",
        "    nom_ar VARCHAR(100) NOT NULL,",
        "    type VARCHAR(20) NOT NULL DEFAULT 'daira',",
        "    id_wilaya INT UNSIGNED NOT NULL,",
        "    KEY idx_dairas_wilaya (id_wilaya),",
        "    CONSTRAINT fk_dairas_wilaya FOREIGN KEY (id_wilaya) REFERENCES wilayas(id)",
        ") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;",
        "",
        "CREATE TABLE communes (",
        "    id INT UNSIGNED NOT NULL PRIMARY KEY,",
        "    nom_fr VARCHAR(120) NOT NULL,",
        "    nom_ar VARCHAR(120) NOT NULL,",
        "    code_commune INT UNSIGNED NOT NULL UNIQUE,",
        "    code_postal CHAR(5) NULL,",
        "    latitude DECIMAL(9,6) NOT NULL,",
        "    longitude DECIMAL(9,6) NOT NULL,",
        "    id_daira INT UNSIGNED NOT NULL,",
        "    KEY idx_communes_daira (id_daira),",
        "    KEY idx_communes_cp (code_postal),",
        "    CONSTRAINT fk_communes_daira FOREIGN KEY (id_daira) REFERENCES dairas(id)",
        ") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;",
        "",
        "CREATE TABLE bureaux_poste (",
        "    id INT UNSIGNED NOT NULL PRIMARY KEY,",
        "    code_postal CHAR(5) NOT NULL UNIQUE,",
        "    code_postal_ancien CHAR(5) NULL,",
        "    nom_fr VARCHAR(150) NOT NULL,",
        "    nom_ar VARCHAR(150) NULL,",
        "    classe VARCHAR(10) NULL,",
        "    adresse_fr VARCHAR(255) NULL,",
        "    adresse_ar VARCHAR(255) NULL,",
        "    latitude DECIMAL(9,6) NULL,",
        "    longitude DECIMAL(9,6) NULL,",
        "    is_principal TINYINT(1) NOT NULL DEFAULT 0,",
        "    id_commune INT UNSIGNED NOT NULL,",
        "    KEY idx_bp_commune (id_commune),",
        "    CONSTRAINT fk_bp_commune FOREIGN KEY (id_commune) REFERENCES communes(id)",
        ") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;",
        "",
    ]
    mysql_lines += build_inserts("wilayas", w_cols, w_tuples)
    mysql_lines += build_inserts("dairas", d_cols, d_tuples)
    mysql_lines += build_inserts("communes", c_cols, c_tuples)
    mysql_lines += build_inserts("bureaux_poste", b_cols, b_tuples_for("mysql"))
    mysql_lines.append("SET FOREIGN_KEY_CHECKS = 1;\n")
    (ROOT / "data" / "sql" / "algeria_mysql.sql").write_text("\n".join(mysql_lines), encoding="utf-8")

    # PostgreSQL
    pg_lines = [
        "-- Algeria-Cities v2.1.0 — PostgreSQL (3NF, UTF-8)",
        "-- 69 Wilayas | 551 Daïras/Circonscriptions | 1,541 Communes | 3,907 Bureaux de Poste",
        "BEGIN;",
        "",
        "DROP TABLE IF EXISTS bureaux_poste CASCADE;",
        "DROP TABLE IF EXISTS communes CASCADE;",
        "DROP TABLE IF EXISTS dairas CASCADE;",
        "DROP TABLE IF EXISTS wilayas CASCADE;",
        "",
        "CREATE TABLE wilayas (",
        "    id INTEGER PRIMARY KEY,",
        "    nom_fr VARCHAR(100) NOT NULL,",
        "    nom_ar VARCHAR(100) NOT NULL,",
        "    code_postal_prefixe CHAR(2) NOT NULL,",
        "    indicatif_tel CHAR(3) NOT NULL,",
        "    wilaya_code_58 INTEGER NOT NULL,",
        "    wilaya_code_48 INTEGER NOT NULL,",
        "    annee_creation SMALLINT NOT NULL,",
        "    latitude NUMERIC(9,6) NOT NULL,",
        "    longitude NUMERIC(9,6) NOT NULL",
        ");",
        "",
        "CREATE TABLE dairas (",
        "    id INTEGER PRIMARY KEY,",
        "    nom_fr VARCHAR(100) NOT NULL,",
        "    nom_ar VARCHAR(100) NOT NULL,",
        "    type VARCHAR(20) NOT NULL DEFAULT 'daira',",
        "    id_wilaya INTEGER NOT NULL REFERENCES wilayas(id)",
        ");",
        "CREATE INDEX idx_dairas_wilaya ON dairas(id_wilaya);",
        "",
        "CREATE TABLE communes (",
        "    id INTEGER PRIMARY KEY,",
        "    nom_fr VARCHAR(120) NOT NULL,",
        "    nom_ar VARCHAR(120) NOT NULL,",
        "    code_commune INTEGER NOT NULL UNIQUE,",
        "    code_postal CHAR(5) NULL,",
        "    latitude NUMERIC(9,6) NOT NULL,",
        "    longitude NUMERIC(9,6) NOT NULL,",
        "    id_daira INTEGER NOT NULL REFERENCES dairas(id)",
        ");",
        "CREATE INDEX idx_communes_daira ON communes(id_daira);",
        "CREATE INDEX idx_communes_cp ON communes(code_postal);",
        "",
        "CREATE TABLE bureaux_poste (",
        "    id INTEGER PRIMARY KEY,",
        "    code_postal CHAR(5) NOT NULL UNIQUE,",
        "    code_postal_ancien CHAR(5) NULL,",
        "    nom_fr VARCHAR(150) NOT NULL,",
        "    nom_ar VARCHAR(150) NULL,",
        "    classe VARCHAR(10) NULL,",
        "    adresse_fr VARCHAR(255) NULL,",
        "    adresse_ar VARCHAR(255) NULL,",
        "    latitude NUMERIC(9,6) NULL,",
        "    longitude NUMERIC(9,6) NULL,",
        "    is_principal BOOLEAN NOT NULL DEFAULT FALSE,",
        "    id_commune INTEGER NOT NULL REFERENCES communes(id)",
        ");",
        "CREATE INDEX idx_bp_commune ON bureaux_poste(id_commune);",
        "",
    ]
    pg_lines += build_inserts("wilayas", w_cols, w_tuples)
    pg_lines += build_inserts("dairas", d_cols, d_tuples)
    pg_lines += build_inserts("communes", c_cols, c_tuples)
    pg_lines += build_inserts("bureaux_poste", b_cols, b_tuples_for("pg"))
    pg_lines.append("COMMIT;\n")
    (ROOT / "data" / "sql" / "algeria_postgresql.sql").write_text("\n".join(pg_lines), encoding="utf-8")

    # SQLite 3
    sq_lines = [
        "-- Algeria-Cities v2.1.0 — SQLite 3 (3NF, Foreign Keys Enabled)",
        "PRAGMA foreign_keys = ON;",
        "BEGIN TRANSACTION;",
        "",
        "DROP TABLE IF EXISTS bureaux_poste;",
        "DROP TABLE IF EXISTS communes;",
        "DROP TABLE IF EXISTS dairas;",
        "DROP TABLE IF EXISTS wilayas;",
        "",
        "CREATE TABLE wilayas (",
        "    id INTEGER PRIMARY KEY,",
        "    nom_fr TEXT NOT NULL,",
        "    nom_ar TEXT NOT NULL,",
        "    code_postal_prefixe TEXT NOT NULL,",
        "    indicatif_tel TEXT NOT NULL,",
        "    wilaya_code_58 INTEGER NOT NULL,",
        "    wilaya_code_48 INTEGER NOT NULL,",
        "    annee_creation INTEGER NOT NULL,",
        "    latitude REAL NOT NULL,",
        "    longitude REAL NOT NULL",
        ");",
        "",
        "CREATE TABLE dairas (",
        "    id INTEGER PRIMARY KEY,",
        "    nom_fr TEXT NOT NULL,",
        "    nom_ar TEXT NOT NULL,",
        "    type TEXT NOT NULL DEFAULT 'daira',",
        "    id_wilaya INTEGER NOT NULL REFERENCES wilayas(id)",
        ");",
        "CREATE INDEX idx_dairas_wilaya ON dairas(id_wilaya);",
        "",
        "CREATE TABLE communes (",
        "    id INTEGER PRIMARY KEY,",
        "    nom_fr TEXT NOT NULL,",
        "    nom_ar TEXT NOT NULL,",
        "    code_commune INTEGER NOT NULL UNIQUE,",
        "    code_postal TEXT NULL,",
        "    latitude REAL NOT NULL,",
        "    longitude REAL NOT NULL,",
        "    id_daira INTEGER NOT NULL REFERENCES dairas(id)",
        ");",
        "CREATE INDEX idx_communes_daira ON communes(id_daira);",
        "CREATE INDEX idx_communes_cp ON communes(code_postal);",
        "",
        "CREATE TABLE bureaux_poste (",
        "    id INTEGER PRIMARY KEY,",
        "    code_postal TEXT NOT NULL UNIQUE,",
        "    code_postal_ancien TEXT NULL,",
        "    nom_fr TEXT NOT NULL,",
        "    nom_ar TEXT NULL,",
        "    classe TEXT NULL,",
        "    adresse_fr TEXT NULL,",
        "    adresse_ar TEXT NULL,",
        "    latitude REAL NULL,",
        "    longitude REAL NULL,",
        "    is_principal INTEGER NOT NULL DEFAULT 0,",
        "    id_commune INTEGER NOT NULL REFERENCES communes(id)",
        ");",
        "CREATE INDEX idx_bp_commune ON bureaux_poste(id_commune);",
        "",
    ]
    sq_lines += build_inserts("wilayas", w_cols, w_tuples)
    sq_lines += build_inserts("dairas", d_cols, d_tuples)
    sq_lines += build_inserts("communes", c_cols, c_tuples)
    sq_lines += build_inserts("bureaux_poste", b_cols, b_tuples_for("sqlite"))
    sq_lines.append("COMMIT;\n")
    (ROOT / "data" / "sql" / "algeria_sqlite.sql").write_text("\n".join(sq_lines), encoding="utf-8")

    print(f"[OK] Exports regenerated: {len(wilayas)} wilayas, {len(dairas)} dairas, {len(communes)} communes, {len(bureaux_poste)} bureaux_poste ({len(po_features)} GeoJSON features).")


if __name__ == "__main__":
    main()
