# Algeria-Cities v2.1.0 (Wilayas, Daïras, Communes, Bureaux de Poste & Static REST API) 🇩🇿

[![Version](https://img.shields.io/badge/Version-2.1.0-059669?style=flat-square)](CHANGELOG.md)
[![Wilayas](https://img.shields.io/badge/Wilayas-69-006233?style=flat-square)](#dataset-overview)
[![Daïras](https://img.shields.io/badge/Da%C3%AFras%20%2F%20Circ.-551-006233?style=flat-square)](#dataset-overview)
[![Communes](https://img.shields.io/badge/Communes-1541-006233?style=flat-square)](#dataset-overview)
[![Post Offices](https://img.shields.io/badge/Bureaux%20de%20Poste-3907-d97706?style=flat-square)](#dataset-overview)
[![Formats](https://img.shields.io/badge/Formats-REST%20API%20|%20JSON%20|%20CSV%20|%20GeoJSON%20|%20MySQL%20|%20PostgreSQL%20|%20SQLite%20|%20SVG-blue?style=flat-square)](#repository-structure)
[![Validate Dataset](https://github.com/alaeddine3006/Algeria-Cities/actions/workflows/validate-data.yml/badge.svg)](https://github.com/alaeddine3006/Algeria-Cities/actions/workflows/validate-data.yml)

A **normalized (3NF), relational, bilingual (French & Arabic)** open-source database and **zero-cost Static REST API** of Algeria's complete administrative divisions — **69 wilayas**, **551 daïras & circonscriptions**, **1,541 communes**, and **3,907 Algérie Poste offices** — aligned with **JORADP 2026** (Law n° 26-06 & Decree n° 26-112), **ONS 2021**, **ARPCE**, and **GeoAlgeria / data-dz.com**.

> **FR :** Base relationnelle 3NF bilingue (FR/AR), API REST statique gratuite (sans clé), carte SVG interactive des 69 wilayas et adaptateur livraison/e-commerce (Yalidine, ZR Express, Maystro, Wocart).
>
> **AR :** قاعدة بيانات علائقية (3NF) ثنائية اللغة مع واجهة برمجة REST مجانية وخريطة SVG تفاعلية للولايات الـ69 و3907 مكتب بريد، متوافقة مع الجريدة الرسمية 2026 وdata-dz.

---

## What's New in v2.1.0

- **Static REST API v1 (`api/v1/` + `api/openapi.yaml`):** Zero-server, key-free REST endpoints ready for **GitHub Pages** and **jsDelivr CDN** — no manual file downloads needed.
- **100% Polygon-Verified GPS Coordinates (`data-dz.com`):** Replaced legacy GPS coordinates with `data-dz` (GeoAlgeria) coordinates + polygon interior verification (`1,541 / 1,541` communes strictly inside their official boundaries, `0` duplicates).
- **3,907 Real Algérie Poste Offices (`bureaux_poste`):** Full `1 commune → N post offices` network with unique 5-digit `code_postal`, classes (`CE`, `HC`, `R1`–`R4`, `GA`), GPS, and 135 mojibake addresses cleaned (`1,540 / 1,541` communes covered; `Larbaa 0561` confirmed `null` per Wilaya de Batna).
- **JORADP 2026 Legal Alignment (`551` daïras/circonscriptions):** Includes **Décret présidentiel n° 26-112 (8 mars 2026)** for Alger, **Aïn Smara (25)**, **Tabelbala → Béni Abbès (52)**, **Illizi (33)** (4 daïras), **El Meniaa (58)** (1 daïra), **Houari Boumédiène (24)**, and **Ordonnance n° 21-03** for **El Borma (30)**.
- **Telephone Area Codes (`indicatif_tel`):** Included for all **69 wilayas** (ARPCE geographic zones inherited by cohorts `49–58` and `59–69`).
- **Interactive 69-Wilaya SVG Map (`docs/index.html` + `assets/algeria-69-wilayas.svg`):** Real geographic contours, clickable wilayas, FR/AR RTL toggle, search, and API snippet generator.
- **E-Commerce & Delivery Compatibility (`data/carriers/`):** Ready-to-use `69 ↔ 58/48` wilaya mapping for Yalidine, ZR Express, Maystro, Wocart, and WooCommerce checkouts.
- **Recursive Validation (`scripts/validate.py`):** Full recursive tree walk (`Wilaya → Daïra → Commune → Bureau de poste`) + live SQLite FK verification in GitHub Actions.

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
        int code_commune UK "ONS 2021"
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

// 2. Full details for Bou Saâda (68) with nested dairas & communes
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
│   ├── openapi.yaml                  # OpenAPI 3.0.3 specification
│   └── v1/                           # 889 static REST JSON endpoints (CDN / Pages ready)
├── assets/
│   └── algeria-69-wilayas.svg        # Standalone 69-wilaya SVG vector map
├── docs/
│   └── index.html                    # Interactive 69-wilaya SVG map & API explorer (GitHub Pages)
├── data/
│   ├── json/                         # Master 3NF JSON + split wilayas/dairas/communes/bureaux_poste
│   ├── csv/                          # UTF-8 BOM CSVs (Excel-ready for Arabic)
│   ├── sql/                          # MySQL, PostgreSQL, SQLite 3 dumps (4 tables, 6,068 rows)
│   ├── geojson/                      # bureaux_poste.geojson (3,894 geolocated offices)
│   ├── carriers/                     # Yalidine, ZR Express, Maystro + 69↔58/48 bridge
│   └── metadata/                     # wilaya_lineage, phone_code_provenance, dairas_audit, name_history
├── examples/
│   ├── javascript/                   # cascading-select.html, usage.js, ecommerce-wocart-checkout.js
│   ├── python/                       # usage.py
│   ├── php/                          # usage.php (Laravel / WooCommerce ready)
│   └── sql/                          # sample_queries.sql
├── scripts/
│   ├── build_exports.py              # Regenerate split JSON, CSV, GeoJSON & SQL dumps
│   ├── build_api.py                  # Regenerate Static REST API v1 & OpenAPI spec
│   └── validate.py                   # Recursive integrity, SQLite FK, hygiene & API validator
├── DATA_SOURCES.md                   # Legal references & MIT / ODbL-1.0 attribution
├── DIFF_v2.1.0.md                    # Complete v2.0 → v2.1 audit & GPS diff log
└── CHANGELOG.md
```

---

## Run Validation & Rebuild Locally

```bash
python scripts/build_exports.py   # Rebuild split JSON, CSV, GeoJSON, and SQL dumps
python scripts/build_api.py       # Rebuild Static REST API v1 endpoints
python scripts/validate.py        # Run full recursive & SQLite FK test suite
python examples/python/usage.py
node examples/javascript/usage.js
node examples/javascript/ecommerce-wocart-checkout.js
```

## Licensing & Attribution

- **Code, scripts, examples, SVG Explorer & docs:** [MIT License](LICENSE).
- **Geographic coordinates, boundaries & postal network:** Aligned with **GeoAlgeria / data-dz.com** (`divisions-administratives`) and **OpenStreetMap** contributors (**ODbL-1.0**), alongside **JORADP**, **ONS**, **Algérie Poste**, and **ARPCE** (see [`DATA_SOURCES.md`](DATA_SOURCES.md)).
