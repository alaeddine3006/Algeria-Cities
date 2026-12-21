#!/usr/bin/env python3
"""Import verified Algérie Poste 5-digit postal codes (1 commune -> N bureaux de poste) into master JSON.

Expected input CSV columns (UTF-8 / UTF-8-SIG, postal codes as 5-digit text):
    code_postal,nom_fr,nom_ar,id_commune,is_principal

Usage:
    python scripts/import_postal_codes.py --csv overrides/bureaux_poste_verified.csv
    python scripts/build_exports.py
    python scripts/validate.py
"""

import argparse
import csv
import json
import re
from pathlib import Path

POSTAL_RE = re.compile(r"^(0[1-9]|[1-3][0-9]|4[0-8])\d{3}$")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--master", default="data/json/algeria_wilayas_dairas_communes.json")
    parser.add_argument("--csv", required=True)
    args = parser.parse_args()

    master_path = Path(args.master)
    data = json.loads(master_path.read_text(encoding="utf-8"))
    w_map = {w["id"]: w for w in data["wilayas"]}
    d_map = {d["id"]: d for d in data["dairas"]}
    c_map = {c["id"]: c for c in data["communes"]}

    bureaux = []
    seen_cp = set()
    warnings = []
    next_id = 1

    with Path(args.csv).open("r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            cp = row["code_postal"].strip().zfill(5)
            if not POSTAL_RE.match(cp):
                raise ValueError(f"Invalid Algérie Poste code_postal: {cp!r} in row {row}")
            if cp in seen_cp:
                warnings.append(f"Skipped duplicate code_postal {cp}")
                continue
            cid = int(row["id_commune"])
            if cid not in c_map:
                raise ValueError(f"Unknown id_commune {cid} for postal code {cp}")

            wid = d_map[c_map[cid]["id_daira"]]["id_wilaya"]
            expected_pref = w_map[wid]["code_postal_prefixe"]
            if cp[:2] != expected_pref:
                warnings.append(
                    f"Prefix warning: {cp} ({row['nom_fr']}) attached to commune #{cid} (W{wid:02d}, expected {expected_pref}xxx)"
                )

            is_principal = str(row.get("is_principal", "0")).strip().lower() in ("1", "true", "yes")
            bureaux.append({
                "id": next_id,
                "code_postal": cp,
                "nom_fr": row["nom_fr"].strip(),
                "nom_ar": row["nom_ar"].strip(),
                "is_principal": is_principal,
                "id_commune": cid,
            })
            seen_cp.add(cp)
            if is_principal or c_map[cid]["code_postal"] is None:
                c_map[cid]["code_postal"] = cp
            next_id += 1

    data["bureaux_poste"] = bureaux
    master_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    populated = sum(1 for c in data["communes"] if c.get("code_postal"))
    print(f"[OK] Imported {len(bureaux)} bureaux de poste. Communes with primary code_postal: {populated}/{len(data['communes'])}.")
    if warnings:
        print(f"[WARN] {len(warnings)} warnings (first 10):")
        for w in warnings[:10]:
            print("  -", w)


if __name__ == "__main__":
    main()
