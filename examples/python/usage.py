#!/usr/bin/env python3
"""Python usage example for Algeria-Cities v2.1.0."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
data = json.loads((ROOT / "data" / "json" / "algeria_wilayas_dairas_communes.json").read_text(encoding="utf-8"))

w_map = {w["id"]: w for w in data["wilayas"]}
d_map = {d["id"]: d for d in data["dairas"]}
c_map = {c["id"]: c for c in data["communes"]}

# 1. Inspect Wilaya 68 (Bou Saâda)
w68 = w_map[68]
w68_dairas = {d["id"] for d in data["dairas"] if d["id_wilaya"] == 68}
w68_communes = [c for c in data["communes"] if c["id_daira"] in w68_dairas]
print(f"Wilaya 68: {w68['nom_fr']} ({w68['nom_ar']}) | Tel: {w68['indicatif_tel']} | Prefix: {w68['code_postal_prefixe']} | Communes: {len(w68_communes)}")

# 2. Postal code lookup -> full administrative hierarchy
bp_map = {b["code_postal"]: b for b in data["bureaux_poste"]}
bp = bp_map["05000"]
c = c_map[bp["id_commune"]]
d = d_map[c["id_daira"]]
w = w_map[d["id_wilaya"]]
print(f"Postal 05000 -> {bp['nom_fr']} | {c['nom_fr']} ({d['nom_fr']}, {w['nom_fr']})")

# 3. Verify Constantine (25) has 7 dairas including Aïn Smara (Décret 18-302)
w25_dairas = [d["nom_fr"] for d in data["dairas"] if d["id_wilaya"] == 25]
print(f"Constantine (25) dairas ({len(w25_dairas)}): {', '.join(w25_dairas)}")
