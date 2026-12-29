#!/usr/bin/env python3
"""
Audit et correction atomique des codes postaux principaux (chefs-lieux) — Algeria-Cities v2.3.0.
Python 3 stdlib uniquement — zéro dépendance externe.

Corrige 26 communes où un bureau secondaire/villageois avait été marqué `is_principal = true`
(ex. Fesdis 05077 -> 05078, Timekten 01041 -> 01043, Kasdir 45007 -> 45024, Ras El Miaad 51062 -> 51072),
met à jour la source 3NF (data/json/), régénère tous les exports (CSV, SQL, API v1, docs/)
et lance la validation du dépôt.

Usage :
  python scripts/fix_principal_postal_codes.py --dry-run
  python scripts/fix_principal_postal_codes.py --apply
"""

import argparse
import csv
import io
import json
import math
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, Optional

# 26 corrections vérifiées (commune_id -> [ancien_cp, nouveau_cp, justification])
PRINCIPAL_CP_FIXES: Dict[str, Any] = {
    "1": [
        "01041",
        "01043",
        "Bureau chef-lieu APC Timokten (R3) au lieu du village distant Ain Belbal (97.3 km)"
    ],
    "12": [
        "01021",
        "01029",
        "Bureau chef-lieu APC Tamentit (0.88 km) au lieu de Boufadi (5.05 km)"
    ],
    "38": [
        "02019",
        "02021",
        "Bureau chef-lieu Bouzeghaia (R2, 0.26 km) au lieu de Heumis Ain Beida (R3, 3.37 km)"
    ],
    "109": [
        "05077",
        "05078",
        "Bureau chef-lieu Commune Fesdis (Hamou Dambri, 2.57 km) au lieu de Cite Freres Benchadi (6.26 km)"
    ],
    "124": [
        "05069",
        "05076",
        "Bureau chef-lieu Ain Assaffeur (0.12 km) au lieu de Sidi Mancar (7.33 km)"
    ],
    "207": [
        "07043",
        "07067",
        "Bureau chef-lieu Meziraa (0.23 km) au lieu de Beghila (12.28 km)"
    ],
    "280": [
        "10076",
        "10081",
        "Bureau chef-lieu Ouled Rached (0.41 km) au lieu de Oued El Khmis (6.57 km)"
    ],
    "296": [
        "10055",
        "10089",
        "Bureau chef-lieu Taghzout (0.07 km) au lieu de Chabet Brahem (2.24 km)"
    ],
    "310": [
        "12038",
        "12041",
        "Bureau chef-lieu El Houidjbet (0.03 km) au lieu de Bouchebka (18.09 km)"
    ],
    "313": [
        "12031",
        "12036",
        "Bureau chef-lieu Bir Dheb (0.08 km) au lieu de Ain Fadha (11.56 km)"
    ],
    "324": [
        "12032",
        "12047",
        "Bureau chef-lieu Guentis (0.40 km) au lieu de Ain Ghrab (15.34 km)"
    ],
    "381": [
        "14030",
        "14043",
        "Bureau chef-lieu Ain Sebain (0.17 km) au lieu de Si Haoues (6.60 km)"
    ],
    "596": [
        "19059",
        "19066",
        "Bureau chef-lieu Hammam Sokhna (R3, 1.05 km) au lieu de Oum Ladjoul (R4, 9.25 km)"
    ],
    "620": [
        "19053",
        "19058",
        "Bureau chef-lieu Ouled Addouane (0.16 km) au lieu de Kherba (4.44 km)"
    ],
    "705": [
        "22042",
        "22049",
        "Bureau chef-lieu Hassi Dahou (0.17 km) au lieu de Bouaiche (7.04 km)"
    ],
    "713": [
        "22074",
        "22094",
        "Bureau chef-lieu Amarnas (R3, 0.07 km) au lieu de Touaita (R4, 4.86 km)"
    ],
    "774": [
        "24038",
        "24047",
        "Bureau chef-lieu Oued Ferragha (0.05 km) au lieu de Boukamouza (4.44 km)"
    ],
    "971": [
        "29032",
        "29033",
        "Bureau chef-lieu Ain Farah (0.18 km) au lieu de Ain Bouras (6.80 km)"
    ],
    "1006": [
        "31077",
        "31084",
        "Bureau chef-lieu Tafraoui (0.85 km) au lieu de Kehailia (3.36 km)"
    ],
    "1017": [
        "32024",
        "32026",
        "Bureau chef-lieu El Mehara (0.10 km) au lieu de Deghima (13.91 km)"
    ],
    "1038": [
        "34053",
        "34061",
        "Bureau chef-lieu Tefreg (0.90 km) au lieu de Ouled Zaid (3.03 km)"
    ],
    "1082": [
        "35045",
        "35052",
        "Bureau chef-lieu Ouled Hedadj (R3, 1.16 km) au lieu de Haouch El Mokhfi (R4, 1.62 km)"
    ],
    "1186": [
        "41010",
        "41017",
        "Bureau chef-lieu Mechroha (0.11 km) au lieu de Ain Seynour (5.32 km)"
    ],
    "1307": [
        "45007",
        "45024",
        "Bureau chef-lieu Centre Ville El Kesdir (0.23 km) au lieu de Abdelmoula (39.66 km)"
    ],
    "1404": [
        "51062",
        "51072",
        "Bureau chef-lieu Ras El Miaad (0.64 km) au lieu de Hassi Smara (62.66 km)"
    ],
    "1427": [
        "55004",
        "55010",
        "Bureau chef-lieu Touggourt Nezla (R2, 0.49 km) au lieu de Ain Sahra (R3, 2.13 km)"
    ]
}


