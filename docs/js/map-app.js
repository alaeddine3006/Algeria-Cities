/**
 * Algeria-Cities — Explorateur Cartographique GeoJSON & Recherche Floue
 * Chargement paresseux 2 niveaux :
 *   Niveau 1 : data/geojson/wilayas-69.geojson (69 wilayas, léger)
 *   Niveau 2 : data/geojson/communes/w{code}.geojson (chargé au clic + mis en cache)
 * + Couche Algérie Poste (Leaflet.markercluster)
 * + Choroplèthe (communes / bureaux de poste) & surbrillance des 11 nouvelles wilayas (59–69)
 */

import { AlgeriaFuzzySearch } from "./fuzzy-search.js";

const CONFIG = {
  // Depuis docs/index.html, le dossier parent est la racine du dépôt (ou /Algeria-Cities/ sur GitHub Pages)
  searchIndexUrls: [
    "../api/v1/search-index.json",
    "/Algeria-Cities/api/v1/search-index.json",
    "../examples/sample-search-index.json",
  ],
  lineageUrls: [
    "../api/v1/wilayas/lineage.json",
    "/Algeria-Cities/api/v1/wilayas/lineage.json",
  ],
  wilayasGeoJsonUrls: [
    "../data/geojson/wilayas-69.geojson",
    "/Algeria-Cities/data/geojson/wilayas-69.geojson",
    "../data/geojson/wilayas-69-boundaries.geojson",
    "../examples/sample-wilayas-69.geojson",
  ],
  communesGeoJsonBaseUrls: [
    "../data/geojson/communes",
    "/Algeria-Cities/data/geojson/communes",
  ],
  manifestUrls: [
    "../data/geojson/manifest.json",
    "/Algeria-Cities/data/geojson/manifest.json",
  ],
  algeriaCenter: [28.0339, 1.6596],
  algeriaZoom: 5,
  postZoomThreshold: 8,
};

const I18N = {
  fr: {
    searchPlaceholder: "Rechercher wilaya, daïra, commune, code postal (ex: Batna, 05000, بريكة)...",
    all: "Tout",
    w: "Wilayas",
    d: "Daïras",
    c: "Communes",
    p: "Poste",
    modeAdmin: "Découpage 69 Wilayas (59–69 mises en avant)",
    modeChoroCommunes: "Choroplèthe — Nombre de communes",
    modeChoroPost: "Choroplèthe — Bureaux Algérie Poste",
    backNational: "Vue nationale (69 wilayas)",
    newWilayaBadge: "Nouvelle wilaya (Loi 26-06)",
    historicalBadge: "Wilaya historique",
    noResults: "Aucun résultat trouvé. Essayez un code postal, un nom FR ou AR.",
    loadingCommunes: "Chargement des limites communales...",
    communesUnavailable: "GeoJSON détaillé des communes non présent pour cette wilaya (lancez scripts/split_geojson.py).",
    demoBanner: "Mode aperçu (données d'exemple). Exécutez scripts/build_search_index.py pour brancher le dataset complet.",
    copied: "Copié !",
  },
  ar: {
    searchPlaceholder: "ابحث عن ولاية، دائرة، بلدية أو رمز بريدي (مثال: باتنة، 05000، بريكة)...",
    all: "الكل",
    w: "الولايات",
    d: "الدوائر",
    c: "البلديات",
    p: "البريد",
    modeAdmin: "التقسيم الإداري 69 ولاية (إبراز 59–69)",
    modeChoroCommunes: "خريطة الكثافة — عدد البلديات",
    modeChoroPost: "خريطة الكثافة — مكاتب بريد الجزائر",
    backNational: "العودة للخريطة الوطنية",
    newWilayaBadge: "ولاية جديدة (قانون 26-06)",
    historicalBadge: "ولاية تاريخية",
    noResults: "لا توجد نتائج مطابقة. جرّب رمزاً بريدياً أو اسماً بالعربية أو الفرنسية.",
    loadingCommunes: "جاري تحميل حدود البلديات...",
    communesUnavailable: "ملف حدود البلديات غير متوفر لهذه الولاية حالياً (شغّل scripts/split_geojson.py).",
    demoBanner: "وضع المعاينة (بيانات تجريبية). شغّل scripts/build_search_index.py لربط قاعدة البيانات الكاملة.",
    copied: "تم النسخ!",
  },
};

