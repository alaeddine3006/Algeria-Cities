# Changelog

All notable changes to this dataset and repository are documented here.

## [2.0.0] - 2026-12-19

### Changed & Fixed
- Normalized dataset into 3 relational entities: `wilayas` (69), `dairas` (548), and `communes` (1,541).
- Reassigned 11 communes of **Touggourt** from `wilaya_code: 30` (Ouargla) to `id_wilaya: 55` (Touggourt).
- Reassigned **El Hamel** (`id: 905`) and **Oulteme** (`id: 906`) under the **Bousaada** daïra (`id_daira: 541`) in **Wilaya 68 — Boussaâda**, eliminating the duplicate `Bousaada` daïra under M'Sila (28).
- Mapped SQL coordinate columns from `lat`/`long` to `latitude`/`longitude` to avoid reserved-keyword conflicts with `LONG`.

### Added
- Split JSON tables (`wilayas.json`, `dairas.json`, `communes.json`).
- Excel-friendly CSV exports (`UTF-8 BOM`) for clean Arabic rendering.
- Multi-engine SQL dumps: **MySQL/MariaDB**, **PostgreSQL**, and **SQLite 3**.
- Reproducible generator (`scripts/build_exports.py`) and CI validator (`scripts/validate.py`).
- GitHub Actions workflow (`.github/workflows/validate-data.yml`), issue forms, and PR template.
- Interactive bilingual (FR/AR) cascading dropdown demo (`examples/javascript/cascading-select.html`).
- Usage examples in Node.js, Python, and SQL.

## [1.0.0] - Initial Release
- Initial normalized JSON conversion of Algeria's 69 wilayas, 549 dairas, and 1,541 communes.
