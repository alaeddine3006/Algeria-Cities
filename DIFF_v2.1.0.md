# Algeria-Cities v2.1.0 — Official Release Diff (v2.0.0 → v2.1.0)

## 1. Administrative Hierarchy Alignment (JORADP — 549 → 551 Daïras/Circonscriptions)

| Wilaya | Change | Legal Reference |
| :--- | :--- | :--- |
| **Béchar (08) → Béni Abbès (52)** | Moved daïra & commune **Tabelbala** (`5206`) from Béchar (`08`) to Béni Abbès (`52`); moved **Beni-Ikhlef** (`5204`) from `Kerzaz` to `El Ouata`. | Loi n° 19-12 & Décret exécutif n° 21-198 (JORA n° 38/2021) |
| **Illizi (33)** | Upgraded from 2 to **4 daïras**: `Illizi`, `In Amenas`, `Bordj Omar Driss` (`#551`), `Debdeb` (`#552`). | Décret exécutif n° 21-198 (JORA n° 38/2021) |
| **El Meniaa (58)** | Unified under 1 daïra **El Meniaa** (`El Meniaa`, `Hassi Gara`, `Hassi Fehal`); removed residual `Mansourah` (`#512`). | Décret exécutif n° 21-198 (JORA n° 38/2021) |
| **Constantine (25)** | Added daïra **Aïn Smara** (`عين سمارة`, `#550`), detached from `El Khroub` (7 daïras total). | Décret exécutif n° 18-302 du 4 déc. 2018 (JORA n° 72/2018) |
| **Alger (16)** | Applied **Décret présidentiel n° 26-112 du 8 mars 2026**: `Mohammadia` → `El Harrach` (5), `Ain Taya` & `El Marsa` → `Rouiba` (5), `Dar El Beida` (4). Tagged all 13 entities as `type: "circonscription"`. | Décret présidentiel n° 26-112 (JORA n° 19/2026) |
| **Guelma (24)** | Renamed daïra `Ain Hessainia` → **Houari Boumédiène** (`هواري بومدين`), preserving verified 10-daïra / 34-commune structure. | Décret exécutif n° 91-306 (p. 1307) & `wilaya-guelma.dz` |
| **Béjaïa (06)** | Verified `Beni Maouche` (`Benimaouche`), `Tazmalt` (`Tazmalt`, `Beni-Mallikeche`, `Boudjellil`), `Timezrit` (`Timezrit`). | Décret exécutif n° 91-306 (pp. 1296–1297) |
| **Ouargla (30) / Touggourt (55)** | Documented **Ordonnance n° 21-03 du 25 mars 2021** legally maintaining `El Borma (3021)` in Ouargla (`30`) and fixing Touggourt (`55`) at 13 communes. | Ordonnance n° 21-03 (JORA n° 22/2021) |
| **ONS `code_commune`** | Aligned **141 communes** to the official ONS 2021 geographic register while preserving `id` (`1..1541`) for backward compatibility. | ONS Code Géographique National 2021 |

## 2. Full GPS Coordinate Replacement (`data-dz` / GeoAlgeria + Polygon Verification)

- Replaced legacy commune coordinates with **`data-dz.com` (GeoAlgeria)** coordinates (**515 communes updated** vs v2.0).
- Verified every single coordinate via `Shapely` Point-in-Polygon against official `data-dz` commune boundaries: **1,541 / 1,541 (100%)** now sit strictly inside their official commune polygon, with **0 exact duplicates**.
- Added official wilaya-level `lat` / `long` coordinates to all 69 wilayas.

### Top 30 Largest Coordinate Fixes (v2.0 → v2.1)