const state = {
  lang: "fr",
  theme: "light",
  layerMode: "admin", // admin | choro_communes | choro_post
  showPostOffices: false,
  activeTypeFilter: "all",
  selectedWilaya: null,
  activeSearchIndex: -1,
  searchResults: [],
  usingFallback: false,
  lineageByCode: new Map(),
  itemsByWilaya: new Map(),
  allPostItems: [],
  communeGeoCache: new Map(),
  availableCommuneLayers: null,
  searchEngine: new AlgeriaFuzzySearch([]),
};

let map;
let tileLayers = {};
let activeTileLayer;
let wilayasLayer = null;
let communesLayer = null;
let postClusterLayer = null;
let highlightMarker = null;

// --- Helpers Fetch avec fallback ---
async function fetchFirstAvailable(urls) {
  for (let i = 0; i < urls.length; i++) {
    const url = urls[i];
    try {
      const res = await fetch(url);
      if (res.ok) {
        const data = await res.json();
        return { data, url, isFallback: url.includes("sample-") };
      }
    } catch (_) {
      // Essayer le chemin suivant
    }
  }
  return null;
}

// --- Couleurs & Styles GeoJSON ---
function getChoroColor(val, mode) {
  if (mode === "choro_communes") {
    return val > 50 ? "#065f46"
      : val > 35 ? "#047857"
      : val > 20 ? "#10b981"
      : val > 10 ? "#6ee7b7"
      : "#d1fae5";
  }
  // choro_post
  return val > 120 ? "#1e3a8a"
    : val > 80 ? "#1d4ed8"
    : val > 40 ? "#3b82f6"
    : val > 15 ? "#93c5fd"
    : "#dbeafe";
}

function getWilayaMetrics(code) {
  const lin = state.lineageByCode.get(code);
  const grouped = state.itemsByWilaya.get(code) || { d: 0, c: 0, p: 0 };
  return {
    communes: lin?.communes_count ?? grouped.c,
    dairas: lin?.dairas_count ?? grouped.d,
    posts: lin?.post_offices_count ?? grouped.p,
    parent58: lin?.code_58 ?? code,
    wave: lin?.wave ?? (Number(code) >= 59 ? 2026 : Number(code) >= 49 ? 2019 : 1984),
  };
}

function styleWilayaFeature(feature) {
  const p = feature.properties || {};
  const code = String(p.code || "").padStart(2, "0");
  const isNew2026 = Boolean(p.is_new_2026) || Number(code) >= 59;
  const isSelected = state.selectedWilaya === code;
  const metrics = getWilayaMetrics(code);

  let fillColor = isNew2026 ? "#f59e0b" : "#10b981";
  let fillOpacity = isNew2026 ? 0.42 : 0.22;

  if (state.layerMode === "choro_communes") {
    fillColor = getChoroColor(metrics.communes, "choro_communes");
    fillOpacity = 0.65;
  } else if (state.layerMode === "choro_post") {
    fillColor = getChoroColor(metrics.posts, "choro_post");
    fillOpacity = 0.65;
  }

  return {
    color: isSelected ? "#ef4444" : (state.theme === "dark" ? "#94a3b8" : "#1f2937"),
    weight: isSelected ? 2.8 : (isNew2026 ? 1.8 : 1.1),
    dashArray: isNew2026 && state.layerMode === "admin" ? "4 2" : null,
    fillColor,
    fillOpacity: isSelected ? Math.min(0.75, fillOpacity + 0.15) : fillOpacity,
  };
}

