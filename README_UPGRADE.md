# Upgrade API Statique v1 (Recherche Floue) & Carte GeoJSON — Algeria-Cities

Ce pack est prêt à être copié directement à la racine du dépôt `alaeddine3006/Algeria-Cities` (zéro dépendance externe côté build — **Python 3 stdlib uniquement**, conforme à `CONTRIBUTING.md`).

## Contenu du pack

```text
scripts/
├── normalize_utils.py         # Normalisation FR/AR (accents, tatweel ـ, أ/إ/آ→ا, ة→ه, ى→ي, élisions) + alias
├── build_search_index.py      # Génère api/v1/search-index.json, postal-codes/index.json, wilayas/lineage.json, meta.json
└── split_geojson.py           # Optimise wilayas-69.geojson et découpe communes.geojson en communes/w01..w69.geojson
docs/
├── index.html                 # Explorateur cartographique 69 wilayas + recherche floue + RTL AR + mode sombre
├── css/style.css              # Interface responsive & RTL-ready
└── js/
    ├── fuzzy-search.js        # Moteur de recherche floue client-side (exact, préfixe, sous-chaîne, Levenshtein <= 2)
    └── map-app.js             # Contrôleur Leaflet + MarkerCluster + lazy-loading 2 niveaux + choroplèthe
examples/
├── sample-search-index.json   # Jeu de test minimal (fallback automatique si l'API n'est pas encore générée)
└── sample-wilayas-69.geojson  # GeoJSON minimal de prévisualisation locale
```

## Étapes d'intégration dans `Algeria-Cities`

### 1. Générer `api/v1/search-index.json` et les endpoints associés
Depuis la racine du dépôt :

```bash
python scripts/build_search_index.py \
  --source data/json/algeria_wilayas_dairas_communes.json \
  --post-offices data/json/post_offices.json \
  --out-dir api/v1 \
  --version 2.3.0
```

> Le script détecte automatiquement les noms de champs usuels (`nom_fr`/`name_fr`, `nom_ar`/`name_ar`, `lat`/`latitude`, `long`/`lng`, `code_postal`/`postal_code`) et affiche le poids brut + gzip de chaque fichier généré.

### 2. Préparer les couches GeoJSON paresseuses (lazy-loading)
Si vous disposez des fichiers sources GeoJSON des wilayas et des communes :

```bash
python scripts/split_geojson.py \
  --wilayas data/geojson/wilayas-69.raw.geojson \
  --communes data/geojson/communes.raw.geojson \
  --out-dir data/geojson \
  --precision 4
```

* `data/geojson/wilayas-69.geojson` : chargé au démarrage (léger grâce à `--precision 4`, ~11 m de précision).
* `data/geojson/communes/w01.geojson` … `w69.geojson` : chargés dynamiquement au clic sur une wilaya, puis mis en cache mémoire.

### 3. Tester `docs/index.html` en local
Les modules ES (`type="module"`) et `fetch()` nécessitent un serveur HTTP local (pas `file://`) :

```bash
python -m http.server 8000
# Puis ouvrir : http://localhost:8000/docs/
```

### 4. Intégration CI / GitHub Actions (optionnel)
Ajoutez simplement ces deux lignes dans votre workflow de build après `scripts/build_exports.py` :

```yaml
- name: Build Static API v1 Search Index
  run: python scripts/build_search_index.py --out-dir api/v1
```
