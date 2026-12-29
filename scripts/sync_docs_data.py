#!/usr/bin/env python3
"""
Synchronise docs/data/post-offices.min.json et docs/js/wilayas-data.js
à partir de la source de vérité 3NF (data/json/) d'Algeria-Cities.
Python 3 stdlib uniquement — zéro dépendance externe.
"""

import argparse
import gzip
import json
from pathlib import Path


def sync_docs(data_dir: Path, docs_dir: Path, version: str = "2.3.0") -> None:
    wilayas = json.loads((data_dir / "wilayas.json").read_text(encoding="utf-8-sig"))
    dairas = json.loads((data_dir / "dairas.json").read_text(encoding="utf-8-sig"))
    communes = json.loads((data_dir / "communes.json").read_text(encoding="utf-8-sig"))
    bureaux = json.loads((data_dir / "bureaux_poste.json").read_text(encoding="utf-8-sig"))

    d_by_id = {d["id"]: d for d in dairas}
    c_by_id = {c["id"]: c for c in communes}

    dairas_by_w = {}
    communes_by_d = {}
    communes_by_w = {}
    bp_count_by_c = {}
    bp_count_by_w = {}

    for d in dairas:
        dairas_by_w.setdefault(d["id_wilaya"], []).append(d)

    for c in communes:
        d = d_by_id[c["id_daira"]]
        wid = d["id_wilaya"]
        communes_by_d.setdefault(c["id_daira"], []).append(c)
        communes_by_w.setdefault(wid, []).append(c)

    post_offices_min = []
    for b in bureaux:
        c = c_by_id[b["id_commune"]]
        d = d_by_id[c["id_daira"]]
        wid = d["id_wilaya"]
        bp_count_by_c[c["id"]] = bp_count_by_c.get(c["id"], 0) + 1
        bp_count_by_w[wid] = bp_count_by_w.get(wid, 0) + 1

        lat = b.get("lat") if b.get("lat") is not None else c.get("lat")
        lng = b.get("long") if b.get("long") is not None else c.get("long")
        lat = round(float(lat), 5) if lat is not None else None
        lng = round(float(lng), 5) if lng is not None else None

        post_offices_min.append([
            str(b.get("code_postal") or "").strip(),
            wid,
            c["id"],
            (b.get("nom_fr") or "").strip(),
            (b.get("nom_ar") or "").strip(),
            (b.get("classe") or "").strip(),
            lat,
            lng,
            (b.get("adresse_fr") or "").strip(),
            1 if b.get("is_principal") else 0,
        ])

    post_offices_min.sort(key=lambda x: (x[0], x[3]))

    wilayas_embedded = []
    for w in sorted(wilayas, key=lambda x: x["id"]):
        wid = w["id"]
        w_dairas = sorted(dairas_by_w.get(wid, []), key=lambda x: x["nom_fr"])
        w_communes = sorted(
            communes_by_w.get(wid, []),
            key=lambda x: (d_by_id[x["id_daira"]]["nom_fr"], x["nom_fr"]),
        )
        d_list = [
            [d["id"], d["nom_fr"], d["nom_ar"], d.get("type", "daira"), len(communes_by_d.get(d["id"], []))]
            for d in w_dairas
        ]
        c_list = [
            [
                c["id"],
                c["nom_fr"],
                c["nom_ar"],
                d_by_id[c["id_daira"]]["nom_fr"],
                d_by_id[c["id_daira"]]["nom_ar"],
                c.get("code_postal") or "—",
                round(float(c["lat"]), 5) if c.get("lat") is not None else None,
                round(float(c["long"]), 5) if c.get("long") is not None else None,
                bp_count_by_c.get(c["id"], 0),
                str(c.get("code_commune") or ""),
            ]
            for c in w_communes
        ]
        wilayas_embedded.append({
            "id": wid,
            "code": f"{wid:02d}",
            "fr": w["nom_fr"],
            "ar": w["nom_ar"],
            "tel": w.get("indicatif_tel") or "—",
            "cp": w.get("code_postal_prefixe") or f"{wid:02d}",
            "w58": w.get("wilaya_code_58", wid),
            "w48": w.get("wilaya_code_48", wid),
            "yr": w.get("annee_creation", 1984),
            "lat": round(float(w["lat"]), 5) if w.get("lat") is not None else None,
            "lng": round(float(w["long"]), 5) if w.get("long") is not None else None,
            "dc": len(d_list),
            "cc": len(c_list),
            "pc": bp_count_by_w.get(wid, 0),
            "dairas": d_list,
            "communes": c_list,
        })

    (docs_dir / "data").mkdir(parents=True, exist_ok=True)
    (docs_dir / "js").mkdir(parents=True, exist_ok=True)

    po_bytes = json.dumps(post_offices_min, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    (docs_dir / "data/post-offices.min.json").write_bytes(po_bytes)

    wd_bytes = (
        f"// Auto-generated from Algeria-Cities official 3NF dataset (69 wilayas, 551 dairas, 1541 communes) — v{version}\n"
        "export const WILAYAS_DATA = "
        + json.dumps(wilayas_embedded, ensure_ascii=False, separators=(",", ":"))
        + ";\n"
    ).encode("utf-8")
    (docs_dir / "js/wilayas-data.js").write_bytes(wd_bytes)

    print(
        f"[OK] docs/ synchronisé (v{version}) : "
        f"post-offices.min.json={len(po_bytes)/1024:.1f} Ko (gz={len(gzip.compress(po_bytes, 9))/1024:.1f} Ko) | "
        f"wilayas-data.js={len(wd_bytes)/1024:.1f} Ko (gz={len(gzip.compress(wd_bytes, 9))/1024:.1f} Ko)"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Synchronise docs/data & docs/js/wilayas-data.js depuis data/json/.")
    parser.add_argument("--data-dir", type=Path, default=Path("data/json"))
    parser.add_argument("--docs-dir", type=Path, default=Path("docs"))
    parser.add_argument("--version", type=str, default="2.3.0")
    args = parser.parse_args()
    sync_docs(args.data_dir, args.docs_dir, args.version)


if __name__ == "__main__":
    main()