// --- Initialisation Carte Leaflet ---
function initMap() {
  map = L.map("map", {
    center: CONFIG.algeriaCenter,
    zoom: CONFIG.algeriaZoom,
    minZoom: 4,
    maxZoom: 16,
    zoomControl: false,
  });

  L.control.zoom({ position: "bottomright" }).addTo(map);

  tileLayers = {
    light: L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OSM</a> &copy; CARTO',
      maxZoom: 19,
    }),
    dark: L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OSM</a> &copy; CARTO',
      maxZoom: 19,
    }),
  };

  activeTileLayer = tileLayers.light.addTo(map);

  if (typeof L.markerClusterGroup === "function") {
    postClusterLayer = L.markerClusterGroup({
      maxClusterRadius: 45,
      disableClusteringAtZoom: 13,
      spiderfyOnMaxZoom: true,
    });
  } else {
    postClusterLayer = L.layerGroup();
  }

  map.on("zoomend", () => {
    updatePostLayerHint();
  });
}

// --- Chargement des données ---
async function loadDatasets() {
  const [searchRes, lineageRes, wilayasGeoRes, manifestRes] = await Promise.all([
    fetchFirstAvailable(CONFIG.searchIndexUrls),
    fetchFirstAvailable(CONFIG.lineageUrls),
    fetchFirstAvailable(CONFIG.wilayasGeoJsonUrls),
    fetchFirstAvailable(CONFIG.manifestUrls),
  ]);

  if (manifestRes?.data?.communes_layers) {
    state.availableCommuneLayers = new Set(Object.keys(manifestRes.data.communes_layers));
  }

  if (searchRes) {
    if (searchRes.isFallback) state.usingFallback = true;
    const payload = searchRes.data;
    const items = payload.items || [];
    state.searchEngine.setItems(items);

    // Statistiques par wilaya + liste Algérie Poste
    state.itemsByWilaya.clear();
    state.allPostItems = [];
    for (const it of items) {
      const w = it.w;
      if (!state.itemsByWilaya.has(w)) {
        state.itemsByWilaya.set(w, { w: null, d: 0, c: 0, p: 0 });
      }
      const bucket = state.itemsByWilaya.get(w);
      if (it.t === "w") bucket.w = it;
      else if (it.t === "d") bucket.d++;
      else if (it.t === "c") bucket.c++;
      else if (it.t === "p") {
        bucket.p++;
        if (Array.isArray(it.ll) && it.ll.length === 2) {
          state.allPostItems.push(it);
        }
      }
    }

    const counts = payload.counts || {};
    updateKpiStrip(counts);
  }

  if (lineageRes?.data?.wilayas) {
    for (const w of lineageRes.data.wilayas) {
      state.lineageByCode.set(w.code_69, w);
    }
  }

  if (wilayasGeoRes) {
    if (wilayasGeoRes.isFallback) state.usingFallback = true;
    renderWilayasLayer(wilayasGeoRes.data);
  }

  if (state.usingFallback) {
    const banner = document.getElementById("demo-banner");
    if (banner) {
      banner.hidden = false;
      banner.textContent = I18N[state.lang].demoBanner;
    }
  }

  renderLegend();
  renderSearchResults("");
}

function updateKpiStrip(counts) {
  const setTxt = (id, val) => {
    const el = document.getElementById(id);
    if (el && val !== undefined) el.textContent = Number(val).toLocaleString("fr-FR");
  };
  setTxt("kpi-wilayas", counts.wilayas ?? 69);
  setTxt("kpi-dairas", counts.dairas ?? 551);
  setTxt("kpi-communes", counts.communes ?? 1541);
  setTxt("kpi-posts", counts.post_offices ?? 3907);
}

// --- Rendu Niveau 1 : 69 Wilayas ---
function renderWilayasLayer(geojson) {
  if (wilayasLayer) map.removeLayer(wilayasLayer);

  wilayasLayer = L.geoJSON(geojson, {
    style: styleWilayaFeature,
    onEachFeature: (feature, layer) => {
      const p = feature.properties || {};
      const code = String(p.code || "").padStart(2, "0");
      const label = state.lang === "ar" && p.nom_ar ? `${code} — ${p.nom_ar}` : `${code} — ${p.nom_fr}`;
      layer.bindTooltip(label, { sticky: true, direction: "top" });

      layer.on({
        mouseover: (e) => {
          e.target.setStyle({ weight: 2.6, fillOpacity: 0.55 });
        },
        mouseout: (e) => {
          wilayasLayer.resetStyle(e.target);
        },
        click: () => {
          selectWilaya(code, layer.getBounds());
        },
      });
    },
  }).addTo(map);

  const bounds = wilayasLayer.getBounds();
  if (bounds.isValid()) {
    map.fitBounds(bounds, { padding: [20, 20] });
  }
}

