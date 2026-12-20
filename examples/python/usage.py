#!/usr/bin/env python3
"""Python usage example for alaeddine3006/Algeria-Cities.

Run from repository root:
    python examples/python/usage.py
"""

import json
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "json" / "algeria_wilayas_dairas_communes.json"


def load_data() -> dict:
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))


def get_communes_by_wilaya(db: dict, wilaya_id: int) -> list[dict]:
    daira_ids = {d["id"] for d in db["dairas"] if d["id_wilaya"] == wilaya_id}
    return [c for c in db["communes"] if c["id_daira"] in daira_ids]


def search_communes(db: dict, query: str) -> list[dict]:
    q = query.strip().lower()
    wilayas = {w["id"]: w for w in db["wilayas"]}
    dairas = {d["id"]: d for d in db["dairas"]}
    matches = []
    for c in db["communes"]:
        if q in c["nom_fr"].lower() or q in c["nom_ar"]:
            d = dairas[c["id_daira"]]
            w = wilayas[d["id_wilaya"]]
            matches.append(
                {
                    "commune": f"{c['nom_fr']} ({c['nom_ar']})",
                    "daira": f"{d['nom_fr']} ({d['nom_ar']})",
                    "wilaya": f"{w['id']:02d} - {w['nom_fr']} ({w['nom_ar']})",
                    "lat": c["lat"],
                    "long": c["long"],
                }
            )
    return matches


if __name__ == "__main__":
    db = load_data()
    print(f"Loaded: {len(db['wilayas'])} wilayas, {len(db['dairas'])} dairas, {len(db['communes'])} communes")
    print(f"Communes in Touggourt (55): {len(get_communes_by_wilaya(db, 55))}")
    print(f"Communes in Boussaâda (68): {len(get_communes_by_wilaya(db, 68))}")
    print("Search 'El Hamel':", search_communes(db, "El Hamel"))
    print("Search 'باتنة':", search_communes(db, "باتنة"))
