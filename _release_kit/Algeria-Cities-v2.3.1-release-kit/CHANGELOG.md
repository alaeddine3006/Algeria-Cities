# Changelog

All notable changes to `Algeria-Cities` are documented here. This project follows [Semantic Versioning](https://semver.org/).

## [2.3.1] - 2026-12-31

### Added
* **Machine-readable JORADP Legal Audit (`data/metadata/joradp_legal_audit_2026.json`):** Encodes all active decrees (`84-09` through `26-253`), the `485 + 26 + 40 = 551` cohort breakdown, refutations of `553`/`548`/`550`/`547`, excluded decrees (`26-282`, `26-370`, `26-371`), and structural invariants (`W16`, `W25`, `W33`, `W47`, `W58`, `W63`, `W64`, `W68`).
* **Automated JORADP & Persistence Gate (`scripts/audit_joradp_invariants.py`):** Blocks release if `W47 Ghardaïa` is missing `Mansoura`, if `W58 El Meniaâ` retains any residual extra daïra, if `Debdeb` loses ID `#552`, if Arabic tatweel (`ـ`) leaks back in, or if primary keys duplicate.
* **Repository Hygiene & Release Automation:** Added `scripts/cleanup_repo_hygiene.py` (archives `README_HOTFIX.md` and `DIFF_*.md` into `docs/audits/`), `scripts/sync_version_metadata.py`, `scripts/build_release_bundle.py` (produces clean ZIP + `SHA256SUMS.txt`), `scripts/run_all_checks.py`, `.gitattributes`, `VERSION`, and `.github/workflows/release.yml`.
* **Reusable Carrier Bridge Adapters:** Added zero-dependency ES module `adapters/js/algeria-carrier-bridge.mjs` and PHP 8.1+ class `adapters/php/AlgeriaCarrierBridge.php` supporting FR/AR normalization, `aliases`, `is_principal` postal lookup, and `69 ↔ 58 ↔ 48` lineage fallback (Yalidine, ZR Express, Maystro Delivery, Noest, WooCommerce).

### Changed
* **Documentation Overhaul (`README.md`, `DATA_SOURCES.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`):** Fixed the `v2.2.0` copy-paste section that remained inside `README.md`'s `v2.3.0` block, cited Decree `18-303` (Debdeb) and `26-206` / `26-253` consistently, and documented the `551` statutory total vs. circulating web figures.
* **Hardened CI/CD & GitHub Templates:** Updated `.github/workflows/validate-data.yml`, `deploy-pages.yml`, `ISSUE_TEMPLATE/data-correction.yml`, `feature-request.md`, and `PULL_REQUEST_TEMPLATE.md`.

### Preserved
* All existing primary keys (`wilayas` 1..69, `dairas` 551 rows with intentional `#512` gap preserving `Debdeb #552`, `communes` 1..1541, `bureaux_poste` 1..3907) remain unchanged for full backward compatibility.

## [2.3.0] - 2026-12-29

### Added
* **Interactive Dual-Map Web Portal (`docs/`):** Dark Slate / Light / RTL Arabic portal combining the 69-wilaya SVG vector map with a Leaflet + OpenStreetMap GIS explorer (`wilayas-69.geojson`, lazy-loaded `communes/w01..w69.geojson`, and clustered 3,907 Algérie Poste offices).
* **Client-Side Fuzzy Search Engine (`docs/js/fuzzy-search.js`):** Zero-backend search across 6,068 entities with FR/AR normalization, aliases, exact postal-code match, and bounded Levenshtein tolerance.
* **Static API v1 Extensions (`api/v1/`):** Added `search-index.json`, `postal-codes/index.json`, `wilayas/lineage.json`, `meta.json`, and updated `index.json` and `api/openapi.yaml`.
* **Lazy GeoJSON Pipeline & Audit Tooling:** Added `scripts/split_geojson.py`, `scripts/fix_principal_postal_codes.py`, `scripts/sync_docs_data.py`, and `audit_reports/04_principal_postal_codes_v230.csv`.

### Fixed
* **Principal Postal Codes Audit (26 communes):** Corrected 26 communes where an outlying office was flagged `is_principal = true` instead of the chef-lieu office (e.g., Fesdis `05077 → 05078`, Timekten `01041 → 01043`, Kasdir `45007 → 45024`, Ras El Miaad `51062 → 51072`, El Mehara `32024 → 32026`).
* **GitHub Pages Reliability:** Replaced Carto tiles with OpenStreetMap tiles, added `docs/.nojekyll`, and routed heavy commune boundaries via jsDelivr CDN.
* **FR / AR (RTL) Localization:** Localized controls, tabs, headers, legends, and dynamic tooltips in `docs/index.html`.

## [2.2.0] - 2026-12-24

### Added
* **High-Resolution GeoJSON Administrative Boundaries Suite (`data/geojson/`):** Added `wilayas-59-69-new-2026-detailed.geojson` (11 features, 5,373 vertices, exact vertex alignment `IoU = 1.000000`), `wilayas-69-boundaries-detailed.geojson`, `wilayas-69-boundaries.geojson`, `wilayas-59-69-new-2026.geojson`, `communes-1541-boundaries.geojson`, and `communes-new-wilayas-59-69.geojson`.
* **GeoJSON Validation in `scripts/validate.py`:** Verified feature counts, non-null metadata, and `code_commune`/`wilaya_code` parity.

### Changed
* Enriched all 4 wilaya boundary GeoJSON files with complete non-null properties synchronized with `data/json/wilayas.json`.

## [2.1.0] - 2026-12-21

### Added
* **3,907 Algérie Poste Offices (`bureaux_poste`)** (`1,540 / 1,541` communes covered; `Larbaa 0561` null per Wilaya de Batna).
* **ARPCE Telephone Area Codes (`indicatif_tel`)** across all 69 wilayas plus `wilaya_code_58`, `wilaya_code_48`, `annee_creation`, and wilaya GPS.
* **Static REST API v1**, **OpenAPI 3.0.3 spec**, **SVG 69-wilaya map**, **carrier bridge**, **metadata ledgers**, `bureaux_poste.geojson`, PHP example, and GitHub Pages workflow.

### Changed & Fixed
* Replaced 515 commune GPS points with polygon-verified coordinates (`data-dz.com` / GeoAlgeria), including 17 boundary-snapped edge cases.
* Aligned daïras & circonscriptions to JORADP (`549 → 551`): `26-112` (Alger), `18-302` (Aïn Smara, Illizi), `21-198` (Tabelbala → `W52`, `W58` unified), `24` (Houari Boumédiène).
* Aligned 141 ONS `code_commune` values to ONS 2021 and repaired 135 mojibake addresses in `bureaux_poste`.

## [2.0.0] - 2026-12-19
* Normalized into 3 relational entities: 69 wilayas, 548 daïras, 1,541 communes with JSON, CSV, MySQL, PostgreSQL, and SQLite exports.

## [1.0.0] - Initial Release
* Initial normalized JSON conversion (69 wilayas, 549 daïras, 1,541 communes).