// --- Rendu Niveau 2 : Lazy-Loading Communes d'une Wilaya ---
async function selectWilaya(code, bounds = null) {
  const padded = String(code).padStart(2, "0");
  state.selectedWilaya = padded;
  if (wilayasLayer) wilayasLayer.setStyle(styleWilayaFeature);

  document.getElementById("btn-reset-view").hidden = false;

  const wItem = state.itemsByWilaya.get(padded)?.w;
  const metrics = getWilayaMetrics(padded);

  showInspector({
    type: "w",
    code: padded,
    nom_fr: wItem?.fr || `Wilaya ${padded}`,
    nom_ar: wItem?.ar || "",
    metrics,
    coords: wItem?.ll || null,
    statusMsg: I18N[state.lang].loadingCommunes,
  });

  if (bounds && bounds.isValid()) {
    map.fitBounds(bounds, { padding: [30, 30], maxZoom: 10 });
  } else if (wItem?.ll) {
    map.flyTo(wItem.ll, 9, { duration: 0.7 });
  }

  // Lazy-load geojson/communes/wXX.geojson avec cache mémoire et vérification manifest
  let communeGeo = state.communeGeoCache.get(padded);
  const canFetchCommunes =
    state.availableCommuneLayers === null || state.availableCommuneLayers.has(padded);

  if (!communeGeo && canFetchCommunes) {
    const primaryBase = CONFIG.communesGeoJsonBaseUrls[0];
    try {
      const res = await fetch(`${primaryBase}/w${padded}.geojson`, { cache: "no-cache" });
      if (res.ok) {
        communeGeo = await res.json();
        state.communeGeoCache.set(padded, communeGeo);
      }
    } catch (_) {
      // Ignorer proprement sans boucle 404
    }
  }

  if (communesLayer) {
    map.removeLayer(communesLayer);
    communesLayer = null;
  }

  const statusEl = document.getElementById("inspector-status");
  if (communeGeo) {
    communesLayer = L.geoJSON(communeGeo, {
      style: {
        color: "#0f766e",
        weight: 1.4,
        fillColor: "#14b8a6",
        fillOpacity: 0.14,
      },
      onEachFeature: (feat, layer) => {
        const cp = feat.properties || {};
        const title = state.lang === "ar" && cp.nom_ar ? cp.nom_ar : (cp.nom_fr || cp.code_commune);
        layer.bindTooltip(title, { sticky: true });
        layer.on("click", (e) => {
          L.DomEvent.stopPropagation(e);
          showInspector({
            type: "c",
            code: cp.code_commune || cp.id,
            wilayaCode: padded,
            nom_fr: cp.nom_fr,
            nom_ar: cp.nom_ar,
            daira_fr: cp.daira_fr,
          });
        });
      },
    }).addTo(map);

    if (communesLayer.getBounds().isValid()) {
      map.fitBounds(communesLayer.getBounds(), { padding: [32, 32] });
    }
    if (statusEl) statusEl.textContent = "";
  } else if (statusEl) {
    statusEl.textContent = canFetchCommunes ? I18N[state.lang].communesUnavailable : "";
  }

  if (state.showPostOffices) {
    renderPostOfficesLayer();
  }
}

function resetNationalView() {
  state.selectedWilaya = null;
  if (communesLayer) {
    map.removeLayer(communesLayer);
    communesLayer = null;
  }
  if (highlightMarker) {
    map.removeLayer(highlightMarker);
    highlightMarker = null;
  }
  if (wilayasLayer) {
    wilayasLayer.setStyle(styleWilayaFeature);
    const bounds = wilayasLayer.getBounds();
    if (bounds.isValid()) map.fitBounds(bounds, { padding: [20, 20] });
  } else {
    map.setView(CONFIG.algeriaCenter, CONFIG.algeriaZoom);
  }
  document.getElementById("btn-reset-view").hidden = true;
  document.getElementById("inspector").hidden = true;
  if (state.showPostOffices) renderPostOfficesLayer();
}

