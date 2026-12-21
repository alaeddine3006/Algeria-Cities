#!/usr/bin/env python3
"""Merge human-approved official overrides (JORADP, OSM GPS 6-dec, Algérie Poste CHAR(5)) into master JSON and log diffs.

Usage:
    python scripts/apply_verified_updates.py \
      --master data/json/algeria_wilayas_dairas_communes.json \
      --gps-csv overrides/gps_osm_candidates.csv \
      --postal-csv overrides/postal_codes_verified.csv \
      --joradp-csv overrides/joradp_fixes.csv \
      --diff-out DIFF_v2.1.md
"""

import argparse
import csv
import json
import re
from pathlib import Path

POSTAL_RE = re.compile(r"^\d{5}$")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--master", required=True)
    parser.add_argument("--gps-csv", default=None)
    parser.add_argument("--postal-csv", default=None)
    parser.add_argument("--joradp-csv", default=None)
    parser.add_argument("--diff-out", default="DIFF_v2.1.md")
    args = parser.parse_args()

    master_path = Path(args.master)
    data = json.loads(master_path.read_text(encoding="utf-8"))
    communes_by_id = {c["id"]: c for c in data["communes"]}
    diff_lines = ["# Verified Data Diff Report (v2.0.0 -> v2.1.0)", ""]

    # 1. Apply approved GPS updates (only rows marked APPROVED)
    if args.gps_csv and Path(args.gps_csv).exists():
        gps_changes = 0
        diff_lines.append("## 1. GPS Coordinate Updates (WGS84, 6 decimals)")
        diff_lines.append("")
        with Path(args.gps_csv).open("r", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                if r.get("review_status", "").strip().upper() != "APPROVED":
                    continue
                cid = int(r["id_commune"])
                c = communes_by_id[cid]
                new_lat = round(float(r["osm_lat_6dec"]), 6)
                new_lon = round(float(r["osm_long_6dec"]), 6)
                old_lat, old_lon = c["lat"], c["long"]
                if (old_lat, old_lon) != (new_lat, new_lon):
                    c["lat"] = new_lat
                    c["long"] = new_lon
                    c["gps_precision"] = "verified_osm_6dec"
                    gps_changes += 1
                    diff_lines.append(
                        f"- Commune #{cid} ({c['nom_fr']}): ({old_lat}, {old_lon}) -> ({new_lat:.6f}, {new_lon:.6f})"
                    )
        diff_lines.append(f"\nTotal GPS updates applied: **{gps_changes}**\n")

    # 2. Apply verified Algérie Poste 5-digit postal codes (strict string preserving leading zeros)
    if args.postal_csv and Path(args.postal_csv).exists():
        postal_changes = 0
        diff_lines.append("## 2. Postal Codes Added (Algérie Poste, CHAR(5))")
        diff_lines.append("")
        with Path(args.postal_csv).open("r", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                cp = r.get("code_postal_5digits", "").strip()
                if not cp:
                    continue
                if not POSTAL_RE.match(cp):
                    raise ValueError(f"Invalid 5-digit postal code '{cp}' for commune #{r['commune_id']}")
                cid = int(r["commune_id"])
                c = communes_by_id[cid]
                c["code_postal"] = cp
                postal_changes += 1
        diff_lines.append(f"Total verified postal codes applied: **{postal_changes}**\n")

    # 3. Apply verified JORADP reattachments (daira -> wilaya or commune -> daira)
    if args.joradp_csv and Path(args.joradp_csv).exists():
        joradp_changes = 0
        diff_lines.append("## 3. Official JORADP Administrative Reattachments")
        diff_lines.append("")
        dairas_by_id = {d["id"]: d for d in data["dairas"]}
        with Path(args.joradp_csv).open("r", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                if r.get("joradp_status", "").strip().upper() != "APPROVED_MOVE":
                    continue
                cid = int(r["commune_id"])
                c = communes_by_id[cid]
                new_wid = int(r["official_wilaya_id"])
                d = dairas_by_id[c["id_daira"]]
                old_wid = d["id_wilaya"]
                if old_wid != new_wid:
                    d["id_wilaya"] = new_wid
                    joradp_changes += 1
                    diff_lines.append(
                        f"- Daira #{d['id']} ({d['nom_fr']}): Wilaya {old_wid} -> Wilaya {new_wid} (Ref: {r.get('joradp_decree_ref', 'N/A')})"
                    )
        diff_lines.append(f"\nTotal JORADP reattachments applied: **{joradp_changes}**\n")

    master_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    Path(args.diff_out).write_text("\n".join(diff_lines) + "\n", encoding="utf-8")
    print(f"Updated {master_path} and wrote diff report to {args.diff_out}")


if __name__ == "__main__":
    main()
