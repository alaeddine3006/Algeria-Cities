# Algeria-Cities v2.3.0 — Explorateur Dual SVG+GIS, Recherche Floue & Audit Codes Postaux

> **Dataset officiel 3NF d'Algérie (MIT License)** : **69 wilayas** (Loi 84-09, Loi 19-12, Loi 26-06 / Décret 26-206) · **551 daïras/circonscriptions** · **1 541 communes** · **3 907 bureaux Algérie Poste**.

## Nouveautés majeures

### 1. Nouveau portail web interactif (`docs/`)
* **Carte duale synchronisée** : vue **SVG vectorielle instantanée** (style Dark Slate v2.2.0 avec filtres par vague `1984 / 2019 / 2026`, infobulles au survol et mode choroplèthe) + bascule en 1 clic vers la **carte GIS Leaflet + OpenStreetMap** (zéro clé API) avec limites communales chargées à la demande (`communes/w01..w69.geojson`) et clustering des **3 907 bureaux Algérie Poste**.
* **Recherche floue globale (6 068 entités)** : recherche instantanée côté client sur les wilayas, daïras, communes et codes postaux, avec normalisation FR/AR (`أ/إ/آ→ا`, `ة→ه`, `ى→ي`, accents, élisions), alias algériens (`dzayer`, `bba`, `sba`, `bgayet`, `boussaada`) et tolérance aux fautes de frappe.
* **Inspecteur à 4 onglets** : `Communes`, `Bureaux Poste`, `Daïras` et `API REST & Code` (`JS Fetch`, `cURL`, `Python`, `PHP` + testeur d'API en direct).
* **Support complet Français (LTR) / العربية (RTL)** et mode Clair / Sombre.

### 2. Audit & correction de 26 codes postaux principaux (`is_principal`)
Correction de 26 communes dont le code postal principal pointait vers un bureau secondaire/villageois au lieu du bureau chef-lieu — notamment :
* **Fesdis (W05 Batna)** : `05077` → **`05078`** (*Hamou Dambri — Commune Fesdis*)
* **Timekten (W01 Adrar)** : `01041` (97,3 km) → **`01043`** (*Timoktene — APC Timokten*)
* **Ras El Miaad (W51 Ouled Djellal)** : `51062` (62,7 km) → **`51072`** (*Ras El Miaad*)
* **Kasdir (W45 Naâma)** : `45007` (39,7 km) → **`45024`** (*El Kesdir Centre Ville*)
* **El Mehara (W69 El Abiodh Sidi Cheikh)** : `32024` (13,9 km) → **`32026`** (*El Mhara*)
* Rapport complet traçable : `audit_reports/04_principal_postal_codes_v230.csv`.

### 3. API Statique v1 & couches GeoJSON paresseuses
* Nouveaux endpoints CDN : `api/v1/search-index.json`, `api/v1/postal-codes/index.json`, `api/v1/wilayas/lineage.json` (`69 ↔ 58 ↔ 48`), `api/v1/meta.json` et `api/openapi.yaml` mis à jour en `v2.3.0`.
* Découpage GeoJSON optimisé : `data/geojson/wilayas-69.geojson`, `data/geojson/communes/w01.geojson`…`w69.geojson` et `data/geojson/manifest.json`.
* Zéro erreur `404` sur GitHub Pages (`docs/.nojekyll`, données explorateur servies en local depuis `docs/data/`, GeoJSON lourds via jsDelivr CDN).

---

## Liens rapides
* **Explorateur interactif** : https://alaeddine3006.github.io/Algeria-Cities/
* **API Statique v1 (jsDelivr CDN)** : `https://cdn.jsdelivr.net/gh/alaeddine3006/Algeria-Cities@main/api/v1/index.json`
* **Documentation Wiki** : https://github.com/alaeddine3006/Algeria-Cities/wiki
