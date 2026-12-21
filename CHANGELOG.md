# Changelog

All notable changes to this dataset and repository are documented here.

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