| ID | Wilaya | Commune | Old v2.0 `(lat, long)` | New v2.1 `(lat, long)` | Shift | Source |
| :---: | :---: | :--- | :--- | :--- | :---: | :--- |
| #1007 | W32 | Sidi Slimane | `33.833333, 0.554708` | `33.832116, 1.731609` | **108.70 km** | `data-dz` |
| #15 | W01 | Akabli | `26.708280, 0.283300` | `26.713392, 1.369196` | **107.86 km** | `data-dz` |
| #1149 | W39 | Ben Guecha | `33.355153, 7.151700` | `34.205717, 7.616508` | **103.88 km** | `data-dz` |
| #1492 | W68 | Ouled Sidi Brahim | `36.200000, 4.174722` | `35.299244, 4.169617` | **100.16 km** | `data-dz` |
| #906 | W68 | Oulteme | `35.035082, 5.336022` | `35.118646, 4.374357` | **88.00 km** | `data-dz` |
| #1 | W01 | Timekten | `27.748510, 1.184506` | `27.021666, 1.015000` | **82.54 km** | `data-dz` |
| #583 | W18 | Boudria Beniyadjis | `36.599166, 4.973900` | `36.599535, 5.807134` | **74.38 km** | `data-dz` |
| #1415 | W52 | Kerzaz | `29.881680, -0.888902` | `29.450000, -1.416667` | **70.03 km** | `data-dz` |
| #313 | W12 | Bir Dheheb | `34.908056, 7.938333` | `35.524577, 7.939505` | **68.55 km** | `data-dz` |
| #842 | W67 | El Ouinet | `35.334400, 3.035556` | `35.893293, 3.035866` | **62.15 km** | `data-dz` |
| #1419 | W53 | Ain Ghar | `27.200000, 2.511111` | `27.101832, 1.906526` | **60.81 km** | `data-dz` |
| #864 | W27 | Mazagran | `35.901944, 0.726944` | `35.896479, 0.072953` | **58.91 km** | `data-dz` |
| #207 | W07 | Meziraa | `34.695300, 5.666700` | `34.721670, 6.292780` | **57.30 km** | `data-dz` |
| #1441 | W57 | M'rara | `33.476667, 6.272500` | `33.476232, 5.660677` | **56.75 km** | `data-dz` |
| #1151 | W39 | Taghzout | `32.966667, 6.797800` | `33.475477, 6.799851` | **56.58 km** | `data-dz` |
| #3 | W01 | Ouled Ahmed Timmi | `27.851111, 0.286300` | `27.851041, -0.281279` | **55.80 km** | `data-dz` |
| #1482 | W65 | Bouira Lahdab | `35.243889, 3.750000` | `35.243751, 3.143974` | **55.03 km** | `data-dz` |
| #805 | W25 | Ben Badis | `36.806388, 6.831951` | `36.317300, 6.831950` | **54.38 km** | `data-dz` |
| #1180 | W40 | M'sara | `35.321667, 7.143333` | `35.239433, 6.572628` | **52.60 km** | `data-dz` |
| #1470 | W64 | Bougara | `35.553333, 2.545000` | `35.553353, 1.967282` | **52.26 km** | `data-dz` |
| #534 | W16 | El Harrach | `36.716400, 3.715000` | `36.720797, 3.137389` | **51.49 km** | `data-dz` |
| #11 | W01 | Tamest | `27.416666, 0.266700` | `27.423742, -0.245796` | **50.59 km** | `data-dz` |
| #593 | W19 | Ait-Tizi | `36.124700, 5.296700` | `36.558476, 5.128299` | **50.54 km** | `data-dz` |
| #1147 | W39 | Robbah | `33.281111, 6.416671` | `33.289434, 6.904013` | **45.31 km** | `data-dz` |
| #823 | W26 | Ouled Deid | `36.112778, 3.516700` | `36.112135, 3.014279` | **45.13 km** | `data-dz` |
| #560 | W18 | Erraguene Souissi | `36.586111, 5.092008` | `36.586160, 5.580650` | **43.63 km** | `data-dz` |
| #821 | W26 | Sidi Rabie | `36.147660, 3.750000` | `36.275357, 3.306938` | **42.21 km** | `data-dz` |
| #1171 | W40 | Taouzianat | `35.511111, 6.355152` | `35.510760, 6.808711` | **41.05 km** | `data-dz` |
| #1262 | W43 | Chelghoum Laid | `36.162982, 6.616667` | `36.160563, 6.167329` | **40.34 km** | `data-dz` |
| #1263 | W43 | Yahia Beniguecha | `36.235278, 5.592778` | `36.390717, 5.994009` | **39.89 km** | `data-dz` |

### 17 Boundary-Snapped Communes (where raw point fell outside its own `data-dz` polygon)

