# Algeria-Cities v2.3.0 (Wilayas, Daïras, Communes, Bureaux de Poste, GeoJSON Boundaries & Static REST API) 🇩🇿

[![Version](https://img.shields.io/badge/Version-2.3.0-059669?style=flat-square)](CHANGELOG.md)
[![Wilayas](https://img.shields.io/badge/Wilayas-69-006233?style=flat-square)](#dataset-overview)
[![Daïras](https://img.shields.io/badge/Da%C3%AFras%20%2F%20Circ.-551-006233?style=flat-square)](#dataset-overview)
[![Communes](https://img.shields.io/badge/Communes-1541-006233?style=flat-square)](#dataset-overview)
[![Post Offices](https://img.shields.io/badge/Bureaux%20de%20Poste-3907-d97706?style=flat-square)](#dataset-overview)
[![GeoJSON](https://img.shields.io/badge/GeoJSON%20Layers-7%20(IoU%201.000)-0284c7?style=flat-square)](#geojson-administrative-boundaries)
[![Formats](https://img.shields.io/badge/Formats-REST%20API%20|%20JSON%20|%20CSV%20|%20GeoJSON%20|%20MySQL%20|%20PostgreSQL%20|%20SQLite%20|%20SVG-blue?style=flat-square)](#repository-structure)
[![Validate Dataset](https://github.com/alaeddine3006/Algeria-Cities/actions/workflows/validate-data.yml/badge.svg)](https://github.com/alaeddine3006/Algeria-Cities/actions/workflows/validate-data.yml)

A **normalized (3NF), relational, bilingual (French & Arabic)** open-source database, **topologically verified GeoJSON administrative boundaries suite**, and **zero-cost Static REST API** of Algeria's complete administrative divisions — **69 wilayas**, **551 daïras & circonscriptions**, **1,541 communes**, and **3,907 Algérie Poste offices** — aligned with **JORADP 2026** (Law n° 26-06 & Decree n° 26-112), **ONS 2021**, **ARPCE**, **OpenStreetMap**, and **GeoAlgeria / data-dz.com**.

> **FR :** Base relationnelle 3NF bilingue (FR/AR), couches GeoJSON officielles des 69 wilayas et 1 541 communes (haute précision et allégées, vérifiées topologiquement avec IoU = 1.000000), API REST statique gratuite (sans clé), carte SVG interactive et adaptateur livraison/e-commerce (Yalidine, ZR Express, Maystro, Wocart).
>
> **AR :** قاعدة بيانات علائقية (3NF) ثنائية اللغة، مع حزمة حدود جغرافية GeoJSON كاملة للولايات الـ69 والبلديات الـ1541 (بما فيها النسخة المفصّلة عالية الدقة للولايات الـ11 الجديدة 59–69 متطابقة حرفياً مع حدود البلديات عند التكبير العالي بنسبة `IoU = 1.000000` وصفر تداخل)، وواجهة برمجة REST مجانية وخريطة SVG تفاعلية و3907 مكتب بريد.

---

## What's New in v2.3.0

- **Complete GeoJSON Administrative Boundaries Suite (`data/geojson/` — 6 new polygon layers + post offices):**
  - Added full national boundaries for all **69 wilayas** (both lightweight simplified and high-resolution detailed) and all **1,541 communes**.
  - Added **both simplified & high-resolution detailed layers for the 11 new 2026 wilayas (`59–69`)**:
    - **`wilayas-59-69-new-2026-detailed.geojson`** *(NEW — 5,373 vertices, 92.3 KB)*: Extracted directly from `wilayas-69-boundaries-detailed.geojson` for **pixel-exact, high-zoom alignment** (`IoU = 1.000000`, `SymDiff = 0.0000%`) with `communes-new-wilayas-59-69.geojson`.
    - **`wilayas-59-69-new-2026.geojson`** *(886 vertices, 18.5 KB)*: Lightweight simplified overlay for fast national-scale web previews.
- **Enriched Wilaya GeoJSON Properties (Zero `null` fields):** Every wilaya feature across all 4 wilaya GeoJSON files now includes complete, non-null metadata synchronized with `data/json/wilayas.json`: `code`, `code_str`, `name_fr`, `name_ar`, `cohort`, `annee_creation`, `wilaya_code_58`, `wilaya_code_48`, `phone_code`, `postal_code_prefix`, `dairas_count`, `communes_count`, and `osm_relation_id`.
- **100% Topological & Spatial QA Verification:**
  - **Unary Union parity:** Union of commune polygons matches every detailed wilaya polygon with **`IoU = 1.000000`** and **`SymDiff = 0.0000%`** across all **69 / 69 wilayas** (`0` overlaps, `0` internal gaps/holes, `0` invalid geometries).
  - **100% Join Key Parity:** All **1,541 / 1,541** `code_commune` and `wilaya_code` values in `communes-1541-boundaries.geojson` match `data/json/communes.json` identically.
  - **100% Point-in-Polygon GPS Verification:** All **1,541 / 1,541** commune GPS coordinates fall strictly inside both their assigned commune polygon and wilaya polygon (`108/108` in new wilayas `59–69`, `23/23` in Bou Saâda `68`), and **3,890 / 3,894 (99.90%)** geolocated post offices fall inside their assigned wilaya (`194/194` in new wilayas `59–69`, `42/42` in Bou Saâda `68`).
- **Expanded Automated Validator (`scripts/validate.py`):** Now validates all 7 GeoJSON layers (schema, feature counts, non-null properties, and 100% `code_commune` / `wilaya_code` parity with the 3NF dataset) in CI with zero external dependencies, plus optional Shapely geometry/IoU checks when run locally.

<details>
<summary><strong>Highlights from v2.1.0 (included in this release)</strong></summary>

- **Static REST API v1 (`api/v1/` + `api/openapi.yaml`):** Zero-server, key-free REST endpoints ready for GitHub Pages and jsDelivr CDN.
- **100% Polygon-Verified GPS Coordinates (`data-dz.com`):** 1,541 / 1,541 communes verified inside their official boundaries, 0 duplicates.
- **3,907 Real Algérie Poste Offices (`bureaux_poste`):** Full `1 commune → N post offices` network with unique 5-digit `code_postal`, classes (`CE`, `HC`, `R1`–`R4`, `GA`), and GPS (`1,540 / 1,541` communes covered; `Larbaa 0561` confirmed `null` per Wilaya de Batna).
- **JORADP 2026 Legal Alignment (`551` daïras/circonscriptions):** Décret présidentiel n° 26-112 (Alger), Aïn Smara (25), Tabelbala → Béni Abbès (52), Illizi (33), El Meniaa (58), Houari Boumédiène (24), and Ordonnance n° 21-03 for El Borma (30).
- **Telephone Area Codes (`indicatif_tel`):** Included for all 69 wilayas (ARPCE).
- **Interactive 69-Wilaya SVG Map (`docs/index.html` + `assets/algeria-69-wilayas.svg`)** & **E-Commerce Carrier Bridge (`data/carriers/`)** for Yalidine, ZR Express, Maystro, Wocart, and WooCommerce.

</details>

---

## GeoJSON Administrative Boundaries (`data/geojson/`)

All 7 GeoJSON files use **WGS 84 (`EPSG:4326`)** coordinate reference system (`[longitude, latitude]`) and are 100% RFC 7946 compliant with zero invalid geometries.

### File Catalog & Precision Tiers

| File (`data/geojson/`) | Features | Vertices | Size | Geometry | Precision Tier | Recommended Use Case |
|---|---:|---:|---:|---|---|---|
| `wilayas-69-boundaries.geojson` | 69 | 7,076 | 140.9 KB | Polygon / MultiPolygon | Simplified | Fast national choropleths, dashboards, mobile apps |
| `wilayas-69-boundaries-detailed.geojson` | 69 | 53,370 | 906.7 KB | Polygon / MultiPolygon | **High-Res Detailed** | GIS analysis, Leaflet/MapLibre high zoom, exact match with `communes-1541` (`IoU = 1.000000`) |
| `wilayas-59-69-new-2026.geojson` | 11 | 886 | 18.5 KB | Polygon | Simplified | Lightweight highlight of the 11 new 2026 wilayas on national overview maps |
| `wilayas-59-69-new-2026-detailed.geojson` | 11 | **5,373** | 92.3 KB | Polygon | **High-Res Detailed (NEW)** | **Exact high-zoom match (`IoU = 1.000000`) with `communes-new-wilayas-59-69.geojson`** — zero border gaps or corner clipping |
| `communes-1541-boundaries.geojson` | 1,541 | 205,740 | 3,818.1 KB | Polygon / MultiPolygon | **High-Res Detailed** | Full commune-level GIS, delivery zoning, point-in-polygon lookups |
| `communes-new-wilayas-59-69.geojson` | 108 | 14,804 | 272.6 KB | Polygon | **High-Res Detailed** | All 108 communes belonging to the 11 new 2026 wilayas (`59–69`) |
| `bureaux_poste.geojson` | 3,894 | 3,894 | 1,498.1 KB | Point | Exact / BaridiMap | Stop-desk & Algérie Poste office locator maps |

### Which Layer Pair Should You Use Together?

- **High-Zoom / GIS / Exact Commune + Wilaya Overlays (11 New Wilayas):**
  Pair **`wilayas-59-69-new-2026-detailed.geojson`** + **`communes-new-wilayas-59-69.geojson`** — every shared border vertex matches identically (`IoU = 1.000000`, `SymDiff = 0.0000%`).
- **High-Zoom / GIS / Full National Map (69 Wilayas + 1,541 Communes):**
  Pair **`wilayas-69-boundaries-detailed.geojson`** + **`communes-1541-boundaries.geojson`** (`IoU = 1.000000` across all 69 wilayas).
- **Lightweight Web / National Choropleth (Low Bandwidth):**
  Pair **`wilayas-69-boundaries.geojson`** + **`wilayas-59-69-new-2026.geojson`** (both use the same simplified geometry tier; total ~159 KB uncompressed).

### 11 New 2026 Wilayas (Law n° 26-06) — Verified Counts & Precision Gain

| Code | Wilaya (FR / AR) | Mother Wilaya (Remaining Communes) | Daïras | Communes | Vertices (Simplified → Detailed) | Union IoU vs Communes (Simplified → Detailed) | OSM Relation ID |
|---:|---|---|---:|---:|---:|---:|---:|
| `59` | Aflou (آفلو) | `03` Laghouat (12) | 5 | 12 | 64 → **410** | 0.99107 → **1.000000** | `20442307` |
| `60` | Barika (بريكة) | `05` Batna (53) | 3 | 8 | 76 → **579** | 0.98536 → **1.000000** | `20419608` |
| `61` | El Kantara (القنطرة) | `07` Biskra (22) | 3 | 5 | 43 → **327** | 0.97588 → **1.000000** | `20420206` |
| `62` | Bir El Ater (بئر العاتر) | `12` Tébessa (24) | 2 | 4 | 72 → **541** | 0.98368 → **1.000000** | `20421910` |
| `63` | El Aricha (العريشة) | `13` Tlemcen (49) | 2 | 4 | 39 → **286** | 0.98132 → **1.000000** | `20815946` |
| `64` | Ksar Chellala (قصر الشلالة) | `14` Tiaret (36) | 2 | 6 | 56 → **342** | 0.98337 → **1.000000** | `20442362` |
| `65` | Aïn Ouessara (عين وسارة) | `17` Djelfa (18) | 4 | 10 | 88 → **439** | 0.98978 → **1.000000** | `20442406` |
| `66` | Messaad (مسعد) | `17` Djelfa (18) | 2 | 8 | 111 → **467** | 0.99381 → **1.000000** | `20812604` |
| `67` | Ksar El Boukhari (قصر البخاري) | `26` Médéa (43) | 6 | 21 | 134 → **1,055** | 0.98054 → **1.000000** | `20953792` |
| `68` | **Bou Saâda (بوسعادة)** | `28` M'Sila (24) | 8 | **23** | 119 → **614** | 0.99084 → **1.000000** | `20819318` |
| `69` | El Abiodh Sidi Cheikh (الأبيض سيدي الشيخ) | `32` El Bayadh (15) | 3 | 7 | 84 → **313** | 0.99720 → **1.000000** | `20816671` |
| **Total** | **11 New Wilayas** | **10 Mother Wilayas** | **40** | **108** | **886 → 5,373** | **100% Exact (`1.000000`)** | — |

### Quick Example: High-Zoom Leaflet Overlay (New Wilayas + Communes)

```javascript
const CDN = "https://cdn.jsdelivr.net/gh/alaeddine3006/Algeria-Cities@main/data/geojson";

// Load matching high-resolution layers for zero-gap high-zoom rendering
const [communesNew, wilayasNewDetailed] = await Promise.all([
  fetch(`${CDN}/communes-new-wilayas-59-69.geojson`).then(r => r.json()),
  fetch(`${CDN}/wilayas-59-69-new-2026-detailed.geojson`).then(r => r.json())
]);

// Render communes underneath and exact outer wilaya boundary on top
L.geoJSON(communesNew, {
  style: { color: "#a50f15", weight: 1, fillColor: "#ffcccc", fillOpacity: 0.45 },
  onEachFeature: (f, layer) => layer.bindPopup(`${f.properties.name_fr} (${f.properties.name_ar}) — W${f.properties.wilaya_code}`)
}).addTo(map);

L.geoJSON(wilayasNewDetailed, {
  style: { color: "#7f0000", weight: 2.5, fillOpacity: 0 },
  onEachFeature: (f, layer) => layer.bindTooltip(`${f.properties.code_str} — ${f.properties.name_fr} (${f.properties.communes_count} communes)`)
}).addTo(map);
```

### Spatial QA Verification Summary

| Audit Test | Scope | Result |
|---|---|---|
| Geometry Validity (`Shapely is_valid`) | All 6 polygon GeoJSON files (1,781 polygons) | **100% valid (`0` self-intersections, `0` empty)** |
| Unary Union vs Detailed Wilaya Boundary | All 69 wilayas & 11 new wilayas | **`IoU = 1.000000`, `SymDiff = 0.0000%` (69/69)** |
| Pairwise Overlaps & National Internal Holes | 69 wilayas + 1,541 communes | **`0` overlaps (`> 0.01 km²`), `0` internal holes** |
| Join Key Parity (`code_commune` + `wilaya_code`) | `communes-1541-boundaries.geojson` vs `communes.json` | **1,541 / 1,541 (100.00%) exact match** |
| Commune GPS Point-in-Polygon | 1,541 communes (`communes.json`) | **1,541 / 1,541 (100.00%) inside wilaya & commune** |
| Post Office GPS Point-in-Polygon | 3,894 geolocated offices (`bureaux_poste.json`) | **3,890 / 3,894 (99.90%) inside wilaya** (`194/194` in `59–69`) |

---

## Entity-Relationship Diagram (4-Table 3NF)

```mermaid
erDiagram
    WILAYAS ||--o{ DAIRAS : "contains"
    DAIRAS ||--o{ COMMUNES : "contains"
    COMMUNES ||--o{ BUREAUX_POSTE : "0..N offices"

    WILAYAS {
        int id PK "1..69"
        varchar nom_fr
        varchar nom_ar
        char code_postal_prefixe "01..48"
        char indicatif_tel "021..049"
        int wilaya_code_58 "1..58"
        int wilaya_code_48 "1..48"
        int annee_creation "1984|2019|2026"
        decimal latitude
        decimal longitude
    }
    DAIRAS {
        int id PK "551 rows"
        varchar nom_fr
        varchar nom_ar
        varchar type "daira|circonscription"
        int id_wilaya FK
    }
    COMMUNES {
        int id PK "1..1541"
        varchar nom_fr
        varchar nom_ar
        int code_commune UK "ONS 2021 (joins GeoJSON)"
        char code_postal "nullable (Larbaa 0561)"
        decimal latitude
        decimal longitude
        int id_daira FK
    }
    BUREAUX_POSTE {
        int id PK "1..3907"
        char code_postal UK "CHAR(5)"
        char code_postal_ancien
        varchar nom_fr
        varchar nom_ar
        varchar classe "CE|HC|R1..R4|GA"
        varchar adresse_fr
        varchar adresse_ar
        decimal latitude
        decimal longitude
        boolean is_principal
        int id_commune FK
    }
```

---

## Quick Start: Static REST API (Zero Key, Zero Server)

Use directly via **jsDelivr CDN** or enable **GitHub Pages** (workflow included in `.github/workflows/deploy-pages.yml`):

```javascript
const BASE = "https://cdn.jsdelivr.net/gh/alaeddine3006/Algeria-Cities@main/api/v1";

// 1. All 69 wilayas (with phone codes, postal prefixes, 58/48 lineage & counts)
const wilayas = await fetch(`${BASE}/wilayas.json`).then(r => r.json());

// 2. Full details for Bou Saâda (68) with nested dairas & 23 communes
const bousaada = await fetch(`${BASE}/wilayas/68.json`).then(r => r.json());

// 3. All Algérie Poste offices in Batna (05)
const batnaPost = await fetch(`${BASE}/wilayas/5/postoffices.json`).then(r => r.json());

// 4. O(1) Postal Code Lookup (prefix 28 -> 28001 Bou Saâda)
const cp28 = await fetch(`${BASE}/postal-codes/by-prefix/28.json`).then(r => r.json());
console.log(cp28["28001"]);
```

Full OpenAPI 3.0.3 documentation: [`api/openapi.yaml`](api/openapi.yaml).

---

## SQL Import (MySQL, PostgreSQL, SQLite)

```bash
# MySQL / MariaDB (InnoDB, utf8mb4)
mysql -u root -p --default-character-set=utf8mb4 your_db < data/sql/algeria_mysql.sql

# PostgreSQL
psql -U postgres -d your_db -f data/sql/algeria_postgresql.sql

# SQLite 3
sqlite3 algeria.db < data/sql/algeria_sqlite.sql
```

---

## Repository Structure

```text
Algeria-Cities/
├── api/
│   ├── openapi.yaml                                # OpenAPI 3.0.3 specification (v2.3.0)
│   └── v1/                                         # 889 static REST JSON endpoints (CDN / Pages ready)
├── assets/
│   └── algeria-69-wilayas.svg                      # Standalone 69-wilaya SVG vector map
├── docs/
│   └── index.html                                  # Interactive 69-wilaya SVG map & API explorer (GitHub Pages)
├── data/
│   ├── json/                                       # Master 3NF JSON + split wilayas/dairas/communes/bureaux_poste
│   ├── csv/                                        # UTF-8 BOM CSVs (Excel-ready for Arabic)
│   ├── sql/                                        # MySQL, PostgreSQL, SQLite 3 dumps (4 tables, 6,068 rows)
│   ├── geojson/
│   │   ├── wilayas-69-boundaries.geojson           # 69 wilayas (simplified, 141 KB)
│   │   ├── wilayas-69-boundaries-detailed.geojson  # 69 wilayas (detailed, 907 KB, IoU=1.000)
│   │   ├── wilayas-59-69-new-2026.geojson          # 11 new 2026 wilayas (simplified, 19 KB)
│   │   ├── wilayas-59-69-new-2026-detailed.geojson # 11 new 2026 wilayas (detailed, 92 KB, IoU=1.000)
│   │   ├── communes-1541-boundaries.geojson        # All 1,541 communes (detailed, 3.8 MB)
│   │   ├── communes-new-wilayas-59-69.geojson      # 108 communes of wilayas 59-69 (detailed, 273 KB)
│   │   └── bureaux_poste.geojson                   # 3,894 geolocated Algérie Poste offices
│   ├── carriers/                                   # Yalidine, ZR Express, Maystro + 69↔58/48 bridge
│   └── metadata/                                   # wilaya_lineage, phone_code_provenance, dairas_audit, name_history
├── examples/
│   ├── javascript/                                 # cascading-select.html, usage.js, ecommerce-wocart-checkout.js
│   ├── python/                                     # usage.py
│   ├── php/                                        # usage.php (Laravel / WooCommerce ready)
│   └── sql/                                        # sample_queries.sql
├── scripts/
│   ├── build_exports.py                            # Regenerate split JSON, CSV, GeoJSON & SQL dumps
│   ├── build_api.py                                # Regenerate Static REST API v1 & OpenAPI spec
│   └── validate.py                                 # Recursive integrity, SQLite FK, GeoJSON & API validator
├── DATA_SOURCES.md                                 # Legal references & MIT / ODbL-1.0 attribution
├── DIFF_v2.1.0.md                                  # Complete v2.0 → v2.1 audit & GPS diff log
└── CHANGELOG.md
```

---

## Run Validation & Rebuild Locally

```bash
python scripts/build_exports.py   # Rebuild split JSON, CSV, GeoJSON, and SQL dumps
python scripts/build_api.py       # Rebuild Static REST API v1 endpoints
python scripts/validate.py        # Run full recursive, SQLite FK & GeoJSON test suite
python examples/python/usage.py
node examples/javascript/usage.js
node examples/javascript/ecommerce-wocart-checkout.js
```

## Licensing & Attribution

- **Code, scripts, examples, SVG Explorer & docs:** [MIT License](LICENSE).
- **Geographic coordinates, GeoJSON boundaries & postal network:** Aligned with **GeoAlgeria / data-dz.com** (`divisions-administratives`) and **OpenStreetMap** contributors (**ODbL-1.0**), alongside **JORADP**, **ONS**, **Algérie Poste**, and **ARPCE** (see [`DATA_SOURCES.md`](DATA_SOURCES.md)).
