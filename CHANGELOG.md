# Changelog

All notable changes to this dataset and repository are documented here.

## [2.3.0] - 2026-12-29

### Added
- **Interactive Dual-Map Web Portal (`docs/`)**: Redesigned Dark Slate / Light / RTL Arabic portal combining the instant 69-wilaya SVG vector map (hover tooltips, 1984/2019/2026 wave filters, choropleth modes) with a 1-click Leaflet + OpenStreetMap GIS explorer (`wilayas-69.geojson`, lazy-loaded per-wilaya `communes/w01..w69.geojson`, and clustered 3,907 Algérie Poste offices).
- **Client-Side Fuzzy Search Engine (`docs/js/fuzzy-search.js`)**: Instant zero-backend search across all 6,068 entities (69 wilayas, 551 daïras, 1,541 communes, 3,907 post offices) with FR/AR normalization, Algerian aliases, postal-code exact matching, and bounded Levenshtein typo tolerance.
- **Static API v1 Extensions (`api/v1/`)**: Added `search-index.json` (unified 6,068-entity index), `postal-codes/index.json` (flat 5-digit lookup), `wilayas/lineage.json` (`69 ↔ 58 ↔ 48`), `meta.json`, and updated `index.json` & `api/openapi.yaml` to `v2.3.0`.
- **Lazy GeoJSON Pipeline (`scripts/split_geojson.py`)**: Generated optimized `data/geojson/wilayas-69.geojson`, 69 per-wilaya files `data/geojson/communes/w01.geojson`…`w69.geojson`, and `data/geojson/manifest.json`.
- **Sync & Audit Tooling**: Added `scripts/fix_principal_postal_codes.py`, `scripts/sync_docs_data.py`, and `audit_reports/04_principal_postal_codes_v230.csv`.

### Fixed
- **Principal Postal Codes Audit (26 communes)**: Corrected 26 communes where an outlying secondary post office had been flagged `is_principal = true` instead of the chef-lieu office — including **Fesdis** (`05077 → 05078`), **Timekten** (`01041 → 01043`), **Kasdir** (`45007 → 45024`), **Ras El Miaad** (`51062 → 51072`), **El Mehara** (`32024 → 32026`), and 21 others.
- **GitHub Pages Reliability**: Replaced restricted Carto basemaps (`API KEY REQUIRED`) with OpenStreetMap tiles, added `docs/.nojekyll`, served local explorer datasets from `docs/data/`, and routed heavy GeoJSON commune boundaries through jsDelivr CDN (`@main`) to achieve zero `404` console errors.
- **Full FR / AR (RTL) Localization**: Translated all controls, tabs, table headers, legends, and dynamic tooltips in `docs/index.html`.

## [2.2.0] - 2026-12-24

### Added
- **High-Resolution Administrative Boundaries GeoJSON Suite (`data/geojson/`):**
  - `wilayas-59-69-new-2026-detailed.geojson` (**NEW**, 11 features, 5,373 vertices, 92.3 KB): High-resolution boundaries of the 11 new 2026 wilayas extracted directly from `wilayas-69-boundaries-detailed.geojson`, guaranteeing exact pixel-level alignment (`IoU = 1.000000`, `SymDiff = 0.0000%`) with `communes-new-wilayas-59-69.geojson` at high zoom.
  - `wilayas-69-boundaries-detailed.geojson` (69 features, 53,370 vertices, 906.7 KB) & `wilayas-69-boundaries.geojson` (simplified, 7,076 vertices, 140.9 KB).
  - `wilayas-59-69-new-2026.geojson` (simplified lightweight overlay, 11 features, 886 vertices, 18.5 KB).
  - `communes-1541-boundaries.geojson` (1,541 features, 205,740 vertices, 3.8 MB) & `communes-new-wilayas-59-69.geojson` (108 features, 14,804 vertices, 272.6 KB).
- **GeoJSON Boundary Validation in `scripts/validate.py`:** Automated verification of all 7 GeoJSON files (feature counts, non-null enriched wilaya metadata, 100% `code_commune` & `wilaya_code` parity with `communes.json`, and optional local Shapely topology & IoU checks).
- **Comprehensive GeoJSON Documentation in `README.md`:** Full layer catalog, high-zoom pairing recommendations, 11 new 2026 wilayas verification matrix (including Bou Saâda `68` = 23 communes), Spatial QA audit report, and ready-to-use Leaflet.js overlay example.

