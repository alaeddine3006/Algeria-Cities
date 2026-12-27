#!/usr/bin/env python3
"""
Générateur d'API statique v1 pour Algeria-Cities (Python 3 stdlib uniquement).

Produit :
  - api/v1/search-index.json       : index de recherche floue unifié (wilayas, daïras, communes, bureaux de poste)
  - api/v1/postal-codes/index.json : dictionnaire plat "code_postal" -> métadonnées bureau / commune / wilaya
  - api/v1/wilayas/lineage.json    : table de filiation 69 <-> 58 <-> 48 (Loi 26-06 & Loi 19-12)
  - api/v1/meta.json               : métadonnées, compteurs et inventaire des endpoints statiques

Exemples :
  python scripts/build_search_index.py
  python scripts/build_search_index.py --source data/json/algeria_wilayas_dairas_communes.json --post-offices data/json/post_offices.json --out-dir api/v1
"""

import argparse
import datetime as dt
import gzip
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from normalize_utils import build_search_key, normalize_latin

# Filiation officielle : nouvelles wilayas -> wilaya mère (système 58 et 48)
# 49–58 : Loi n° 19-12 (décembre 2019)
# 59–69 : Loi n° 26-06 (avril 2026) & Décret présidentiel n° 26-206 (juin 2026)
LINEAGE_NEW_WILAYAS: Dict[int, Dict[str, Any]] = {
    49: {"parent_58": 49, "parent_48": 1, "wave": 2019, "nom_fr": "Timimoun", "nom_ar": "تيميمون"},
    50: {"parent_58": 50, "parent_48": 1, "wave": 2019, "nom_fr": "Bordj Badji Mokhtar", "nom_ar": "برج باجي مختار"},
    51: {"parent_58": 51, "parent_48": 7, "wave": 2019, "nom_fr": "Ouled Djellal", "nom_ar": "أولاد جلال"},
    52: {"parent_58": 52, "parent_48": 8, "wave": 2019, "nom_fr": "Béni Abbès", "nom_ar": "بني عباس"},
    53: {"parent_58": 53, "parent_48": 11, "wave": 2019, "nom_fr": "In Salah", "nom_ar": "عين صالح"},
    54: {"parent_58": 54, "parent_48": 11, "wave": 2019, "nom_fr": "In Guezzam", "nom_ar": "عين قزام"},
    55: {"parent_58": 55, "parent_48": 30, "wave": 2019, "nom_fr": "Touggourt", "nom_ar": "تقرت"},
    56: {"parent_58": 56, "parent_48": 33, "wave": 2019, "nom_fr": "Djanet", "nom_ar": "جانت"},
    57: {"parent_58": 57, "parent_48": 39, "wave": 2019, "nom_fr": "El M'Ghair", "nom_ar": "المغير"},
    58: {"parent_58": 58, "parent_48": 47, "wave": 2019, "nom_fr": "El Meniaa", "nom_ar": "المنيعة"},
    59: {"parent_58": 3, "parent_48": 3, "wave": 2026, "nom_fr": "Aflou", "nom_ar": "أفلو"},
    60: {"parent_58": 5, "parent_48": 5, "wave": 2026, "nom_fr": "Barika", "nom_ar": "بريكة"},
    61: {"parent_58": 7, "parent_48": 7, "wave": 2026, "nom_fr": "El Kantara", "nom_ar": "القنطرة"},
    62: {"parent_58": 12, "parent_48": 12, "wave": 2026, "nom_fr": "Bir El Ater", "nom_ar": "بئر العاتر"},
    63: {"parent_58": 13, "parent_48": 13, "wave": 2026, "nom_fr": "El Aricha", "nom_ar": "العريشة"},
    64: {"parent_58": 14, "parent_48": 14, "wave": 2026, "nom_fr": "Ksar Chellala", "nom_ar": "قصر الشلالة"},
    65: {"parent_58": 17, "parent_48": 17, "wave": 2026, "nom_fr": "Aïn Ouessara", "nom_ar": "عين وسارة"},
    66: {"parent_58": 17, "parent_48": 17, "wave": 2026, "nom_fr": "Messaad", "nom_ar": "مسعد"},
    67: {"parent_58": 26, "parent_48": 26, "wave": 2026, "nom_fr": "Ksar El Boukhari", "nom_ar": "قصر البخاري"},
    68: {"parent_58": 28, "parent_48": 28, "wave": 2026, "nom_fr": "Bou Saâda", "nom_ar": "بوسعادة"},
    69: {"parent_58": 32, "parent_48": 32, "wave": 2026, "nom_fr": "El Abiodh Sidi Cheikh", "nom_ar": "الأبيض سيدي الشيخ"},
}


