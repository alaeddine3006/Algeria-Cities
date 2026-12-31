# Data Sources, Legal Basis & Licensing Attribution

`Algeria-Cities` combines official Algerian legislative and regulatory texts with open geographic and postal datasets. No electoral seat counts (`26-282`) or judicial jurisdiction maps (`26-370`, `26-371`) are mixed into the administrative tables.

## 1. Official Legal & Institutional References (In Force — December 2026)

**Official national counts:** **69 Wilayas** · **551 Daïras & Circonscriptions** (`485` in `01–48` + `26` in `49–58` + `40` in `59–69`) · **1,541 Communes** · **3,907 Algérie Poste offices** (`1,540 / 1,541` communes covered; `Larbaa 0561` confirmed null).

| Year | Official Reference | JORA Issue | Administrative Impact |
| :--- | :--- | :--- | :--- |
| 1984 | Loi n° 84-09 (4 fév. 1984) | n° 6/1984 | Foundational territorial division law (as amended). |
| 1991 | Décret exécutif n° 91-306 (24 août 1991) | n° 41/1991 | Core register of communes animated by each chef de daïra. |
| 1992 | Décret exécutif n° 92-66 (12 fév. 1992) | n° 13/1992 | Amendment to Decree `91-306`. |
| 1997 | Ordonnance n° 97-14 (31 mai 1997) | n° 38/1997 | Special territorial organization of Wilaya d'Alger. |
| 2015 | Décret présidentiel n° 15-140 (27 mai 2015) | 2015 | Creation of *circonscriptions administratives* (walis délégués); never double-counted above underlying daïras. |
| 2018 | Décret exécutif n° 18-302 (4 déc. 2018) | n° 72/2018 | Added **Aïn Smara** (`W25` Constantine: 6 → 7); established **Bordj Omar Driss** and **Debdeb** as daïras in `W33` Illizi. |
| 2018 | Décret présidentiel n° 18-303 (5 déc. 2018) | n° 72/2018 | Elevated **Debdeb** (`W33`) to *circonscription administrative* (1 daïra, 1 commune — counted **once**). |
| 2019 | Loi n° 19-12 (11 déc. 2019) | n° 78/2019 | Created 10 southern wilayas (`49–58`). Art. 51 confirms **Mansoura** belongs to **W47 Ghardaïa** (10 communes). |
| 2021 | Ordonnance n° 21-03 (25 mars 2021) | n° 22/2021 | Retained **El Borma** (`3021`) in `W30` Ouargla and fixed `W55` Touggourt at 13 communes. |
| 2021 | Décret exécutif n° 21-198 (11 mai 2021) | n° 38/2021 | Adapted `91-306` to `W49–W58`: `W58` **El Meniaâ** = 1 daïra (El Meniaâ, Hassi Gara, Hassi Fehal); `W47` **Ghardaïa** = **8 daïras** (incl. **Mansoura**); Tabelbala → `W52` Béni Abbès. |
| 2026 | Décret présidentiel n° 26-112 (8 mars 2026) | n° 19/2026 | Reorganized `W16` **Alger** into **13 circonscriptions administratives**; abrogated **Sidi Abdellah** (Mahelma & Rahmania → Zeralda; Mohammadia → El Harrach; Ain Taya & El Marsa → Rouiba). |
| 2026 | Loi n° 26-06 (4 avr. 2026) | n° 25/2026 | Elevated 11 *circonscriptions* into full wilayas (`59–69`). |
| 2026 | Décret présidentiel n° 26-206 (25 mai 2026) | n° 40/2026 | Official names and seats of the 11 new wilayas (`59–69`). |
| 2026 | Décret exécutif n° 26-253 (15 juil. 2026) | n° 52/2026 | Latest amendment to `91-306` in 2026. Reassigned 40 daïras to `W59–W69`; net count impact **+1** (created **El Aricha** daïra in `W63` after Sebdou remained in `W13` Tlemcen). |

### Why Other Figures Circulate Online (`553`, `548`, `550`, `547` vs. Official `551`)

| Figure | Where Found | Explanation | Status (Dec 2026) |
| :--- | :--- | :--- | :--- |
| **553** | Arabic & Spanish Wikipedia intros | Derived from the initial 1991 edition of Decree `91-306` and left un-updated (even Arabic Wikipedia's own table sums to 548). | Superseded |
| **547** | Pre-2018 stats / older blogs | Count before Decree `18-302` added Aïn Smara, Bordj Omar Driss, and Debdeb. | Superseded |
| **548** | JORA n° 75/2019, UNICEF MICS 2019 | Transitional count before full consolidation of 2018, 2021, and 2026 amendments. | Superseded |
| **550** | French Wikipedia wilaya table | Editorial sum mismatch (`W58` listed as 2 instead of 1; `W64` listed as 3 instead of 2). French Wikipedia's *Daïras d'Algérie* page itself states `551`. | Editorial error |
| **551** | JORADP consolidated (`91-306` → `26-253`), GeoAlgeria, `Algeria-Cities` | Exact active statutory count: `485 + 26 + 40 = 551`. | **Official & Active** |

### Out-of-Scope Texts Explicitly Excluded

* **Décret exécutif n° 26-282 (24 août 2026, JORA n° 61/2026):** Electoral constituencies and APC/APW seat counts — excluded.
* **Décrets exécutifs n° 26-370 & 26-371 (16 nov. 2026, JORA n° 82/2026):** Judicial jurisdiction of specialized poles and administrative tribunals — do not amend Decree `91-306`.
* **Transitional Sidi Abdellah mentions in late-2026 individual decrees:** Regulatory text `26-112` (Art. 3) governs administrative structure and fixes `W16` at 13 *circonscriptions*.

### Institutional Reference Sources

* **Geographic Codes:** Office National des Statistiques (`ons.dz`) — Code Géographique National 2021.
* **Postal Codes & Post Offices:** Algérie Poste / BaridiMap (`poste.dz`) & Direction de la Poste de Batna (`wilaya-batna.gov.dz`).
* **Telephone Area Codes:** ARPCE — Plan National de Numérotation (`arpce.dz`).

## 2. Dual Licensing & Open Data Attribution

* **Code, scripts, CI/CD, adapters, examples, SVG Explorer & docs:** [MIT License](LICENSE).
* **Geographic coordinates, GeoJSON boundaries & enriched postal records:** Aligned with **GeoAlgeria / data-dz.com** (`divisions-administratives`) and **OpenStreetMap contributors**, published under **ODbL-1.0** (`https://opendatacommons.org/licenses/odbl/1-0/`).
  Redistributions and derivative databases incorporating the geographic coordinates, SVG boundaries, or post office locations must retain attribution to **GeoAlgeria (data-dz.com)**, **OpenStreetMap contributors**, and **Algeria-Cities (`alaeddine3006`)**.

Machine-readable legal ledger: [`data/metadata/joradp_legal_audit_2026.json`](data/metadata/joradp_legal_audit_2026.json).
