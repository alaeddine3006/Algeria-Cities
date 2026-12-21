#!/usr/bin/env python3
"""Generate static REST API v1 JSON endpoints (GitHub Pages / jsDelivr ready) and OpenAPI 3.0 spec."""

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MASTER_JSON = ROOT / "data" / "json" / "algeria_wilayas_dairas_communes.json"
API_ROOT = ROOT / "api"
V1 = API_ROOT / "v1"


def dump_json(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def main() -> None:
    data = json.loads(MASTER_JSON.read_text(encoding="utf-8"))
    wilayas = data["wilayas"]
    dairas = data["dairas"]
    communes = data["communes"]
    bureaux = data["bureaux_poste"]

    if V1.exists():
        shutil.rmtree(V1)
    V1.mkdir(parents=True, exist_ok=True)

    dairas_by_w = {}
    for d in dairas:
        dairas_by_w.setdefault(d["id_wilaya"], []).append(d)

    communes_by_d = {}
    for c in communes:
        communes_by_d.setdefault(c["id_daira"], []).append(c)

    bureaux_by_c = {}
    for b in bureaux:
        bureaux_by_c.setdefault(b["id_commune"], []).append(b)

    w_map = {w["id"]: w for w in wilayas}
    d_map = {d["id"]: d for d in dairas}
    c_map = {c["id"]: c for c in communes}

    # 1. Manifest index.json
    manifest = {
        "name": "Algeria-Cities Static REST API",
        "version": "2.1.0",
        "updated": data["metadata"]["updated"],
        "counts": data["metadata"]["counts"],
        "base_urls": {
            "github_pages": "https://alaeddine3006.github.io/Algeria-Cities/api/v1",
            "jsdelivr_cdn": "https://cdn.jsdelivr.net/gh/alaeddine3006/Algeria-Cities@main/api/v1",
        },
        "endpoints": {
            "wilayas": "/wilayas.json",
            "wilaya_detail": "/wilayas/{id}.json",
            "wilaya_dairas": "/wilayas/{id}/dairas.json",
            "wilaya_communes": "/wilayas/{id}/communes.json",
            "wilaya_postoffices": "/wilayas/{id}/postoffices.json",
            "dairas": "/dairas.json",
            "daira_detail": "/dairas/{id}.json",
            "postal_codes_by_prefix": "/postal-codes/by-prefix/{prefix_01_58}.json",
            "search_index": "/search-index.json",
        },
    }
    (V1 / "index.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 2. Wilayas collection & nested endpoints
    wilayas_enriched = []
    for w in wilayas:
        wid = w["id"]
        w_dairas = dairas_by_w.get(wid, [])
        w_communes = [c for d in w_dairas for c in communes_by_d.get(d["id"], [])]
        w_bureaux = [b for c in w_communes for b in bureaux_by_c.get(c["id"], [])]

        summary = {
            **w,
            "counts": {
                "dairas": len(w_dairas),
                "communes": len(w_communes),
                "bureaux_poste": len(w_bureaux),
            },
        }
        wilayas_enriched.append(summary)

        # /wilayas/{id}.json
        dump_json(V1 / "wilayas" / f"{wid}.json", {
            **summary,
            "dairas": [
                {
                    **d,
                    "communes": communes_by_d.get(d["id"], []),
                }
                for d in w_dairas
            ],
        })
        # /wilayas/{id}/dairas.json
        dump_json(V1 / "wilayas" / str(wid) / "dairas.json", w_dairas)
        # /wilayas/{id}/communes.json
        dump_json(V1 / "wilayas" / str(wid) / "communes.json", w_communes)
        # /wilayas/{id}/postoffices.json
        dump_json(V1 / "wilayas" / str(wid) / "postoffices.json", w_bureaux)

    dump_json(V1 / "wilayas.json", wilayas_enriched)

    # 3. Dairas collection & individual endpoints
    dump_json(V1 / "dairas.json", dairas)
    for d in dairas:
        dump_json(V1 / "dairas" / f"{d['id']}.json", {
            **d,
            "wilaya": {
                "id": d["id_wilaya"],
                "nom_fr": w_map[d["id_wilaya"]]["nom_fr"],
                "nom_ar": w_map[d["id_wilaya"]]["nom_ar"],
            },
            "communes": communes_by_d.get(d["id"], []),
        })

    # 4. Postal codes grouped by 2-digit prefix (01..58) for O(1) lookup
    by_prefix = {}
    for b in bureaux:
        pref = b["code_postal"][:2]
        c = c_map[b["id_commune"]]
        d = d_map[c["id_daira"]]
        w = w_map[d["id_wilaya"]]
        by_prefix.setdefault(pref, {})[b["code_postal"]] = {
            **b,
            "commune_fr": c["nom_fr"],
            "commune_ar": c["nom_ar"],
            "daira_fr": d["nom_fr"],
            "id_wilaya": w["id"],
            "wilaya_fr": w["nom_fr"],
            "wilaya_ar": w["nom_ar"],
        }
    for pref, mapping in sorted(by_prefix.items()):
        dump_json(V1 / "postal-codes" / "by-prefix" / f"{pref}.json", mapping)

    # 5. Compact client-side search index (wilayas + communes)
    search_index = {
        "version": "2.1.0",
        "wilayas": [
            [w["id"], w["nom_fr"], w["nom_ar"], w["indicatif_tel"], w["code_postal_prefixe"]]
            for w in wilayas
        ],
        "communes": [
            [
                c["id"],
                c["nom_fr"],
                c["nom_ar"],
                c["code_postal"] or "",
                d_map[c["id_daira"]]["id_wilaya"],
                d_map[c["id_daira"]]["nom_fr"],
                c["lat"],
                c["long"],
            ]
            for c in communes
        ],
    }
    dump_json(V1 / "search-index.json", search_index)

    # 6. OpenAPI 3.0.3 Specification
    openapi_yaml = """openapi: 3.0.3
info:
  title: Algeria-Cities Static REST API
  version: 2.1.0
  description: |
    Zero-cost, key-free static REST API for Algeria's 69 wilayas, 551 daïras/circonscriptions,
    1,541 communes, and 3,907 Algérie Poste offices (aligned with Law n° 26-06, Decree n° 26-112,
    ONS 2021, ARPCE, and GeoAlgeria / data-dz.com).
  license:
    name: MIT (Code) / ODbL-1.0 (Geographic Data Attribution)
servers:
  - url: https://alaeddine3006.github.io/Algeria-Cities/api/v1
    description: GitHub Pages (Static REST API)
  - url: https://cdn.jsdelivr.net/gh/alaeddine3006/Algeria-Cities@main/api/v1
    description: jsDelivr Global CDN
paths:
  /index.json:
    get:
      summary: API manifest and dataset counts
      responses:
        '200':
          description: Manifest JSON
  /wilayas.json:
    get:
      summary: List all 69 wilayas (with phone codes, postal prefixes, 58/48 lineage, GPS, counts)
      responses:
        '200':
          description: Array of 69 wilaya objects
  /wilayas/{id}.json:
    get:
      summary: Full wilaya details with nested dairas and communes
      parameters:
        - name: id
          in: path
          required: true
          schema:
            type: integer
            minimum: 1
            maximum: 69
      responses:
        '200':
          description: Wilaya detail object
  /wilayas/{id}/dairas.json:
    get:
      summary: List dairas/circonscriptions in a wilaya
      parameters:
        - name: id
          in: path
          required: true
          schema:
            type: integer
            minimum: 1
            maximum: 69
      responses:
        '200':
          description: Array of dairas
  /wilayas/{id}/communes.json:
    get:
      summary: List communes in a wilaya
      parameters:
        - name: id
          in: path
          required: true
          schema:
            type: integer
            minimum: 1
            maximum: 69
      responses:
        '200':
          description: Array of communes
  /wilayas/{id}/postoffices.json:
    get:
      summary: List Algérie Poste offices in a wilaya
      parameters:
        - name: id
          in: path
          required: true
          schema:
            type: integer
            minimum: 1
            maximum: 69
      responses:
        '200':
          description: Array of post offices
  /dairas.json:
    get:
      summary: List all 551 dairas and administrative circonscriptions
      responses:
        '200':
          description: Array of 551 dairas
  /dairas/{id}.json:
    get:
      summary: Daira details with parent wilaya and communes
      parameters:
        - name: id
          in: path
          required: true
          schema:
            type: integer
      responses:
        '200':
          description: Daira object with communes
  /postal-codes/by-prefix/{prefix}.json:
    get:
      summary: Lookup map of all 5-digit postal codes sharing a 2-digit prefix (01..58)
      parameters:
        - name: prefix
          in: path
          required: true
          schema:
            type: string
            pattern: '^(0[1-9]|[1-4][0-9]|5[0-8])$'
      responses:
        '200':
          description: Dictionary keyed by 5-digit code_postal
  /search-index.json:
    get:
      summary: Compact client-side search index for all 69 wilayas and 1,541 communes
      responses:
        '200':
          description: Compact search arrays
"""
    (API_ROOT / "openapi.yaml").write_text(openapi_yaml, encoding="utf-8")

    total_files = sum(1 for _ in V1.rglob("*.json"))
    print(f"[OK] Static REST API v1 built: {total_files} JSON endpoints + api/openapi.yaml")


if __name__ == "__main__":
    main()
