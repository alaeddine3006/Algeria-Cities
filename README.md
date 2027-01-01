# Algeria Cities — 69 Wilayas, 548 Dairas, 1,541 Communes & 3,907 Post Offices (API, SQL, JSON, CSV, GeoJSON) Algeria-Cities v2.3.1

**Bilingual (FR / AR) 3NF Relational Database, Topologically Verified GeoJSON Boundaries, Static REST API v1 & E-Commerce Carrier Bridge for Algeria's Administrative Divisions.**

**69 Wilayas** · **551 Daïras & Circonscriptions** · **1,541 Communes** · **3,907 Algérie Poste Offices**

Aligned with official **JORADP** texts through December 2026 (`91-306`, `18-302`, `18-303`, `19-12`, `21-03`, `21-198`, `26-112`, `26-06`, `26-206`, `26-253`), **ONS 2021**, **Algérie Poste / BaridiMap**, **ARPCE**, **GeoAlgeria / data-dz.com**, and **OpenStreetMap**.

* **FR :** Base relationnelle 3NF bilingue (FR/AR), limites GeoJSON vérifiées topologiquement (`IoU = 1.000000`), API REST statique sans clé, portail double carte SVG + Leaflet, recherche floue côté client et adaptateurs e-commerce (Yalidine, ZR Express, Maystro, Noest, WooCommerce).
* **AR :** قاعدة بيانات علائقية (3NF) ثنائية اللغة، وحدود جغرافية GeoJSON عالية الدقة، وواجهة API REST مجانية، وبوابة خريطتين تفاعلية (SVG وLeaflet)، وبحث ضبابي سريع، ومحولات جاهزة لشركات التوصيل والتجارة الإلكترونية.

---

## What's New in v2.3.1 (Release Hardening & GitHub Polish)

* **Verified JORADP 2026 Legal Ledger:** Added [`data/metadata/joradp_legal_audit_2026.json`](data/metadata/joradp_legal_audit_2026.json) and updated [`DATA_SOURCES.md`](DATA_SOURCES.md) with complete decree traceability (`84-09` → `26-253`), explicit refutation of outdated figures (`553`, `548`, `550`, `547`), and clear exclusions (`26-282` electoral, `26-370/26-371` judicial).
* **Automated JORADP & ID-Persistence Gate (`scripts/audit_joradp_invariants.py`):** Verifies `69 / 551 / 1,541`, `W47 Ghardaïa = 8` (incl. `Mansoura`), `W58 El Meniaâ = 1`, `W33 Illizi = 4` (incl. `Debdeb #552`), `W16 Alger = 13` (`circonscription`), `W63 El Aricha = 2`, zero duplicate IDs, and zero Arabic tatweel (`ـ`).
* **Clean Packaging & Automated GitHub Releases:** Added `VERSION`, `.gitattributes`, `scripts/cleanup_repo_hygiene.py`, `scripts/sync_version_metadata.py`, `scripts/build_release_bundle.py`, `scripts/run_all_checks.py`, and `.github/workflows/release.yml` (tag → ZIP + `SHA256SUMS.txt`).
* **Reusable Carrier Bridge Adapters (`adapters/js/`, `adapters/php/`):** Zero-dependency ES Module and PHP 8.1+ adapters with FR/AR normalization, alias lookup, `is_principal` postal resolution, and `69 ↔ 58 ↔ 48` fallback.
* **Doc Consistency Fix:** Separated `v2.3.0` (Dual-Map portal, Fuzzy Search, 26 principal postal-code fixes, lazy GeoJSON) from `v2.2.0` (high-resolution GeoJSON boundary suite).

<details>
<summary><strong>Summary of v2.3.0, v2.2.0 & v2.1.0 Features (included in full)</strong></summary>

* **v2.3.0:** Dual-Map web portal (`docs/`), client-side fuzzy search (`docs/js/fuzzy-search.js`), lazy-loaded `communes/w01..w69.geojson`, `search-index.json`, `postal-codes/index.json`, `wilayas/lineage.json`, `meta.json`, and 26 corrected principal postal codes (`is_principal`).
* **v2.2.0:** Complete 7-file GeoJSON suite (`wilayas-69-boundaries*.geojson`, `wilayas-59-69-new-2026*.geojson`, `communes-1541-boundaries.geojson`, `communes-new-wilayas-59-69.geojson`, `bureaux_poste.geojson`) with `IoU = 1.000000` unary-union parity across all 69 wilayas.
* **v2.1.0:** 3,907 Algérie Poste offices (`1,540 / 1,541` communes; `Larbaa 0561` null), ARPCE phone codes (`indicatif_tel`), polygon-verified GPS coordinates, Static REST API v1 (`api/v1/` + `api/openapi.yaml`), SVG map, and carrier bridges.

</details>

---

## Official Territorial Breakdown (`551` Daïras & Circonscriptions)

| Cohort | Wilayas | Daïras / Circonscriptions | Legal Basis |
| :--- | :---: | :---: | :--- |
| **1984 (`01–48`)** | 48 | **485** | `84-09`, `91-306`, `18-302`, `18-303`, `21-198`, `26-112` |
| **2019 (`49–58`)** | 10 | **26** | `19-12`, `21-03`, `21-198` (`W58 El Meniaâ` = 1) |
| **2026 (`59–69`)** | 11 | **40** | `26-06`, `26-206`, `26-253` (`+1` net: `El Aricha` in `W63`) |
| **Total** | **69** | **551** | `485 + 26 + 40 = 551` (IDs preserved up to `#552`) |

> **Why is `daira #512` intentionally absent?** During `v2.1.0` alignment to Decree `21-198`, a residual `Mansourah` entry attached under `W58 El Meniaâ` was removed while keeping existing primary keys intact so `Debdeb` stays `#552` and external foreign keys do not break. `scripts/audit_joradp_invariants.py` explicitly verifies that **W47 Ghardaïa** keeps all 8 official daïras including **Mansoura**.

