#!/usr/bin/env python3
"""
Découpeur et optimiseur GeoJSON pour le chargement paresseux (lazy-loading) dans docs/index.html.
(Python 3 stdlib uniquement — zéro dépendance externe.)

Fonctions :
  1. Optimise le fichier national des 69 wilayas (arrondi des coordonnées à N décimales,
     calcul automatique des bbox, normalisation des propriétés `code`, `nom_fr`, `nom_ar`, `is_new_2026`).
  2. Découpe un GeoJSON national des communes en 69 fichiers légers `communes/w01.geojson` .. `w69.geojson`
     afin de ne charger que la wilaya cliquée par l'utilisateur.
  3. Génère `manifest.json` avec les tailles, nombres d'entités et bounding boxes.

Exemple :
  python scripts/split_geojson.py \
      --wilayas data/geojson/wilayas-69.raw.geojson \
      --communes data/geojson/communes.raw.geojson \
      --out-dir data/geojson \
      --precision 4
"""

import argparse
import gzip
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


def round_coords(coords: Any, precision: int) -> Any:
    if isinstance(coords, (int, float)):
        return round(float(coords), precision)
    if isinstance(coords, list):
        return [round_coords(c, precision) for c in coords]
    return coords


def iter_points(coords: Any):
    if isinstance(coords, list) and coords:
        if isinstance(coords[0], (int, float)) and len(coords) >= 2:
            yield (float(coords[0]), float(coords[1]))
        else:
            for item in coords:
                yield from iter_points(item)


def compute_bbox(features: List[Dict[str, Any]]) -> Optional[List[float]]:
    min_x = min_y = float("inf")
    max_x = max_y = float("-inf")
    found = False
    for feat in features:
        geom = feat.get("geometry") or {}
        for x, y in iter_points(geom.get("coordinates")):
            found = True
            if x < min_x: min_x = x
            if x > max_x: max_x = x
            if y < min_y: min_y = y
            if y > max_y: max_y = y
    if not found:
        return None
    return [round(min_x, 4), round(min_y, 4), round(max_x, 4), round(max_y, 4)]


def pick(props: Dict[str, Any], keys: Tuple[str, ...], default: Any = None) -> Any:
    for k in keys:
        if k in props and props[k] not in (None, ""):
            return props[k]
    return default


def pad_code(val: Any) -> str:
    try:
        return f"{int(str(val).strip()):02d}"
    except (ValueError, TypeError):
        return str(val or "").strip().zfill(2)


def normalize_wilaya_feature(feat: Dict[str, Any], precision: int) -> Dict[str, Any]:
    props = feat.get("properties") or {}
    code = pad_code(pick(props, ("code", "wilaya_code", "id_wilaya", "id", "code_wilaya", "CC_1")))
    code_int = int(code) if code.isdigit() else 0
    clean_props: Dict[str, Any] = {
        "code": code,
        "nom_fr": str(pick(props, ("nom_fr", "name_fr", "name", "NAME_1", "wilaya_name_ascii"), f"Wilaya {code}")).strip(),
        "nom_ar": str(pick(props, ("nom_ar", "name_ar", "wilaya_name", "ar_name"), "")).strip(),
        "is_new_2026": code_int >= 59,
    }
    for optional_key in ("communes_count", "dairas_count", "post_offices_count", "parent_58"):
        if optional_key in props and props[optional_key] is not None:
            clean_props[optional_key] = props[optional_key]

    geom = dict(feat.get("geometry") or {})
    if "coordinates" in geom:
        geom["coordinates"] = round_coords(geom["coordinates"], precision)

    return {
        "type": "Feature",
        "id": code,
        "properties": clean_props,
        "geometry": geom,
    }


