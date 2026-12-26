# Data Sources, Legal Basis & Licensing Attribution

Algeria-Cities is an open-source developer repository that combines official Algerian legal texts with open geographic datasets.

## 1. Official Legal & Institutional References
- **Administrative Divisions (69 Wilayas, 551 Daïras/Circonscriptions, 1,541 Communes):**
  - Loi n° 84-09 du 4 février 1984 (JORA n° 6/1984)
  - Décret exécutif n° 91-306 du 24 août 1991 (JORA n° 41/1991) & Décret exécutif n° 92-66 du 12 février 1992 (JORA n° 13/1992)
  - Ordonnance n° 97-14 du 31 mai 1997 (JORA n° 38/1997)
  - Décret exécutif n° 18-302 du 4 décembre 2018 (JORA n° 72/2018)
  - Loi n° 19-12 du 11 décembre 2019 (JORA n° 78/2019), Ordonnance n° 21-03 du 25 mars 2021 (JORA n° 22/2021), Décret exécutif n° 21-198 du 11 mai 2021 (JORA n° 38/2021)
  - Décret présidentiel n° 26-112 du 8 mars 2026 (JORA n° 19/2026 — circonscriptions d'Alger)
  - Loi n° 26-06 du 4 avril 2026 (JORA n° 25/2026), Décret présidentiel n° 26-206 du 25 mai 2026 (JORA n° 40/2026), Décret exécutif n° 26-253 du 15 juillet 2026 (JORA n° 52/2026)
- **Geographic Codes:** Office National des Statistiques ([ons.dz](https://www.ons.dz)) — Code Géographique National 2021.
- **Postal Codes & Post Offices:** Algérie Poste / BaridiMap ([poste.dz](https://www.poste.dz)) & Direction de la Poste de Batna (`wilaya-batna.gov.dz`).
- **Telephone Area Codes:** ARPCE — Plan National de Numérotation ([arpce.dz](https://www.arpce.dz)).

## 2. Open Data Attribution & Dual Licensing Note
- **Repository Code, Scripts, Examples, SVG Explorer & Documentation:** Released under the **MIT License** (`LICENSE`).
- **Geographic Coordinates, Boundaries & Enriched Postal Records:** Aligned with **GeoAlgeria / data-dz.com** (`divisions-administratives`, Yasser's studio) and **OpenStreetMap** contributors, published under the **Open Database License (ODbL-1.0)** (`https://opendatacommons.org/licenses/odbl/1-0/`).
  - If you redistribute or derive databases using the geographic coordinates, SVG boundaries, or post office locations, please preserve attribution to **GeoAlgeria (`data-dz.com`)**, **OpenStreetMap contributors**, and **Algeria-Cities (`alaeddine3006`)** in compliance with ODbL-1.0.

## 3. GeoJSON Administrative Boundaries Provenance (v2.2.0)
- **National & New 2026 Wilaya Boundaries (`data/geojson/wilayas-*.geojson`, `communes-*.geojson`):** Derived from **OpenStreetMap** administrative boundary relations (ODbL-1.0) and **GeoAlgeria / data-dz.com**, validated topologically with Shapely:
  - `Unary Union(communes) == detailed wilaya boundary` (`IoU = 1.000000`, `SymDiff = 0.0000%` across all 69 wilayas).
  - `wilayas-59-69-new-2026-detailed.geojson` provides exact vertex-for-vertex alignment with `communes-new-wilayas-59-69.geojson` at high zoom.
  - `1,541 / 1,541` commune GPS points and `3,890 / 3,894` geolocated Algérie Poste offices verified inside their respective wilaya polygons.
