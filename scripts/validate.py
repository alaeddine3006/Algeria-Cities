#!/usr/bin/env python3
"""Recursive validator for Algeria-Cities v2.2.0:
- 3NF schema & unique IDs across wilayas (69), dairas (551), communes (1,541), bureaux_poste (3,907)
- Recursive hierarchy check: Wilaya -> Daïra/Circonscription -> Commune -> Bureau de poste
- Official format checks: indicatif_tel (ARPCE), code_postal (Algérie Poste), code_commune (ONS)
- Security & encoding hygiene: zero mojibake, zero Arabic tatweel, zero HTML/SQL injection chars
- GPS bounding box & uniqueness checks
- Full export parity: split JSON, CSV, SQLite live execution, GeoJSON, and Static REST API v1
"""

import csv
import json
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORBIDDEN_CHARS = re.compile(r'[<>;\\"]')
MOJIBAKE_RE = re.compile(r'Ã|Â|â€')
PREFIX_RE = re.compile(r"^(0[1-9]|[1-3][0-9]|4[0-8])$")
POSTAL_RE = re.compile(r"^(0[1-9]|[1-4][0-9]|5[0-8])\d{3}$")
PHONE_RE = re.compile(r"^0(2[1345679]|3[12345678]|4[135689])$")


def fail(msg: str) -> None:
    print(f"[FAIL] {msg}", file=sys.stderr)
    sys.exit(1)


def check_text_safe(table: str, row_id: int, field: str, val, allow_null: bool = False) -> None:
    if val is None:
        if allow_null:
            return
        fail(f"Null value in {table} #{row_id}.{field}")
    if not isinstance(val, str) or not val.strip():
        fail(f"Empty string in {table} #{row_id}.{field}")
    if FORBIDDEN_CHARS.search(val):
        fail(f"Forbidden character in {table} #{row_id}.{field}: {val!r}")
    if MOJIBAKE_RE.search(val):
        fail(f"UTF-8 mojibake artifact in {table} #{row_id}.{field}: {val!r}")
    if "ـ" in val:
        fail(f"Arabic tatweel found in {table} #{row_id}.{field}: {val!r}")


def recursive_tree_audit(wilayas, dairas, communes, bureaux) -> dict:
    """Recursively walk Wilaya -> Daïra -> Commune -> Bureau de poste to verify 100% reachability."""
    d_by_w = {}
    for d in dairas:
        d_by_w.setdefault(d["id_wilaya"], []).append(d)
    c_by_d = {}
    for c in communes:
        c_by_d.setdefault(c["id_daira"], []).append(c)
    b_by_c = {}
    for b in bureaux:
        b_by_c.setdefault(b["id_commune"], []).append(b)

    visited = {"wilayas": 0, "dairas": 0, "communes": 0, "bureaux_poste": 0}

    def walk(level: str, nodes: list) -> None:
        for node in nodes:
            visited[level] += 1
            if level == "wilayas":
                children = d_by_w.get(node["id"], [])
                if not children:
                    fail(f"Wilaya #{node['id']} ({node['nom_fr']}) has 0 dairas")
                walk("dairas", children)
            elif level == "dairas":
                children = c_by_d.get(node["id"], [])
                if not children:
                    fail(f"Daira #{node['id']} ({node['nom_fr']}) has 0 communes")
                walk("communes", children)
            elif level == "communes":
                walk("bureaux_poste", b_by_c.get(node["id"], []))

    walk("wilayas", wilayas)
    return visited