def pick(obj: Dict[str, Any], keys: Tuple[str, ...], default: Any = None) -> Any:
    for k in keys:
        if k in obj and obj[k] not in (None, ""):
            return obj[k]
    return default


def pad_wilaya(code: Any) -> str:
    try:
        return f"{int(str(code).strip()):02d}"
    except (ValueError, TypeError):
        return str(code or "").strip().zfill(2)


def clean_float(val: Any, decimals: int = 5) -> Optional[float]:
    if val in (None, ""):
        return None
    try:
        num = float(val)
        return round(num, decimals)
    except (ValueError, TypeError):
        return None


def clean_postal_code(val: Any) -> Optional[str]:
    if val in (None, ""):
        return None
    digits = "".join(ch for ch in str(val) if ch.isdigit())
    if not digits:
        return None
    return digits.zfill(5) if len(digits) <= 5 else digits


def find_existing_file(candidates: List[Path]) -> Optional[Path]:
    for path in candidates:
        if path.is_file():
            return path
    return None


def load_json_file(path: Path) -> Any:
    with path.open("r", encoding="utf-8-sig") as f:
        return json.load(f)


def extract_records(data: Any, preferred_keys: Tuple[str, ...]) -> List[Dict[str, Any]]:
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for k in preferred_keys:
            if isinstance(data.get(k), list):
                return data[k]
    return []


def write_json(path: Path, payload: Any, pretty: bool = False) -> Tuple[int, int]:
    path.parent.mkdir(parents=True, exist_ok=True)
    if pretty:
        text = json.dumps(payload, ensure_ascii=False, indent=2)
    else:
        text = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    raw_bytes = text.encode("utf-8")
    path.write_bytes(raw_bytes)
    gz_bytes = gzip.compress(raw_bytes, compresslevel=9)
    return len(raw_bytes), len(gz_bytes)