def haversine_km(lat1: Optional[float], lon1: Optional[float], lat2: Optional[float], lon2: Optional[float]) -> Optional[float]:
    if None in (lat1, lon1, lat2, lon2):
        return None
    r = 6371.0
    p1, p2 = math.radians(float(lat1)), math.radians(float(lat2))
    dp = math.radians(float(lat2) - float(lat1))
    dl = math.radians(float(lon2) - float(lon1))
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2 * r * math.asin(math.sqrt(a)), 2)


def run_step(cmd, label: str) -> None:
    print(f"-> {label}: {' '.join(str(x) for x in cmd)}")
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.stdout.strip():
        print(res.stdout.strip())
    if res.returncode != 0:
        if res.stderr.strip():
            print(res.stderr.strip(), file=sys.stderr)
        raise SystemExit(f"[ERREUR] Échec de l'étape {label} (code {res.returncode})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Corrige les 26 codes postaux principaux et resynchronise le dépôt.")
    parser.add_argument("--data-dir", type=Path, default=Path("data/json"), help="Dossier JSON 3NF (défaut: data/json)")
    parser.add_argument("--apply", action="store_true", help="Appliquer les corrections et régénérer les exports")
    parser.add_argument("--skip-rebuild", action="store_true", help="Ne pas relancer build_exports / build_api / docs")
    parser.add_argument("--version", type=str, default="2.3.0")
    args = parser.parse_args()

    communes_path = args.data_dir / "communes.json"
    bureaux_path = args.data_dir / "bureaux_poste.json"
    combined_path = args.data_dir / "algeria_wilayas_dairas_communes.json"
    wilayas_path = args.data_dir / "wilayas.json"
    dairas_path = args.data_dir / "dairas.json"

    for req in (communes_path, bureaux_path, wilayas_path, dairas_path):
        if not req.is_file():
            raise FileNotFoundError(f"Fichier introuvable : {req} (exécutez le script depuis la racine d'Algeria-Cities)")

    wilayas = json.loads(wilayas_path.read_text(encoding="utf-8-sig"))
    dairas = json.loads(dairas_path.read_text(encoding="utf-8-sig"))
    communes = json.loads(communes_path.read_text(encoding="utf-8-sig"))
    bureaux = json.loads(bureaux_path.read_text(encoding="utf-8-sig"))

    w_by_id = {w["id"]: w for w in wilayas}
    d_by_id = {d["id"]: d for d in dairas}
    c_by_id = {c["id"]: c for c in communes}

    bp_by_cid = {}
    for b in bureaux:
        bp_by_cid.setdefault(b["id_commune"], []).append(b)

    changed = 0
    already_fixed = 0
    audit_rows = []

    for cid_str, (old_cp, new_cp, reason) in PRINCIPAL_CP_FIXES.items():
        cid = int(cid_str)
        c = c_by_id.get(cid)
        if not c:
            print(f"[WARN] Commune #{cid} introuvable, ignorée.")
            continue
        w = w_by_id[d_by_id[c["id_daira"]]["id_wilaya"]]
        offices = bp_by_cid.get(cid, [])
        old_o = next((o for o in offices if str(o.get("code_postal")) == old_cp), None)
        new_o = next((o for o in offices if str(o.get("code_postal")) == new_cp), None)
        if not new_o:
            print(f"[WARN] Bureau {new_cp} introuvable pour commune #{cid} ({c['nom_fr']}), ignoré.")
            continue

        d_old = haversine_km(c.get("lat"), c.get("long"), old_o.get("lat"), old_o.get("long")) if old_o else None
        d_new = haversine_km(c.get("lat"), c.get("long"), new_o.get("lat"), new_o.get("long"))

        if str(c.get("code_postal")) == new_cp and new_o.get("is_principal") is True:
            already_fixed += 1
        else:
            changed += 1
            status = "APPLY" if args.apply else "DRY-RUN"
            print(f"[{status}] W{w['id']:02d} {c['nom_fr']:<20} : {c.get('code_postal')} -> {new_cp} ({new_o['nom_fr']} | {d_old} km -> {d_new} km)")
            if args.apply:
                c["code_postal"] = new_cp
                for o in offices:
                    o["is_principal"] = (str(o.get("code_postal")) == new_cp)

        audit_rows.append({
            "wilaya_code": f"{w['id']:02d}",
            "wilaya_fr": w["nom_fr"],
            "commune_id": cid,
            "commune_fr": c["nom_fr"],
            "commune_ar": c["nom_ar"],
            "old_code_postal": old_cp,
            "old_office_fr": old_o["nom_fr"] if old_o else "",
            "old_classe": old_o.get("classe", "") if old_o else "",
            "old_dist_km": d_old,
            "new_code_postal": new_cp,
            "new_office_fr": new_o["nom_fr"],
            "new_classe": new_o.get("classe", ""),
            "new_dist_km": d_new,
            "justification": reason,
        })

    print(f"\nRésumé : {changed} correction(s) à appliquer, {already_fixed} déjà conforme(s).")

    if not args.apply:
        print("Mode aperçu (--dry-run). Relancez avec --apply pour écrire les fichiers et reconstruire les exports.")
        return

    # 1. Écrire les fichiers sources 3NF
    communes_path.write_text(json.dumps(communes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    bureaux_path.write_text(json.dumps(bureaux, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Mettre à jour le fichier combiné si présent
    if combined_path.is_file():
        combined = json.loads(combined_path.read_text(encoding="utf-8-sig"))
        if isinstance(combined, dict):
            if "communes" in combined:
                combined["communes"] = communes
            if "bureaux_poste" in combined:
                combined["bureaux_poste"] = bureaux
            elif "post_offices" in combined:
                combined["post_offices"] = bureaux
            combined_path.write_text(json.dumps(combined, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 2. Écrire le rapport d'audit UTF-8 BOM
    report_path = Path("audit_reports/04_principal_postal_codes_v230.csv")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(audit_rows[0].keys()))
    writer.writeheader()
    writer.writerows(audit_rows)
    report_path.write_bytes(b"\xef\xbb\xbf" + buf.getvalue().encode("utf-8"))
    print(f"[OK] Rapport d'audit écrit : {report_path}")

    if args.skip_rebuild:
        return

    # 3. Relancer la chaîne de build complète si les scripts sont présents
    py = sys.executable
    if Path("scripts/build_exports.py").is_file():
        run_step([py, "scripts/build_exports.py"], "Rebuild CSV/SQL/JSON exports")
    if Path("scripts/build_api.py").is_file():
        run_step([py, "scripts/build_api.py"], "Rebuild Static REST API v1 endpoints")
    if Path("scripts/build_search_index.py").is_file():
        run_step([
            py, "scripts/build_search_index.py",
            "--source", str(combined_path if combined_path.is_file() else wilayas_path),
            "--post-offices", str(bureaux_path),
            "--out-dir", "api/v1",
            "--version", args.version,
        ], "Rebuild search-index.json & lineage.json")
    if Path("scripts/sync_docs_data.py").is_file():
        run_step([py, "scripts/sync_docs_data.py", "--version", args.version], "Sync docs/data & docs/js/wilayas-data.js")
    if Path("scripts/validate.py").is_file():
        run_step([py, "scripts/validate.py"], "Validate dataset integrity")

    print("\n[OK] Toutes les corrections v2.3.0 ont été appliquées et synchronisées !")


if __name__ == "__main__":
    main()
