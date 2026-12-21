#!/usr/bin/env python3
"""Forensic offline auditor for Algeria-Cities (3NF, GPS precision/duplicates/outliers, postal codes, XSS/SQL safety)."""

import csv
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MASTER_JSON = ROOT / "data" / "json" / "algeria_wilayas_dairas_communes.json"
FORBIDDEN_CHARS = re.compile(r"[<>;\\"]")
POSTAL_RE = re.compile(r"^\d{5}$")


def dec_places(val: float) -> int:
    s = f"{val:.10f}".rstrip("0")
    return len(s.split(".")[1]) if "." in s else 0


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def main() -> None:
    if not MASTER_JSON.exists():
        print(f"[ERROR] Master JSON not found at {MASTER_JSON}", file=sys.stderr)
        sys.exit(1)

    data = json.loads(MASTER_JSON.read_text(encoding="utf-8"))
    wilayas = {w["id"]: w for w in data["wilayas"]}
    dairas = {d["id"]: d for d in data["dairas"]}
    communes = data["communes"]

    # 1. Security & string hygiene
    unsafe = []
    for tbl in ("wilayas", "dairas", "communes"):
        for row in data[tbl]:
            for field in ("nom_fr", "nom_ar"):
                val = str(row.get(field, ""))
                if not val.strip() or FORBIDDEN_CHARS.search(val):
                    unsafe.append((tbl, row["id"], field, val))

    # 2. Postal code validation (if present)
    postal_present = sum(1 for c in communes if c.get("code_postal"))
    bad_postal = [
        (c["id"], c["nom_fr"], c.get("code_postal"))
        for c in communes
        if c.get("code_postal") is not None
        and c.get("code_postal") != ""
        and not POSTAL_RE.match(str(c["code_postal"]))
    ]

    # 3. GPS quality audit
    lon_counts = Counter(c["long"] for c in communes)
    lat_counts = Counter(c["lat"] for c in communes)
    pair_counts = Counter((c["lat"], c["long"]) for c in communes)

    by_w = defaultdict(list)
    for c in communes:
        by_w[dairas[c["id_daira"]]["id_wilaya"]].append(c)

    w_medians = {}
    for wid, cs in by_w.items():
        lats = sorted(c["lat"] for c in cs)
        lons = sorted(c["long"] for c in cs)
        w_medians[wid] = (lats[len(lats) // 2], lons[len(lons) // 2])

    issues = []
    for c in communes:
        d = dairas[c["id_daira"]]
        w = wilayas[d["id_wilaya"]]
        lat, lon = float(c["lat"]), float(c["long"])
        dlat, dlon = dec_places(lat), dec_places(lon)
        mlat, mlon = w_medians[w["id"]]
        dist = haversine_km(lat, lon, mlat, mlon)
        thresh = 300 if mlat < 32.0 else 90

        flags = []
        if not (18.9 <= lat <= 37.15 and -8.7 <= lon <= 12.0):
            flags.append("OUT_OF_ALGERIA_BOUNDS")
        if pair_counts[(lat, lon)] > 1:
            flags.append("EXACT_DUPLICATE_PAIR")
        if dist > thresh:
            flags.append(f"SPATIAL_OUTLIER({dist:.1f}km)")
        if lon_counts[lon] >= 3:
            flags.append(f"REPEATED_LONG(x{lon_counts[lon]})")
        if lat_counts[lat] >= 3:
            flags.append(f"REPEATED_LAT(x{lat_counts[lat]})")
        if dlat <= 2 or dlon <= 2:
            flags.append(f"LOW_PRECISION({dlat},{dlon})")
        if flags:
            issues.append((w["id"], w["nom_fr"], c["id"], c["nom_fr"], lat, lon, "; ".join(flags)))

    print(f"Wilayas: {len(wilayas)} | Dairas: {len(dairas)} | Communes: {len(communes)}")
    print(f"Unsafe/empty names: {len(unsafe)}")
    print(f"Postal codes populated: {postal_present}/{len(communes)} | Invalid format: {len(bad_postal)}")
    print(f"GPS issues flagged (high/critical): {len(issues)}")

    out_csv = ROOT / "audit_gps_report.csv"
    with out_csv.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["wilaya_id", "wilaya_fr", "commune_id", "commune_fr", "lat", "long", "flags"])
        writer.writerows(issues)
    print(f"Wrote detailed report to {out_csv}")


if __name__ == "__main__":
    main()