def normalize_commune_feature(feat: Dict[str, Any], precision: int) -> Tuple[str, Dict[str, Any]]:
    props = feat.get("properties") or {}
    w_code = pad_code(pick(props, ("wilaya_code", "id_wilaya", "code_wilaya", "wilaya_id")))
    c_code = str(pick(props, ("code_commune", "ons_code", "id", "code"), "")).strip()
    if (not w_code or w_code == "00") and len(c_code) >= 2 and c_code[:2].isdigit():
        w_code = c_code[:2]

    clean_props = {
        "id": str(pick(props, ("id", "commune_id", "code_commune"), "")).strip(),
        "code_commune": c_code,
        "wilaya_code": w_code,
        "nom_fr": str(pick(props, ("nom_fr", "name_fr", "commune_name_ascii", "name", "NAME_2"), "")).strip(),
        "nom_ar": str(pick(props, ("nom_ar", "name_ar", "commune_name", "ar_name"), "")).strip(),
        "daira_fr": str(pick(props, ("daira_fr", "daira_name", "daira"), "")).strip(),
    }

    geom = dict(feat.get("geometry") or {})
    if "coordinates" in geom:
        geom["coordinates"] = round_coords(geom["coordinates"], precision)

    return w_code, {
        "type": "Feature",
        "properties": clean_props,
        "geometry": geom,
    }


def write_geojson(path: Path, fc: Dict[str, Any]) -> Tuple[int, int]:
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(fc, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    path.write_bytes(raw)
    gz = gzip.compress(raw, compresslevel=9)
    return len(raw), len(gz)


def main() -> None:
    parser = argparse.ArgumentParser(description="Optimise wilayas-69.geojson et découpe communes.geojson par wilaya.")
    parser.add_argument("--wilayas", type=Path, default=None, help="GeoJSON source des 69 wilayas")
    parser.add_argument("--communes", type=Path, default=None, help="GeoJSON source des 1 541 communes")
    parser.add_argument("--out-dir", type=Path, default=Path("data/geojson"), help="Dossier de sortie")
    parser.add_argument("--precision", type=int, default=4, help="Nombre de décimales GPS (4 ≈ 11m, recommandé)")
    args = parser.parse_args()

    manifest: Dict[str, Any] = {
        "precision": args.precision,
        "wilayas_layer": None,
        "communes_layers": {},
    }

    if args.wilayas and args.wilayas.is_file():
        src_w = json.loads(args.wilayas.read_text(encoding="utf-8-sig"))
        feats = [normalize_wilaya_feature(f, args.precision) for f in src_w.get("features", [])]
        feats.sort(key=lambda f: f["properties"]["code"])
        out_w = args.out_dir / "wilayas-69.geojson"
        fc = {
            "type": "FeatureCollection",
            "bbox": compute_bbox(feats),
            "features": feats,
        }
        raw_b, gz_b = write_geojson(out_w, fc)
        manifest["wilayas_layer"] = {
            "path": "wilayas-69.geojson",
            "features": len(feats),
            "raw_bytes": raw_b,
            "gzip_bytes": gz_b,
        }
        print(f"[OK] {out_w} ({len(feats)} wilayas) -> raw={raw_b/1024:.1f} Ko | gzip={gz_b/1024:.1f} Ko")

    if args.communes and args.communes.is_file():
        src_c = json.loads(args.communes.read_text(encoding="utf-8-sig"))
        buckets: Dict[str, List[Dict[str, Any]]] = {}
        for feat in src_c.get("features", []):
            w_code, norm_feat = normalize_commune_feature(feat, args.precision)
            if w_code:
                buckets.setdefault(w_code, []).append(norm_feat)

        total_raw = 0
        total_gz = 0
        for w_code in sorted(buckets.keys()):
            c_feats = buckets[w_code]
            rel_path = f"communes/w{w_code}.geojson"
            fc = {
                "type": "FeatureCollection",
                "wilaya_code": w_code,
                "bbox": compute_bbox(c_feats),
                "features": c_feats,
            }
            raw_b, gz_b = write_geojson(args.out_dir / rel_path, fc)
            total_raw += raw_b
            total_gz += gz_b
            manifest["communes_layers"][w_code] = {
                "path": rel_path,
                "features": len(c_feats),
                "bbox": fc["bbox"],
                "raw_bytes": raw_b,
                "gzip_bytes": gz_b,
            }
        print(
            f"[OK] {len(buckets)} fichiers communes/wXX.geojson générés "
            f"(total raw={total_raw/1024:.1f} Ko | gzip={total_gz/1024:.1f} Ko)"
        )

    manifest_path = args.out_dir / "manifest.json"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OK] Manifest écrit : {manifest_path}")


if __name__ == "__main__":
    main()