// --- Couche Algérie Poste (Clustering) ---
function renderPostOfficesLayer() {
  postClusterLayer.clearLayers();
  if (!state.showPostOffices) {
    if (map.hasLayer(postClusterLayer)) map.removeLayer(postClusterLayer);
    return;
  }

  const subset = state.selectedWilaya
    ? state.allPostItems.filter((p) => p.w === state.selectedWilaya)
    : state.allPostItems;

  const markers = subset.map((p) => {
    const marker = L.circleMarker(p.ll, {
      radius: 6,
      color: "#1e40af",
      weight: 1.5,
      fillColor: "#facc15",
      fillOpacity: 0.95,
    });
    marker.bindPopup(`
      <div class="post-popup">
        <div class="post-cp">${p.cp}</div>
        <div class="post-name">${p.fr}</div>
        ${p.ar ? `<div class="post-ar" dir="rtl">${p.ar}</div>` : ""}
        <div class="post-meta">Wilaya ${p.w}${p.c ? ` • ${p.c}` : ""}</div>
      </div>
    `);
    return marker;
  });

  if (typeof postClusterLayer.addLayers === "function") {
    postClusterLayer.addLayers(markers);
  } else {
    markers.forEach((m) => postClusterLayer.addLayer(m));
  }

  if (!map.hasLayer(postClusterLayer)) {
    postClusterLayer.addTo(map);
  }
  updatePostLayerHint();
}

function updatePostLayerHint() {
  const hint = document.getElementById("post-layer-hint");
  if (!hint) return;
  if (!state.showPostOffices) {
    hint.textContent = "";
    return;
  }
  const count = state.selectedWilaya
    ? state.allPostItems.filter((p) => p.w === state.selectedWilaya).length
    : state.allPostItems.length;
  hint.textContent = `${count.toLocaleString("fr-FR")} bureaux géolocalisés affichés`;
}

// --- Panneau Inspecteur ---
function showInspector(info) {
  const el = document.getElementById("inspector");
  el.hidden = false;

  const isNew = info.type === "w" && Number(info.code) >= 59;
  const badge = info.type === "w"
    ? `<span class="badge ${isNew ? "badge-amber" : "badge-emerald"}">${isNew ? I18N[state.lang].newWilayaBadge : I18N[state.lang].historicalBadge}</span>`
    : `<span class="badge badge-teal">${info.type.toUpperCase()}</span>`;

  const metricsHtml = info.metrics
    ? `
      <div class="inspector-metrics">
        <div><strong>${info.metrics.dairas}</strong><span>Daïras</span></div>
        <div><strong>${info.metrics.communes}</strong><span>Communes</span></div>
        <div><strong>${info.metrics.posts}</strong><span>Poste</span></div>
        <div><strong>${info.metrics.parent58}</strong><span>Code 58w</span></div>
      </div>
    `
    : "";

  const extraMeta = [
    info.cp ? `Code postal : <code>${info.cp}</code>` : "",
    info.daira_fr ? `Daïra : <strong>${info.daira_fr}</strong>` : "",
    info.wilayaCode ? `Wilaya : <strong>${info.wilayaCode}</strong>` : "",
    info.coords ? `GPS : <code>${info.coords[0]}, ${info.coords[1]}</code>` : "",
  ].filter(Boolean).join(" • ");

  const endpointPath = info.type === "w"
    ? `data/geojson/communes/w${info.code}.geojson`
    : info.cp
      ? `api/v1/postal-codes/index.json#${info.cp}`
      : `api/v1/search-index.json`;

  el.innerHTML = `
    <div class="inspector-header">
      <div>
        ${badge}
        <h3>${info.code ? `${info.code} — ` : ""}${info.nom_fr || ""}</h3>
        ${info.nom_ar ? `<p class="ar-title" dir="rtl">${info.nom_ar}</p>` : ""}
      </div>
      <button id="close-inspector" class="icon-btn" title="Fermer">&times;</button>
    </div>
    ${metricsHtml}
    ${extraMeta ? `<p class="inspector-meta">${extraMeta}</p>` : ""}
    <div class="inspector-api">
      <code>${endpointPath}</code>
      <button class="copy-btn" data-copy="${endpointPath}">Copier</button>
    </div>
    ${info.type !== "p" ? `<p id="inspector-status" class="inspector-status">${info.statusMsg || ""}</p>` : `<p id="inspector-status" class="inspector-status" hidden></p>`}
  `;

  el.querySelector("#close-inspector")?.addEventListener("click", () => {
    el.hidden = true;
  });

  el.querySelector(".copy-btn")?.addEventListener("click", (e) => {
    const val = e.currentTarget.getAttribute("data-copy");
    navigator.clipboard?.writeText(val);
    e.currentTarget.textContent = I18N[state.lang].copied;
    setTimeout(() => { e.currentTarget.textContent = "Copier"; }, 1200);
  });
}

