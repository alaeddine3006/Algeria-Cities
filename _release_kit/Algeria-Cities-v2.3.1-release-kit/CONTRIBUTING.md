# Contributing to Algeria-Cities

Thank you for helping keep this dataset legally aligned, clean, and reliable for developers across Algeria!

## Design Principles (Mandatory)

1. **Persistent Primary Keys (No ID Churn):** Never renumber existing `id` values in `wilayas`, `dairas`, `communes`, or `bureaux_poste`. Historical gaps (such as `daira #512`, preserving `Debdeb #552`) are intentional to protect downstream foreign keys.
2. **JORADP-First Administrative Authority:** Every wilaya, daïra, or circonscription modification must cite an official JORADP law or decree. Electoral seat decrees (e.g., `26-282`) and judicial competence decrees (e.g., `26-370`, `26-371`) are **out of scope**.
3. **Single Source of Truth:** Edit the master dataset (`data/json/algeria_wilayas_dairas_communes.json`), never only generated exports.
4. **Search & Carrier Normalization:** Prefer `aliases` and `is_principal` flags instead of duplicating administrative rows or breaking canonical JORADP names.

## Ways to Contribute

1. **Fix administrative data:** FR/AR official orthography (zero tatweel `ـ`), GPS corrections verified inside official polygons, legacy `code_commune` updates, or principal post office (`is_principal`) corrections.
2. **Improve integrations:** Extend `adapters/js/` or `adapters/php/` carrier bridges (Yalidine, ZR Express, Maystro Delivery, Noest, WooCommerce) or add Laravel/Django/React/Flutter examples.
3. **Report discrepancies:** Open an issue using [Data Correction](.github/ISSUE_TEMPLATE/data-correction.yml) with the exact entity `id`, current value, expected value, and official reference.

## Local Workflow Before Opening a PR

```bash
# 1. Regenerate exports & static REST API from master JSON
python scripts/build_exports.py
python scripts/build_api.py

# 2. Run the complete quality gate (schema + SQLite FK + GeoJSON + JORADP invariants + version parity)
python scripts/run_all_checks.py
```

### Pull Request Checklist

* [ ] Edited `data/json/algeria_wilayas_dairas_communes.json` (not only derived CSV/SQL/API outputs)
* [ ] Preserved all existing primary keys (`id`) including `Debdeb #552`
* [ ] Verified `W47 Ghardaïa` (8 daïras incl. `Mansoura`) and `W58 El Meniaâ` (1 daïra)
* [ ] Ran `python scripts/build_exports.py` and `python scripts/build_api.py`
* [ ] Confirmed `python scripts/run_all_checks.py` exits with `[OK]`
* [ ] Used a clear Conventional Commit title (e.g., `fix(data): align principal postal code for ...`)
