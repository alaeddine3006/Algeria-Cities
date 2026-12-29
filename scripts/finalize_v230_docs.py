#!/usr/bin/env python3
"""
Met à jour proprement CHANGELOG.md (sans écraser l'historique v2.0–v2.2)
et les badges/versions de README.md pour clôturer la release v2.3.0.
Idempotent : peut être exécuté plusieurs fois sans dupliquer les sections.
"""

import re
from pathlib import Path

CHANGELOG_SECTION = """## [2.3.0] - 2026-12-29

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
"""


def update_changelog(path: Path) -> None:
    if not path.is_file():
        print(f"[SKIP] {path} introuvable.")
        return
    txt = path.read_text(encoding="utf-8")
    if "## [2.3.0]" in txt:
        print("[OK] CHANGELOG.md contient déjà la section [2.3.0].")
        return

    # Insérer juste après ## [Unreleased] s'il existe, sinon avant ## [2.2.0]
    m_unrel = re.search(r"(^## \[Unreleased\][^\n]*\n(?:.*?\n)?)(?=^## \[)", txt, re.M | re.S)
    if m_unrel:
        insert_pos = m_unrel.end()
        new_txt = txt[:insert_pos].rstrip() + "\n\n" + CHANGELOG_SECTION.strip() + "\n\n" + txt[insert_pos:].lstrip()
    else:
        m_prev = re.search(r"^## \[2\.2\.0\]", txt, re.M)
        if m_prev:
            new_txt = txt[:m_prev.start()] + CHANGELOG_SECTION.strip() + "\n\n" + txt[m_prev.start():]
        else:
            new_txt = CHANGELOG_SECTION.strip() + "\n\n" + txt

    path.write_text(new_txt, encoding="utf-8")
    print("[OK] CHANGELOG.md mis à jour avec la section [2.3.0] - 2026-12-29.")


def update_readme(path: Path) -> None:
    if not path.is_file():
        print(f"[SKIP] {path} introuvable.")
        return
    txt = path.read_text(encoding="utf-8")
    updated = txt.replace("v2.2.0", "v2.3.0").replace("2.2.0", "2.3.0")
    if updated == txt:
        print("[OK] README.md est déjà aligné sur v2.3.0.")
        return
    path.write_text(updated, encoding="utf-8")
    print("[OK] README.md mis à jour vers v2.3.0.")


def main() -> None:
    update_changelog(Path("CHANGELOG.md"))
    update_readme(Path("README.md"))


if __name__ == "__main__":
    main()