// --- Légende dynamique ---
function renderLegend() {
  const el = document.getElementById("map-legend");
  if (!el) return;
  if (state.layerMode === "admin") {
    el.innerHTML = `
      <div class="legend-item"><span class="swatch" style="background:#10b981"></span> Wilayas 01–58</div>
      <div class="legend-item"><span class="swatch" style="background:#f59e0b;border:1px dashed #1f2937"></span> Nouvelles wilayas 59–69 (Loi 26-06)</div>
    `;
  } else if (state.layerMode === "choro_communes") {
    el.innerHTML = `
      <div class="legend-title">Communes / Wilaya</div>
      <div class="legend-scale">
        <span>0–10</span><i style="background:#d1fae5"></i>
        <i style="background:#6ee7b7"></i>
        <i style="background:#10b981"></i>
        <i style="background:#047857"></i>
        <i style="background:#065f46"></i><span>50+</span>
      </div>
    `;
  } else {
    el.innerHTML = `
      <div class="legend-title">Bureaux Algérie Poste</div>
      <div class="legend-scale">
        <span>0–15</span><i style="background:#dbeafe"></i>
        <i style="background:#93c5fd"></i>
        <i style="background:#3b82f6"></i>
        <i style="background:#1d4ed8"></i>
        <i style="background:#1e3a8a"></i><span>120+</span>
      </div>
    `;
  }
}

// --- Recherche Floue UI ---
function renderSearchResults(query) {
  const listEl = document.getElementById("search-results");
  const results = state.searchEngine.search(query, {
    type: state.activeTypeFilter,
    limit: 18,
  });
  state.searchResults = results;
  state.activeSearchIndex = -1;

  if (!results.length) {
    listEl.innerHTML = `<li class="empty-state">${I18N[state.lang].noResults}</li>`;
    return;
  }

  const typeLabel = { w: "W", d: "D", c: "C", p: "CP" };

  listEl.innerHTML = results.map((item, idx) => `
    <li class="result-item" data-idx="${idx}" tabindex="0">
      <span class="type-pill type-${item.t}">${item.t === "w" ? item.w : typeLabel[item.t]}</span>
      <div class="result-text">
        <div class="result-main">
          <strong>${item.fr}</strong>
          ${item.cp ? `<code class="cp-tag">${item.cp}</code>` : ""}
          ${item.nw ? `<span class="nw-dot" title="Nouvelle wilaya 2026">★</span>` : ""}
        </div>
        <div class="result-sub">
          ${item.ar ? `<span dir="rtl">${item.ar}</span>` : ""}
          <span>Wilaya ${item.w}${item.d ? ` • ${item.d}` : ""}${item.c ? ` • ${item.c}` : ""}</span>
        </div>
      </div>
    </li>
  `).join("");

  listEl.querySelectorAll(".result-item").forEach((li) => {
    li.addEventListener("click", () => {
      const idx = Number(li.getAttribute("data-idx"));
      onSelectSearchResult(state.searchResults[idx]);
    });
  });
}