---

## 4-Table Relational Schema (3NF)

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
        int id PK "551 rows (gap at #512, Debdeb=#552)"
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

## Quick Start

### 1. Static REST API v1 (Zero Key, Zero Server)

```javascript
const BASE = "https://cdn.jsdelivr.net/gh/alaeddine3006/Algeria-Cities@main/api/v1";

const wilayas = await fetch(`${BASE}/wilayas.json`).then(r => r.json());
const bousaada = await fetch(`${BASE}/wilayas/68.json`).then(r => r.json());
const batnaPost = await fetch(`${BASE}/wilayas/5/postoffices.json`).then(r => r.json());
const lineage = await fetch(`${BASE}/wilayas/lineage.json`).then(r => r.json());
```

### 2. Carrier Bridge Adapter (Yalidine / ZR Express / Maystro / Noest / WooCommerce)

**JavaScript (ES Module — Node 20+ & Browser):**

```javascript
import { AlgeriaCarrierBridge } from "./adapters/js/algeria-carrier-bridge.mjs";

const bridge = new AlgeriaCarrierBridge({ wilayas, dairas, communes, postOffices });
const resolved = bridge.resolveWilaya("El Meniaa", { targetScheme: 58 });
const postal = bridge.getPrincipalPostalCode(communeId);
```

**PHP 8.1+ (Laravel / WooCommerce):**

```php
<?php
require_once __DIR__ . '/adapters/php/AlgeriaCarrierBridge.php';

$bridge = AlgeriaCarrierBridge::fromJsonDir(__DIR__ . '/data/json');
$wilaya = $bridge->resolveWilaya('بوسعادة', targetScheme: 48); // fallback -> 28 M'Sila
$postal = $bridge->getPrincipalPostalCode($communeId);
```

### 3. SQL Import

```bash
mysql -u root -p --default-character-set=utf8mb4 your_db < data/sql/algeria_mysql.sql
psql -U postgres -d your_db -f data/sql/algeria_postgresql.sql
sqlite3 algeria.db < data/sql/algeria_sqlite.sql
```

### 4. Validation & Clean Release Packaging

```bash
# Audit & archive legacy root clutter (preview first, then apply)
python scripts/cleanup_repo_hygiene.py --dry-run
python scripts/cleanup_repo_hygiene.py --apply

# Synchronize version string across API / manifest / docs
python scripts/sync_version_metadata.py --apply

# Run full quality gate (validate.py + JORADP invariants + version parity)
python scripts/run_all_checks.py

# Build clean GitHub release archive + SHA256SUMS.txt in dist/
python scripts/build_release_bundle.py --out-dir dist
```

---

## Repository Structure

```text
Algeria-Cities/
├── .github/
│   ├── ISSUE_TEMPLATE/        # data-correction.yml, feature-request.md
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── workflows/             # validate-data.yml, deploy-pages.yml, release.yml
├── adapters/
│   ├── js/                    # algeria-carrier-bridge.mjs (ESM, zero deps)
│   └── php/                   # AlgeriaCarrierBridge.php (PHP 8.1+, zero deps)
├── api/
│   ├── openapi.yaml           # OpenAPI 3.0.3 spec
│   └── v1/                    # Static REST JSON endpoints (CDN / Pages)
├── assets/
│   └── algeria-69-wilayas.svg # Standalone 69-wilaya vector map
├── data/
│   ├── json/                  # Single source of truth + split JSON tables
│   ├── csv/                   # UTF-8 BOM Excel-ready CSVs
│   ├── sql/                   # MySQL, PostgreSQL, SQLite 3 dumps
│   ├── geojson/               # Simplified + detailed polygons, lazy w01..w69, post offices
│   ├── carriers/              # Carrier mappings & 69↔58/48 bridge data
│   └── metadata/              # joradp_legal_audit_2026.json & historical ledgers
├── docs/
│   ├── index.html             # Dual-map interactive explorer (SVG + Leaflet)
│   ├── js/fuzzy-search.js     # Zero-backend FR/AR fuzzy search engine
│   └── audits/                # Archived historical DIFF_*.md & hotfix notes
├── examples/                  # JS, Python, PHP & SQL usage samples
├── scripts/
│   ├── build_exports.py       # Export split JSON, CSV, SQL & GeoJSON
│   ├── build_api.py           # Rebuild Static REST API v1
│   ├── split_geojson.py       # Per-wilaya lazy GeoJSON splitter
│   ├── validate.py            # Existing recursive/FK/GeoJSON validator
│   ├── audit_joradp_invariants.py  # JORADP 2026 & ID-persistence gate
│   ├── cleanup_repo_hygiene.py     # Root cleanup & EOL hygiene
│   ├── sync_version_metadata.py    # Version parity updater (--check / --apply)
│   ├── build_release_bundle.py     # Clean release ZIP + SHA256SUMS.txt
│   └── run_all_checks.py           # Unified CI/local orchestrator
├── VERSION                    # Canonical release version (2.3.1)
├── DATA_SOURCES.md            # Legal references & MIT / ODbL-1.0 attribution
├── CHANGELOG.md
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
└── LICENSE                    # MIT License
```

## Licensing & Attribution

* **Code, scripts, adapters, examples & docs:** [MIT License](LICENSE).
* **Geographic coordinates, GeoJSON boundaries & postal records:** **GeoAlgeria / data-dz.com** and **OpenStreetMap contributors** (**ODbL-1.0**), alongside **JORADP**, **ONS**, **Algérie Poste**, and **ARPCE** — see [`DATA_SOURCES.md`](DATA_SOURCES.md).