### Changed
- **Enriched all 4 wilaya boundary GeoJSON files** with complete, non-null properties synchronized with `data/json/wilayas.json` (`phone_code`, `postal_code_prefix`, `annee_creation`, `wilaya_code_58`, `wilaya_code_48`, `dairas_count`, `communes_count`, and `osm_relation_id`), eliminating previous `null` values on cohorts `59–69`.
- Updated API manifest (`api/v1/index.json`), `api/openapi.yaml`, `docs/index.html`, and metadata version tags to `2.2.0`.

## [2.1.0] - 2026-12-21

### Added
- **3,907 Algérie Poste Offices (`bureaux_poste`)** with unique 5-digit `code_postal`, `code_postal_ancien`, `classe`, cleaned `adresse_fr`/`adresse_ar`, GPS, and `is_principal` flag (`1,540 / 1,541` communes covered; `Larbaa 0561` confirmed `null` per Wilaya de Batna).
- **Telephone Area Codes (`indicatif_tel`)** for all **69 wilayas** (ARPCE geographic numbering zones inherited by cohorts `49–58` and `59–69`), plus `wilaya_code_58`, `wilaya_code_48`, `annee_creation`, and wilaya GPS coordinates.
- **Static REST API v1 (`api/v1/` + `api/openapi.yaml`)** — key-free JSON endpoints ready for GitHub Pages and jsDelivr CDN (`/wilayas.json`, `/wilayas/{id}.json`, `/wilayas/{id}/communes.json`, `/wilayas/{id}/postoffices.json`, `/postal-codes/by-prefix/{prefix}.json`, `/search-index.json`).
- **Interactive 69-Wilaya SVG Map & API Explorer (`docs/index.html` + `assets/algeria-69-wilayas.svg`)** with bilingual FR/AR RTL toggle and instant search.
- **Delivery Carrier & E-Commerce Bridge (`data/carriers/`)** for Yalidine, ZR Express, Maystro Delivery, Wocart, and WooCommerce (`69 ↔ 58/48` compatibility mapping + `examples/javascript/ecommerce-wocart-checkout.js`).
- **Official Metadata Ledger (`data/metadata/`)**: `wilaya_lineage.json` (with Ordonnance 21-03 for El Borma), `phone_code_provenance.json`, `name_history.json`, `dairas_audit.json`, and `DATA_SOURCES.md`.
- **GeoJSON Export (`data/geojson/bureaux_poste.geojson`)** for all 3,894 geolocated post offices.
- **PHP Example (`examples/php/usage.php`)** and GitHub Pages workflow (`.github/workflows/deploy-pages.yml`).
- **Recursive Tree Validation (`scripts/validate.py`)** walking `Wilaya → Daïra → Commune → Bureau de poste` + live SQLite FK verification + API parity check.

### Changed & Fixed
- **Replaced all commune GPS coordinates** with **`data-dz.com` (GeoAlgeria)** coordinates (**515 communes updated**), plus polygon-interior verification on 17 edge cases → **1,541 / 1,541 (100%)** strictly inside their official commune boundary, **0** duplicates.
- **Aligned daïras & circonscriptions to JORADP (`549 → 551`)**:
  - Applied **Décret présidentiel n° 26-112 (8 mars 2026)** for **Alger (16)** (`Mohammadia` → `El Harrach`, `Ain Taya` & `El Marsa` → `Rouiba`).
  - Added **Aïn Smara** daïra in **Constantine (25)** (Décret 18-302).
  - Moved **Tabelbala** from **Béchar (08)** to **Béni Abbès (52)** and **Beni-Ikhlef** to `El Ouata` (Décret 21-198).
  - Updated **Illizi (33)** to 4 daïras (`Illizi`, `In Amenas`, `Bordj Omar Driss`, `Debdeb`) and **El Meniaa (58)** to 1 daïra (Décret 21-198).
  - Renamed **Guelma (24)** `Ain Hessainia` → **Houari Boumédiène** (`هواري بومدين`).
- Updated **141 ONS `code_commune`** values to ONS 2021 while preserving primary keys `id` (`1..1541`).
- Repaired **135 UTF-8/Latin-1 mojibake addresses** across `bureaux_poste`.

## [2.0.0] - 2026-12-19
- Normalized dataset into 3 relational entities: `wilayas` (69), `dairas` (548), and `communes` (1,541) with JSON, CSV, MySQL, PostgreSQL, and SQLite exports.

## [1.0.0] - Initial Release
- Initial normalized JSON conversion of Algeria's 69 wilayas, 549 dairas, and 1,541 communes.