function onSelectSearchResult(item) {
  if (!item) return;

  if (highlightMarker) {
    map.removeLayer(highlightMarker);
    highlightMarker = null;
  }

  if (item.t === "w") {
    let matchedBounds = null;
    if (wilayasLayer) {
      wilayasLayer.eachLayer((layer) => {
        if (String(layer.feature?.properties?.code).padStart(2, "0") === item.w) {
          matchedBounds = layer.getBounds();
        }
      });
    }
    selectWilaya(item.w, matchedBounds);
    return;
  }

  // Pour daïra ou commune : charger la wilaya parente ; pour un bureau de poste (p), éviter les requêtes communes inutiles
  if (item.t !== "p" && item.w && state.selectedWilaya !== item.w) {
    selectWilaya(item.w);
  }

  if (Array.isArray(item.ll) && item.ll.length === 2) {
    highlightMarker = L.marker(item.ll)
      .addTo(map)
      .bindPopup(`<strong>${item.fr}</strong>${item.ar ? `<br><span dir="rtl">${item.ar}</span>` : ""}${item.cp ? `<br>CP: <code>${item.cp}</code>` : ""}`)
      .openPopup();
    map.flyTo(item.ll, item.t === "p" ? 13 : 11, { duration: 0.8 });
  }

  showInspector({
    type: item.t,
    code: item.cc || item.cp || "",
    wilayaCode: item.w,
    nom_fr: item.fr,
    nom_ar: item.ar,
    daira_fr: item.d || "",
    cp: item.cp || "",
    coords: item.ll || null,
  });
}

// --- Événements UI ---
function bindUiEvents() {
  const searchInput = document.getElementById("search-input");
  let debounceTimer;

  searchInput.addEventListener("input", (e) => {
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(() => {
      renderSearchResults(e.target.value);
    }, 55);
  });

  // Navigation clavier (flèches + Entrée)
  searchInput.addEventListener("keydown", (e) => {
    const items = document.querySelectorAll("#search-results .result-item");
    if (!items.length) return;
    if (e.key === "ArrowDown") {
      e.preventDefault();
      state.activeSearchIndex = (state.activeSearchIndex + 1) % items.length;
      updateActiveResultVisual(items);
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      state.activeSearchIndex = (state.activeSearchIndex - 1 + items.length) % items.length;
      updateActiveResultVisual(items);
    } else if (e.key === "Enter" && state.activeSearchIndex >= 0) {
      e.preventDefault();
      onSelectSearchResult(state.searchResults[state.activeSearchIndex]);
    }
  });

  document.querySelectorAll(".filter-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".filter-pill").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.activeTypeFilter = btn.getAttribute("data-type");
      renderSearchResults(searchInput.value);
    });
  });

  document.getElementById("layer-mode").addEventListener("change", (e) => {
    state.layerMode = e.target.value;
    if (wilayasLayer) wilayasLayer.setStyle(styleWilayaFeature);
    renderLegend();
  });

  document.getElementById("toggle-posts").addEventListener("change", (e) => {
    state.showPostOffices = e.target.checked;
    renderPostOfficesLayer();
  });

  document.getElementById("btn-reset-view").addEventListener("click", resetNationalView);

  document.getElementById("btn-lang").addEventListener("click", () => {
    state.lang = state.lang === "fr" ? "ar" : "fr";
    document.documentElement.dir = state.lang === "ar" ? "rtl" : "ltr";
    document.documentElement.lang = state.lang;
    document.getElementById("btn-lang").textContent = state.lang === "fr" ? "العربية" : "FR";
    searchInput.placeholder = I18N[state.lang].searchPlaceholder;
    renderSearchResults(searchInput.value);
  });

  document.getElementById("btn-theme").addEventListener("click", () => {
    state.theme = state.theme === "light" ? "dark" : "light";
    document.documentElement.setAttribute("data-theme", state.theme);
    map.removeLayer(activeTileLayer);
    activeTileLayer = tileLayers[state.theme].addTo(map);
    if (wilayasLayer) wilayasLayer.setStyle(styleWilayaFeature);
  });
}

function updateActiveResultVisual(items) {
  items.forEach((el, idx) => {
    el.classList.toggle("focused", idx === state.activeSearchIndex);
    if (idx === state.activeSearchIndex) el.scrollIntoView({ block: "nearest" });
  });
}

// --- Démarrage ---
window.addEventListener("DOMContentLoaded", () => {
  initMap();
  bindUiEvents();
  loadDatasets();
});