def build_all(
    source_path: Optional[Path],
    post_offices_path: Optional[Path],
    out_dir: Path,
    version: str,
    pretty: bool = False,
    include_post_offices: bool = True,
) -> Dict[str, Any]:
    root = Path.cwd()

    if source_path is None:
        source_path = find_existing_file([
            root / "data/json/algeria_wilayas_dairas_communes.json",
            root / "data/algeria_wilayas_dairas_communes.json",
            root / "data/json/wilayas.json",
        ])
    if source_path is None or not source_path.is_file():
        raise FileNotFoundError(
            "Fichier source introuvable. Passez --source data/json/algeria_wilayas_dairas_communes.json"
        )

    raw = load_json_file(source_path)

    # Supporte le fichier combiné (single source of truth) OU les fichiers éclatés dans le même dossier
    if isinstance(raw, dict) and "wilayas" in raw:
        wilayas = raw.get("wilayas", [])
        dairas = raw.get("dairas", [])
        communes = raw.get("communes", [])
        embedded_posts = raw.get("post_offices") or raw.get("postal_codes") or raw.get("bureaux_poste") or []
    else:
        src_dir = source_path.parent
        wilayas = extract_records(raw, ("wilayas", "data"))
        dairas_file = find_existing_file([src_dir / "dairas.json", src_dir / "algeria_dairas.json"])
        communes_file = find_existing_file([src_dir / "communes.json", src_dir / "algeria_communes.json"])
        dairas = extract_records(load_json_file(dairas_file), ("dairas", "data")) if dairas_file else []
        communes = extract_records(load_json_file(communes_file), ("communes", "data")) if communes_file else []
        embedded_posts = []

    post_offices: List[Dict[str, Any]] = []
    if include_post_offices:
        if post_offices_path is None:
            post_offices_path = find_existing_file([
                root / "data/json/post_offices.json",
                root / "data/json/algerie_poste.json",
                root / "data/json/postal_codes.json",
                root / "data/postal/post_offices.json",
                source_path.parent / "post_offices.json",
                source_path.parent / "algerie_poste.json",
                source_path.parent / "postal_codes.json",
            ])
        if post_offices_path and post_offices_path.is_file():
            post_offices = extract_records(
                load_json_file(post_offices_path),
                ("post_offices", "postal_codes", "bureaux_poste", "offices", "data"),
            )
        else:
            post_offices = embedded_posts

    # Index de correspondance internes pour enrichir les relations
    wilaya_map: Dict[str, Dict[str, Any]] = {}
    daira_to_wilaya: Dict[str, str] = {}
    daira_names: Dict[str, Tuple[str, str]] = {}
    commune_to_wilaya: Dict[str, str] = {}
    commune_to_daira: Dict[str, str] = {}
    commune_names: Dict[str, Tuple[str, str]] = {}
    commune_coords: Dict[str, List[float]] = {}
    commune_counts_by_w: Dict[str, int] = {}
    daira_counts_by_w: Dict[str, int] = {}
    post_counts_by_w: Dict[str, int] = {}
    wilaya_coord_acc: Dict[str, List[Tuple[float, float]]] = {}

    for w in wilayas:
        w_code = pad_wilaya(pick(w, ("id", "code", "wilaya_code", "code_wilaya")))
        wilaya_map[w_code] = {
            "code": w_code,
            "nom_fr": str(pick(w, ("nom_fr", "name_fr", "wilaya_name_ascii", "name"), "")).strip(),
            "nom_ar": str(pick(w, ("nom_ar", "name_ar", "wilaya_name", "ar_name"), "")).strip(),
            "lat": clean_float(pick(w, ("lat", "latitude"))),
            "lng": clean_float(pick(w, ("long", "lng", "longitude"))),
        }

    for d in dairas:
        d_id = str(pick(d, ("id", "code", "daira_id", "code_daira"), "")).strip()
        w_code = pad_wilaya(pick(d, ("id_wilaya", "wilaya_id", "wilaya_code", "code_wilaya")))
        d_fr = str(pick(d, ("nom_fr", "name_fr", "daira_name_ascii", "name"), "")).strip()
        d_ar = str(pick(d, ("nom_ar", "name_ar", "daira_name", "ar_name"), "")).strip()
        if d_id:
            daira_to_wilaya[d_id] = w_code
            daira_names[d_id] = (d_fr, d_ar)
        daira_counts_by_w[w_code] = daira_counts_by_w.get(w_code, 0) + 1

    # Pré-passage communes pour calculer les centroïdes de wilaya si absents
    for c in communes:
        c_id = str(pick(c, ("id", "commune_id", "code_commune", "code"), "")).strip()
        d_id = str(pick(c, ("id_daira", "daira_id"), "")).strip()
        raw_w = pick(c, ("id_wilaya", "wilaya_id", "wilaya_code", "code_wilaya"))
        w_code = pad_wilaya(raw_w) if raw_w is not None else daira_to_wilaya.get(d_id, "")
        c_fr = str(pick(c, ("nom_fr", "name_fr", "commune_name_ascii", "name"), "")).strip()
        c_ar = str(pick(c, ("nom_ar", "name_ar", "commune_name", "ar_name"), "")).strip()
        lat = clean_float(pick(c, ("lat", "latitude")))
        lng = clean_float(pick(c, ("long", "lng", "longitude")))
        if c_id:
            commune_to_wilaya[c_id] = w_code
            commune_to_daira[c_id] = d_id
            commune_names[c_id] = (c_fr, c_ar)
            if lat is not None and lng is not None:
                commune_coords[c_id] = [lat, lng]
                wilaya_coord_acc.setdefault(w_code, []).append((lat, lng))
        if w_code:
            commune_counts_by_w[w_code] = commune_counts_by_w.get(w_code, 0) + 1

    # Construction des entrées de search-index.json
    items: List[Dict[str, Any]] = []
    postal_index: Dict[str, Dict[str, Any]] = {}

    # 1) Wilayas (type = "w")
    for w_code in sorted(wilaya_map.keys()):
        w = wilaya_map[w_code]
        w_int = int(w_code) if w_code.isdigit() else 0
        lat, lng = w["lat"], w["lng"]
        if (lat is None or lng is None) and w_code in wilaya_coord_acc:
            pts = wilaya_coord_acc[w_code]
            lat = round(sum(p[0] for p in pts) / len(pts), 4)
            lng = round(sum(p[1] for p in pts) / len(pts), 4)

        entry: Dict[str, Any] = {
            "i": w_code,
            "t": "w",
            "w": w_code,
            "fr": w["nom_fr"],
            "ar": w["nom_ar"],
            "k": build_search_key(w["nom_fr"], w["nom_ar"], codes=[w_code, str(w_int)]),
        }
        if lat is not None and lng is not None:
            entry["ll"] = [lat, lng]
        if w_int >= 59:
            entry["nw"] = 1  # Flag nouvelle wilaya (Loi 26-06)
        items.append(entry)

    # 2) Daïras (type = "d")
    for d in dairas:
        d_id = str(pick(d, ("id", "code", "daira_id"), "")).strip()
        w_code = pad_wilaya(pick(d, ("id_wilaya", "wilaya_id", "wilaya_code", "code_wilaya")))
        d_fr = str(pick(d, ("nom_fr", "name_fr", "daira_name_ascii", "name"), "")).strip()
        d_ar = str(pick(d, ("nom_ar", "name_ar", "daira_name", "ar_name"), "")).strip()
        w_info = wilaya_map.get(w_code, {})
        entry = {
            "i": f"d:{d_id}",
            "t": "d",
            "w": w_code,
            "fr": d_fr,
            "ar": d_ar,
            "k": build_search_key(
                d_fr,
                d_ar,
                codes=[w_code],
                extra_aliases=[w_info.get("nom_fr", "")],
            ),
        }
        items.append(entry)

    # 3) Communes (type = "c")
    for c in communes:
        c_id = str(pick(c, ("id", "commune_id", "code"), "")).strip()
        c_code = str(pick(c, ("code_commune", "ons_code"), "")).strip()
        d_id = str(pick(c, ("id_daira", "daira_id"), "")).strip()
        raw_w = pick(c, ("id_wilaya", "wilaya_id", "wilaya_code", "code_wilaya"))
        w_code = pad_wilaya(raw_w) if raw_w is not None else daira_to_wilaya.get(d_id, "")
        c_fr = str(pick(c, ("nom_fr", "name_fr", "commune_name_ascii", "name"), "")).strip()
        c_ar = str(pick(c, ("nom_ar", "name_ar", "commune_name", "ar_name"), "")).strip()
        cp = clean_postal_code(pick(c, ("code_postal", "postal_code", "post_code", "cp")))
        lat = clean_float(pick(c, ("lat", "latitude")))
        lng = clean_float(pick(c, ("long", "lng", "longitude")))
        d_fr, _ = daira_names.get(d_id, ("", ""))

        entry = {
            "i": f"c:{c_id}",
            "t": "c",
            "w": w_code,
            "fr": c_fr,
            "ar": c_ar,
            "k": build_search_key(
                c_fr,
                c_ar,
                codes=[c_code, cp],
                extra_aliases=[d_fr] if d_fr and normalize_latin(d_fr) != normalize_latin(c_fr) else [],
            ),
        }
        if c_code:
            entry["cc"] = c_code
        if d_fr:
            entry["d"] = d_fr
        if cp:
            entry["cp"] = cp
        if lat is not None and lng is not None:
            entry["ll"] = [lat, lng]
        items.append(entry)

    # 4) Bureaux de poste Algérie Poste (type = "p")
    for idx, p in enumerate(post_offices, start=1):
        cp = clean_postal_code(pick(p, ("postal_code", "code_postal", "post_code", "cp", "code")))
        if not cp:
            continue
        p_id = str(pick(p, ("id", "office_id"), cp)).strip()
        c_id = str(pick(p, ("id_commune", "commune_id"), "")).strip()
        raw_w = pick(p, ("id_wilaya", "wilaya_id", "wilaya_code", "code_wilaya"))
        w_code = pad_wilaya(raw_w) if raw_w is not None else (commune_to_wilaya.get(c_id) or cp[:2])
        p_fr = str(pick(p, ("nom_fr", "office_name_fr", "name_fr", "name", "libelle_fr"), "")).strip()
        p_ar = str(pick(p, ("nom_ar", "office_name_ar", "name_ar", "ar_name", "libelle_ar"), "")).strip()
        lat = clean_float(pick(p, ("lat", "latitude")))
        lng = clean_float(pick(p, ("long", "lng", "longitude")))
        if (lat is None or lng is None) and c_id in commune_coords:
            lat, lng = commune_coords[c_id]

        c_fr, c_ar = commune_names.get(c_id, ("", ""))
        post_counts_by_w[w_code] = post_counts_by_w.get(w_code, 0) + 1

        entry = {
            "i": f"p:{p_id}",
            "t": "p",
            "w": w_code,
            "cp": cp,
            "fr": p_fr or f"Bureau {cp}",
            "ar": p_ar,
            "k": build_search_key(p_fr, p_ar, codes=[cp], extra_aliases=[c_fr]),
        }
        if c_fr:
            entry["c"] = c_fr
        if lat is not None and lng is not None:
            entry["ll"] = [lat, lng]
        items.append(entry)

        # Dictionnaire plat code_postal -> infos
        postal_index[cp] = {
            "cp": cp,
            "w": w_code,
            "c_id": c_id or None,
            "c_fr": c_fr or None,
            "c_ar": c_ar or None,
            "fr": p_fr or None,
            "ar": p_ar or None,
            "ll": [lat, lng] if (lat is not None and lng is not None) else None,
        }

    now_iso = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")

    # Export 1 : api/v1/search-index.json
    search_payload = {
        "v": version,
        "generated_at": now_iso,
        "schema": {
            "i": "id",
            "t": "type (w=wilaya, d=daira, c=commune, p=post_office)",
            "w": "wilaya_code (01..69)",
            "fr": "nom_fr",
            "ar": "nom_ar",
            "cp": "postal_code (5 digits)",
            "cc": "code_commune",
            "d": "daira_fr",
            "c": "commune_fr",
            "ll": "[lat, lng]",
            "nw": "1 if new wilaya (59..69)",
            "k": "normalized search key",
        },
        "counts": {
            "wilayas": len(wilaya_map),
            "dairas": len(dairas),
            "communes": len(communes),
            "post_offices": sum(post_counts_by_w.values()),
            "total": len(items),
        },
        "items": items,
    }
    si_raw, si_gz = write_json(out_dir / "search-index.json", search_payload, pretty=pretty)

    # Export 2 : api/v1/postal-codes/index.json
    pc_raw, pc_gz = write_json(out_dir / "postal-codes/index.json", postal_index, pretty=pretty)

    # Export 3 : api/v1/wilayas/lineage.json (69 <-> 58 <-> 48)
    lineage_entries = []
    for code_num in range(1, 70):
        code_str = f"{code_num:02d}"
        w_rec = wilaya_map.get(code_str, {})
        if code_num in LINEAGE_NEW_WILAYAS:
            meta_nw = LINEAGE_NEW_WILAYAS[code_num]
            lineage_entries.append({
                "code_69": code_str,
                "code_58": f"{meta_nw['parent_58']:02d}",
                "code_48": f"{meta_nw['parent_48']:02d}",
                "wave": meta_nw["wave"],
                "nom_fr": w_rec.get("nom_fr") or meta_nw["nom_fr"],
                "nom_ar": w_rec.get("nom_ar") or meta_nw["nom_ar"],
                "communes_count": commune_counts_by_w.get(code_str, 0),
                "dairas_count": daira_counts_by_w.get(code_str, 0),
                "post_offices_count": post_counts_by_w.get(code_str, 0),
            })
        else:
            lineage_entries.append({
                "code_69": code_str,
                "code_58": code_str,
                "code_48": code_str,
                "wave": 1984,
                "nom_fr": w_rec.get("nom_fr", ""),
                "nom_ar": w_rec.get("nom_ar", ""),
                "communes_count": commune_counts_by_w.get(code_str, 0),
                "dairas_count": daira_counts_by_w.get(code_str, 0),
                "post_offices_count": post_counts_by_w.get(code_str, 0),
            })

    lineage_payload = {
        "v": version,
        "generated_at": now_iso,
        "notes": "Correspondance officielle 69 <-> 58 <-> 48 wilayas (Loi 84-09, Loi 19-12, Loi 26-06 / Décret 26-206).",
        "wilayas": lineage_entries,
    }
    lin_raw, lin_gz = write_json(out_dir / "wilayas/lineage.json", lineage_payload, pretty=pretty)

    # Export 4 : api/v1/meta.json
    meta_payload = {
        "name": "Algeria-Cities Static REST API",
        "version": version,
        "generated_at": now_iso,
        "counts": search_payload["counts"],
        "endpoints": {
            "meta": "meta.json",
            "search_index": "search-index.json",
            "postal_codes_index": "postal-codes/index.json",
            "wilayas_lineage": "wilayas/lineage.json",
        },
        "payload_bytes": {
            "search_index": {"raw": si_raw, "gzip": si_gz},
            "postal_codes_index": {"raw": pc_raw, "gzip": pc_gz},
            "wilayas_lineage": {"raw": lin_raw, "gzip": lin_gz},
        },
    }
    meta_raw, meta_gz = write_json(out_dir / "meta.json", meta_payload, pretty=True)

    return {
        "counts": search_payload["counts"],
        "sizes": {
            "search-index.json": (si_raw, si_gz),
            "postal-codes/index.json": (pc_raw, pc_gz),
            "wilayas/lineage.json": (lin_raw, lin_gz),
            "meta.json": (meta_raw, meta_gz),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Algeria-Cities static search index & v1 API artifacts.")
    parser.add_argument("--source", type=Path, default=None, help="Chemin vers data/json/algeria_wilayas_dairas_communes.json")
    parser.add_argument("--post-offices", type=Path, default=None, help="Chemin optionnel vers le JSON Algérie Poste")
    parser.add_argument("--out-dir", type=Path, default=Path("api/v1"), help="Dossier de sortie (défaut: api/v1)")
    parser.add_argument("--version", type=str, default="2.3.0", help="Version du dataset / API")
    parser.add_argument("--pretty", action="store_true", help="Indenter les fichiers JSON (plus lourd, utile pour debug)")
    parser.add_argument("--no-post-offices", action="store_true", help="Exclure les bureaux de poste de search-index.json")
    args = parser.parse_args()

    stats = build_all(
        source_path=args.source,
        post_offices_path=args.post_offices,
        out_dir=args.out_dir,
        version=args.version,
        pretty=args.pretty,
        include_post_offices=not args.no_post_offices,
    )

    print("[OK] Generation API statique v1 terminee :")
    print(f"  Entites : {stats['counts']}")
    for fname, (raw_b, gz_b) in stats["sizes"].items():
        print(f"  - {fname:<26} raw={raw_b/1024:6.1f} Ko | gzip={gz_b/1024:5.1f} Ko")


if __name__ == "__main__":
    main()