| ID | Wilaya | Commune | Raw `data-dz` point | Verified Interior Point | Method |
| :---: | :---: | :--- | :--- | :--- | :--- |
| #119 | W05 | Tigharghar | `35.160278, 6.034700` | `35.078000, 5.980003` | `data-dz-polygon-interior` |
| #132 | W05 | El Hassi | `35.722778, 5.906111` | `35.781150, 5.950156` | `data-dz-polygon-interior` |
| #144 | W05 | Beni Foudhala El Hakania | `35.352500, 5.866700` | `35.378159, 6.060750` | `osm-verified-inside-polygon` |
| #171 | W06 | Boukhelifa | `36.583100, 4.966700` | `36.638100, 5.074646` | `data-dz-polygon-interior` |
| #176 | W06 | Ait-Smail | `36.733300, 4.850000` | `36.553646, 5.229730` | `osm-verified-inside-polygon` |
| #493 | W16 | Bir Touta | `36.628150, 2.998890` | `36.644150, 3.026986` | `data-dz-polygon-interior` |
| #578 | W18 | Khiri Oued Adjoul | `36.810000, 6.140000` | `36.858100, 6.157174` | `data-dz-polygon-interior` |
| #615 | W19 | Draa-Kebila | `36.462900, 4.995510` | `36.422150, 4.997959` | `data-dz-polygon-interior` |
| #684 | W21 | Beni Zid | `36.808056, 6.505600` | `36.912700, 6.476054` | `data-dz-polygon-interior` |
| #782 | W24 | Djeballah Khemissi | `36.566700, 7.633333` | `36.499108, 7.557004` | `osm-verified-inside-polygon` |
| #923 | W28 | Souamaa | `35.654600, 4.668889` | `35.490800, 4.774537` | `data-dz-polygon-interior` |
| #945 | W29 | Gharrous | `35.195833, 0.400833` | `35.143850, 0.468111` | `data-dz-polygon-interior` |
| #952 | W29 | El Menaouer | `35.394444, 0.371392` | `35.527500, 0.434510` | `data-dz-polygon-interior` |
| #1133 | W38 | Tamellahet | `35.711111, 1.631944` | `35.799650, 1.605823` | `data-dz-polygon-interior` |
| #1207 | W41 | Zouabi | `36.195556, 7.441111` | `36.122168, 7.398394` | `osm-verified-inside-polygon` |
| #1392 | W49 | Tinerkouk | `29.000000, 0.156700` | `30.461939, 1.361200` | `osm-verified-inside-polygon` |
| #1464 | W60 | Azil Abdelkader | `35.366700, 5.183300` | `35.323682, 5.014983` | `osm-verified-inside-polygon` |

## 3. Postal Network (3,907 Bureaux de Poste) & Telephone Area Codes (69 Wilayas)

- Populated **`bureaux_poste`** with **3,907** verified Algérie Poste / BaridiMap establishments (`1,540 / 1,541` communes covered; only `Larbaa 0561` in Batna is `null`, confirmed `00` post offices on `wilaya-batna.gov.dz`).
- Repaired **135 UTF-8/Latin-1 mojibake addresses** (`Ã©` → `é`, `Â°` → `°`, `Ã¢Â€Â™` → `'`) and sanitized 1 quoted Arabic name (`ميلة م ر`).
- Added **`indicatif_tel`** (`CHAR(3)`) to all **69 wilayas** per ARPCE's National Numbering Plan (wilayas `49–58` and `59–69` inherit their parent wilaya's geographic numbering zone).

## 4. Developer Ecosystem Additions

- **Static REST API v1 (`api/v1/` + `api/openapi.yaml`)**: key-free JSON endpoints ready for GitHub Pages and jsDelivr CDN.
- **Interactive 69-Wilaya SVG Map (`assets/algeria-69-wilayas.svg` + `docs/index.html`)**: real geographic boundaries, FR/AR RTL toggle, search, and API snippet generator.
- **Carrier & E-Commerce Compatibility (`data/carriers/` + `examples/javascript/ecommerce-wocart-checkout.js`)**: Yalidine, ZR Express, Maystro templates + `69 ↔ 58/48` compatibility bridge for checkouts (Wocart, WooCommerce).
- **Recursive Validation (`scripts/validate.py`)**: walks `Wilaya → Daïra → Commune → Bureau de poste`, verifies live SQLite FK execution, encoding hygiene, and API parity.
