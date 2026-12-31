# Guide d'application et de publication GitHub — Algeria-Cities v2.3.1

Ce kit contient tout le **code de gouvernance, audit JORADP 2026, documentation corrigée, CI/CD, automatisation de release et adaptateurs transporteurs (JS/PHP)** pour transformer votre dossier local `Algeria-Cities-2.3.0/` en une version **`v2.3.1`** propre et prête à publier sur GitHub.

> **Sécurité des données :** ce kit ne remplace **aucun** de vos fichiers de données existants (`data/json/`, `data/csv/`, `data/sql/`, `data/geojson/`, `api/v1/`, `assets/`, `docs/index.html`). Toutes vos données réelles (69 wilayas, 551 daïras, 1 541 communes, 3 907 bureaux de poste, GeoJSON haute résolution) sont préservées intactes.

## 1. Appliquer le kit sur votre copie locale (PowerShell — Windows)

```powershell
# Placez-vous dans le dossier parent contenant Algeria-Cities-2.3.0/
Expand-Archive -Path "Algeria-Cities-v2.3.1-github-release-kit.zip" -DestinationPath "_release_kit" -Force

# Copier uniquement l'overlay (sans supprimer vos données)
Copy-Item -Path "_release_kit\Algeria-Cities-v2.3.1-release-kit\*" -Destination "Algeria-Cities-2.3.0\" -Recurse -Force

cd Algeria-Cities-2.3.0

# 1) Nettoyer la racine (archive README_HOTFIX.md et DIFF_*.md vers docs/audits/)
python -X utf8 scripts/cleanup_repo_hygiene.py --dry-run
python -X utf8 scripts/cleanup_repo_hygiene.py --apply

# 2) Synchroniser la version 2.3.1 dans api/v1/meta.json, index.json, openapi.yaml, manifest.json, docs/index.html
python -X utf8 scripts/sync_version_metadata.py --apply

# 3) Lancer la suite complète de vérification (hygiène + validate.py + invariants JORADP + parité version)
python -X utf8 scripts/run_all_checks.py

# 4) Générer l'archive propre prête pour GitHub Releases + SHA256SUMS.txt
python -X utf8 scripts/build_release_bundle.py --out-dir dist
```

### Équivalent Linux / macOS / Git Bash

```bash
unzip -o Algeria-Cities-v2.3.1-github-release-kit.zip -d _release_kit
cp -r _release_kit/Algeria-Cities-v2.3.1-release-kit/. Algeria-Cities-2.3.0/
cd Algeria-Cities-2.3.0

python3 scripts/cleanup_repo_hygiene.py --apply
python3 scripts/sync_version_metadata.py --apply
python3 scripts/run_all_checks.py
python3 scripts/build_release_bundle.py --out-dir dist
```

## 2. Points critiques vérifiés automatiquement avant publication

* `W47 Ghardaïa` = **8 daïras** (incluant **Mansoura**) et `10` communes — si `Mansoura` manquait suite à la suppression de `#512`, `audit_joradp_invariants.py` bloquera la release avec un message clair.
* `W58 El Meniaâ` = **1 daïra** et `3` communes (aucune trace résiduelle de `Mansoura`).
* `W33 Illizi` = **4 daïras**, avec **Debdeb** maintenu à l'ID persistant **`#552`**.
* `W16 Alger` = **13** `circonscription` (Décret présidentiel `26-112`, Sidi Abdellah abrogée).
* `W63 El Aricha` = **2 daïras** / `4` communes (`26-253`).
* Cohorte globale : `485 + 26 + 40 = 551`.
* Zéro tatweel arabe (`ـ`), zéro clé primaire dupliquée, cohérence `is_principal` sur `bureaux_poste`.

## 3. Publier sur GitHub (`alaeddine3006/Algeria-Cities`)

```bash
git status
git add -A
git commit -m "chore(release): prepare Algeria-Cities v2.3.1 with JORADP 2026 gate, carrier adapters and clean packaging"
git push origin main

# Déclenche automatiquement .github/workflows/release.yml (ZIP propre + SHA256SUMS.txt)
git tag -a v2.3.1 -m "Algeria-Cities v2.3.1 — JORADP 2026 Legal Gate, Clean Packaging & Carrier Adapters"
git push origin v2.3.1
```

## 4. Nettoyage post-application

Supprimez le dossier temporaire `_release_kit/` et ce fichier `APPLY_AND_PUBLISH.md` avant votre commit final si vous ne souhaitez pas les garder dans l'historique du dépôt.