def main() -> None:
    master_path = ROOT / "data" / "json" / "algeria_wilayas_dairas_communes.json"
    master = json.loads(master_path.read_text(encoding="utf-8"))

    for key in ("wilayas", "dairas", "communes", "bureaux_poste"):
        if key not in master or not isinstance(master[key], list):
            fail(f"Missing or invalid top-level key: {key}")

    wilayas = master["wilayas"]
    dairas = master["dairas"]
    communes = master["communes"]
    bureaux = master["bureaux_poste"]

    if len(wilayas) != 69:
        fail(f"Expected 69 wilayas, got {len(wilayas)}")
    if len(dairas) != 551:
        fail(f"Expected 551 dairas/circonscriptions, got {len(dairas)}")
    if len(communes) != 1541:
        fail(f"Expected 1,541 communes, got {len(communes)}")
    if len(bureaux) != 3907:
        fail(f"Expected 3,907 bureaux de poste, got {len(bureaux)}")

    for name, rows in [("wilayas", wilayas), ("dairas", dairas), ("communes", communes), ("bureaux_poste", bureaux)]:
        ids = [r["id"] for r in rows]
        if len(set(ids)) != len(ids):
            fail(f"Duplicate IDs in {name}")

    w_map = {w["id"]: w for w in wilayas}
    d_map = {d["id"]: d for d in dairas}
    c_map = {c["id"]: c for c in communes}

    # Wilayas validation
    for w in wilayas:
        check_text_safe("wilayas", w["id"], "nom_fr", w["nom_fr"])
        check_text_safe("wilayas", w["id"], "nom_ar", w["nom_ar"])
        if not PREFIX_RE.match(str(w.get("code_postal_prefixe", ""))):
            fail(f"Invalid code_postal_prefixe in wilaya #{w['id']}: {w.get('code_postal_prefixe')}")
        if not PHONE_RE.match(str(w.get("indicatif_tel", ""))):
            fail(f"Invalid indicatif_tel in wilaya #{w['id']}: {w.get('indicatif_tel')}")
        if not (18.5 <= float(w["lat"]) <= 38.0 and -9.0 <= float(w["long"]) <= 12.5):
            fail(f"Wilaya #{w['id']} coordinates out of bounds")

    # Dairas validation
    for d in dairas:
        check_text_safe("dairas", d["id"], "nom_fr", d["nom_fr"])
        check_text_safe("dairas", d["id"], "nom_ar", d["nom_ar"])
        if d.get("type") not in ("daira", "circonscription"):
            fail(f"Invalid daira type in #{d['id']}: {d.get('type')}")
        if d["id_wilaya"] not in w_map:
            fail(f"Orphan daira #{d['id']} -> wilaya {d['id_wilaya']}")

    # Communes validation
    seen_cc = set()
    seen_coords = set()
    null_cp = []
    for c in communes:
        check_text_safe("communes", c["id"], "nom_fr", c["nom_fr"])
        check_text_safe("communes", c["id"], "nom_ar", c["nom_ar"])
        if c["id_daira"] not in d_map:
            fail(f"Orphan commune #{c['id']} -> daira {c['id_daira']}")
        cc = c["code_commune"]
        if cc in seen_cc:
            fail(f"Duplicate ONS code_commune {cc}")
        seen_cc.add(cc)
        lat, lng = float(c["lat"]), float(c["long"])
        if not (18.5 <= lat <= 38.0 and -9.0 <= lng <= 12.5):
            fail(f"Commune #{c['id']} coordinates out of Algeria bbox: ({lat}, {lng})")
        if (lat, lng) in seen_coords:
            fail(f"Exact duplicate coordinates ({lat}, {lng}) on commune #{c['id']}")
        seen_coords.add((lat, lng))
        cp = c.get("code_postal")
        if cp is None:
            null_cp.append((c["id"], c["code_commune"], c["nom_fr"]))
        elif not POSTAL_RE.match(str(cp)):
            fail(f"Invalid commune code_postal {cp!r} in #{c['id']}")

    if len(null_cp) != 1 or null_cp[0][1] != 561:
        fail(f"Expected only Larbaa (0561) without postal_code, found: {null_cp}")

    # Bureaux de poste validation
    seen_bp_cp = set()
    for b in bureaux:
        cp = b["code_postal"]
        if not POSTAL_RE.match(str(cp)):
            fail(f"Invalid bureau code_postal {cp!r} in #{b['id']}")
        if cp in seen_bp_cp:
            fail(f"Duplicate bureau code_postal {cp}")
        seen_bp_cp.add(cp)
        check_text_safe("bureaux_poste", b["id"], "nom_fr", b["nom_fr"])
        check_text_safe("bureaux_poste", b["id"], "nom_ar", b.get("nom_ar"), allow_null=True)
        check_text_safe("bureaux_poste", b["id"], "adresse_fr", b.get("adresse_fr"), allow_null=True)
        check_text_safe("bureaux_poste", b["id"], "adresse_ar", b.get("adresse_ar"), allow_null=True)
        if b["id_commune"] not in c_map:
            fail(f"Orphan bureau #{b['id']} -> commune {b['id_commune']}")
        if b["lat"] is not None and b["long"] is not None:
            if not (18.5 <= float(b["lat"]) <= 38.0 and -9.0 <= float(b["long"]) <= 12.5):
                fail(f"Bureau #{b['id']} coordinates out of bounds")

    # Recursive tree reachability audit
    visited = recursive_tree_audit(wilayas, dairas, communes, bureaux)
    if visited != {"wilayas": 69, "dairas": 551, "communes": 1541, "bureaux_poste": 3907}:
        fail(f"Recursive tree mismatch: {visited}")

    # Split JSON & CSV parity
    for name, expected in [("wilayas", 69), ("dairas", 551), ("communes", 1541), ("bureaux_poste", 3907)]:
        split_rows = json.loads((ROOT / "data" / "json" / f"{name}.json").read_text(encoding="utf-8"))
        if len(split_rows) != expected:
            fail(f"Split JSON {name}.json count mismatch: {len(split_rows)} != {expected}")
        with (ROOT / "data" / "csv" / f"{name}.csv").open("r", encoding="utf-8-sig") as f:
            csv_count = sum(1 for _ in csv.DictReader(f))
        if csv_count != expected:
            fail(f"CSV {name}.csv count mismatch: {csv_count} != {expected}")

    # Live SQLite execution & FK integrity check
    sql_text = (ROOT / "data" / "sql" / "algeria_sqlite.sql").read_text(encoding="utf-8")
    con = sqlite3.connect(":memory:")
    con.executescript(sql_text)
    fk_errors = con.execute("PRAGMA foreign_key_check;").fetchall()
    if fk_errors:
        fail(f"SQLite foreign key errors: {fk_errors[:5]}")
    for tbl, expected in [("wilayas", 69), ("dairas", 551), ("communes", 1541), ("bureaux_poste", 3907)]:
        cnt = con.execute(f"SELECT COUNT(*) FROM {tbl};").fetchone()[0]
        if cnt != expected:
            fail(f"SQLite table {tbl} count mismatch: {cnt} != {expected}")
    con.close()

    # Static REST API v1 parity
    api_wilayas = json.loads((ROOT / "api" / "v1" / "wilayas.json").read_text(encoding="utf-8"))
    if len(api_wilayas) != 69:
        fail(f"API wilayas.json count mismatch: {len(api_wilayas)}")
    api_dairas = json.loads((ROOT / "api" / "v1" / "dairas.json").read_text(encoding="utf-8"))
    if len(api_dairas) != 551:
        fail(f"API dairas.json count mismatch: {len(api_dairas)}")
    if not (ROOT / "api" / "openapi.yaml").exists():
        fail("Missing api/openapi.yaml")
    if not (ROOT / "assets" / "algeria-69-wilayas.svg").exists():
        fail("Missing assets/algeria-69-wilayas.svg")
    if not (ROOT / "docs" / "index.html").exists():
        fail("Missing docs/index.html")


    # GeoJSON Administrative Boundaries Suite validation (v2.2.0)
    geojson_dir = ROOT / "data" / "geojson"
    expected_geojson = {
        "wilayas-69-boundaries.geojson": 69,
        "wilayas-69-boundaries-detailed.geojson": 69,
        "wilayas-59-69-new-2026.geojson": 11,
        "wilayas-59-69-new-2026-detailed.geojson": 11,
        "communes-1541-boundaries.geojson": 1541,
        "communes-new-wilayas-59-69.geojson": 108,
        "bureaux_poste.geojson": 3894,
    }
    gj_loaded = {}
    for gname, expected_n in expected_geojson.items():
        gpath = geojson_dir / gname
        if not gpath.exists():
            fail(f"Missing GeoJSON layer: data/geojson/{gname}")
        gobj = json.loads(gpath.read_text(encoding="utf-8"))
        if gobj.get("type") != "FeatureCollection" or not isinstance(gobj.get("features"), list):
            fail(f"Invalid GeoJSON FeatureCollection: {gname}")
        if len(gobj["features"]) != expected_n:
            fail(f"GeoJSON {gname} feature count mismatch: {len(gobj['features'])} != {expected_n}")
        gj_loaded[gname] = gobj

    # Verify non-null enriched metadata on all 4 wilaya boundary GeoJSONs
    for wgj_name in [
        "wilayas-69-boundaries.geojson",
        "wilayas-69-boundaries-detailed.geojson",
        "wilayas-59-69-new-2026.geojson",
        "wilayas-59-69-new-2026-detailed.geojson",
    ]:
        for ft in gj_loaded[wgj_name]["features"]:
            pr = ft.get("properties", {})
            for req_key in ("code", "code_str", "name_fr", "name_ar", "phone_code", "postal_code_prefix", "communes_count", "dairas_count"):
                if pr.get(req_key) is None:
                    fail(f"Null/missing property {req_key!r} in {wgj_name} feature {pr.get('code')}")

    # Verify 100% (wilaya_code, code_commune) parity between communes.json and communes-1541-boundaries.geojson
    repo_wc_cc = {(d_map[c["id_daira"]]["id_wilaya"], int(c["code_commune"])) for c in communes}
    gj_wc_cc = {(int(ft["properties"]["wilaya_code"]), int(ft["properties"]["code_commune"])) for ft in gj_loaded["communes-1541-boundaries.geojson"]["features"]}
    if repo_wc_cc != gj_wc_cc:
        fail(f"GeoJSON communes-1541 parity mismatch vs communes.json: only_repo={len(repo_wc_cc - gj_wc_cc)}, only_gj={len(gj_wc_cc - repo_wc_cc)}")

    gj_new_wc_cc = {(int(ft["properties"]["wilaya_code"]), int(ft["properties"]["code_commune"])) for ft in gj_loaded["communes-new-wilayas-59-69.geojson"]["features"]}
    repo_new_wc_cc = {(wc, cc) for (wc, cc) in repo_wc_cc if wc >= 59}
    if gj_new_wc_cc != repo_new_wc_cc:
        fail("GeoJSON communes-new-wilayas-59-69 parity mismatch vs communes.json")

    # Optional Shapely topological check when installed locally
    try:
        from shapely.geometry import shape as _shape
        from shapely.ops import unary_union as _unary_union
        _c_new_by_w = {}
        for ft in gj_loaded["communes-new-wilayas-59-69.geojson"]["features"]:
            _c_new_by_w.setdefault(int(ft["properties"]["wilaya_code"]), []).append(_shape(ft["geometry"]))
        for ft in gj_loaded["wilayas-59-69-new-2026-detailed.geojson"]["features"]:
            _code = int(ft["properties"]["code"])
            _wg = _shape(ft["geometry"])
            if not _wg.is_valid:
                fail(f"Invalid detailed geometry for new wilaya #{_code}")
            _u = _unary_union(_c_new_by_w[_code])
            _iou = _wg.intersection(_u).area / _wg.union(_u).area
            if _iou < 0.999999:
                fail(f"Detailed new wilaya #{_code} IoU vs communes union = {_iou:.6f} < 0.999999")
    except ImportError:
        pass

    print("[PASS] Algeria-Cities v2.2.0 validation succeeded!")
    print(f"       Recursive tree verified: {visited}")
    print("       Formats verified: Master JSON, Split JSON, CSV (UTF-8 BOM), SQLite live FK check, GeoJSON, Static REST API v1, SVG Map.")


if __name__ == "__main__":
    main()
