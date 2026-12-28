/**
 * Algeria-Cities v2.3.0 — Contrôleur Principal
 * - Zéro 404 sur GitHub Pages (/docs root) et en local (localhost)
 * - Vue SVG instantanée (69 wilayas) + Vue GIS GeoJSON (Leaflet + OpenStreetMap)
 * - Recherche floue FR / AR / Code Postal sur 6 068 entités (69w + 551d + 1541c + 3907p)
 */

import { WILAYAS_DATA } from "./wilayas-data.js";
import { AlgeriaFuzzySearch } from "./fuzzy-search.js";

const CDN_BASE = "https://cdn.jsdelivr.net/gh/alaeddine3006/Algeria-Cities@main";
const RAW_BASE = "https://raw.githubusercontent.com/alaeddine3006/Algeria-Cities/main";
const IS_LOCAL =
  location.hostname === "localhost" ||
  location.hostname === "127.0.0.1" ||
  location.protocol === "file:";

const I18N = {
  fr: {
    searchPlaceholder: "Rechercher wilaya, daïra, commune, code postal (ex: Batna, 05011, بريكة)...",
    filterAll: "Tout",
    filterWilayas: "Wilayas",
    filterDairas: "Daïras",
    filterCommunes: "Communes",
    filterPoste: "Bureaux Poste",
    statWilayas: "Wilayas",
    statDairas: "Daïras / Circ.",
    statCommunes: "Communes",
    statPostes: "Bureaux Poste",
    modeSvg: "🗺️ Carte SVG (69 Wilayas)",
    modeGis: "🌍 Carte GIS (GeoJSON)",
    shadeCohort: "Découpage 1984 / 2019 / 2026",
    shadeCommunes: "Choroplèthe — Communes",
    shadePostes: "Choroplèthe — Bureaux Poste",
    cohortAll: "Toutes (69)",
    cohort1984: "1984 (48)",
    cohort2019: "2019 (10)",
    cohort2026: "2026 (11)",
    togglePosts: "Bureaux Algérie Poste",
    resetView: "↺ Vue nationale",
    openInGis: "🌍 Explorer en GIS",
    tabCommunes: "Communes",
    tabPostes: "Bureaux Poste",
    tabDairas: "Daïras",
    tabApi: "API REST & Code",
    thCommune: "Commune",
    thDaira: "Daïra",
    thCP: "Code Postal",
    thGPS: "GPS",
    thPostes: "Postes",
    thMap: "Carte",
    thOffice: "Bureau de Poste",
    thClass: "Classe",
    thAddress: "Commune / Adresse",
    thArabic: "Nom Arabe",
    thType: "Type",
    thCommunesCount: "Communes",
    copyBtn: "Copier",
    copiedBtn: "Copié ✓",
    testApiBtn: "⚡ Tester l'API",
    allDairas: "Toutes les daïras",
    communeFilterPh: "Filtrer les communes...",
    posteFilterPh: "Filtrer par code postal, nom ou adresse...",
    noResults: "Aucun résultat trouvé. Essayez un nom FR/AR ou un code postal (ex: 05000).",
    noRows: "Aucune entrée correspondante.",
    metaTel: "Indicatif tél. (ARPCE)",
    metaCP: "Préfixe postal (Algérie Poste)",
    metaLineage: "Filiation 69 ↔ 58 ↔ 48",
    metaSplit: "Découpage administratif",
    law1984: "1984 · Loi 84-09",
    law2019: "2019 · Loi 19-12",
    law2026: "2026 · Loi 26-06 (Nouvelle)",
    loadingCommunes: "Chargement des limites communales...",
    communesLoaded: (n) => `${n} communes affichées`,
    postsDisplayed: (n) => `${n} bureaux affichés`,
    footerData: "Données officielles 3NF : JORADP (Loi 84-09, Loi 19-12, Loi 26-06) · Algérie Poste · OpenStreetMap",
    typeLabels: { w: "W", d: "D", c: "C", p: "CP" },
    dairaTypes: { daira: "Daïra", circonscription: "Circonscription" },
    epWilayaDetail: "Détail wilaya (JSON)",
    epWilayaPostes: "Bureaux de poste (JSON)",
    epCommunesGeo: "Limites communes (GeoJSON)",
    epSearchIndex: "Index recherche v1 (JSON)",
  },
  ar: {
    searchPlaceholder: "ابحث عن ولاية، دائرة، بلدية أو رمز بريدي (مثال: باتنة، 05011، بريكة)...",
    filterAll: "الكل",
    filterWilayas: "الولايات",
    filterDairas: "الدوائر",
    filterCommunes: "البلديات",
    filterPoste: "مكاتب البريد",
    statWilayas: "ولاية",
    statDairas: "دائرة / مقاطعة",
    statCommunes: "بلدية",
    statPostes: "مكتب بريد",
    modeSvg: "🗺️ خريطة SVG (69 ولاية)",
    modeGis: "🌍 خريطة GIS (GeoJSON)",
    shadeCohort: "التقسيم الإداري 1984 / 2019 / 2026",
    shadeCommunes: "خريطة الكثافة — البلديات",
    shadePostes: "خريطة الكثافة — مكاتب البريد",
    cohortAll: "الكل (69)",
    cohort1984: "1984 (48)",
    cohort2019: "2019 (10)",
    cohort2026: "2026 (11)",
    togglePosts: "مكاتب بريد الجزائر",
    resetView: "↺ الخريطة الوطنية",
    openInGis: "🌍 عرض على خريطة GIS",
    tabCommunes: "البلديات",
    tabPostes: "مكاتب البريد",
    tabDairas: "الدوائر",
    tabApi: "واجهة API والكود",
    thCommune: "البلدية",
    thDaira: "الدائرة",
    thCP: "الرمز البريدي",
    thGPS: "الإحداثيات",
    thPostes: "البريد",
    thMap: "الموقع",
    thOffice: "مكتب البريد",
    thClass: "الصنف",
    thAddress: "البلدية / العنوان",
    thArabic: "الاسم بالعربية",
    thType: "النوع",
    thCommunesCount: "عدد البلديات",
    copyBtn: "نسخ",
    copiedBtn: "تم النسخ ✓",
    testApiBtn: "⚡ اختبار الـ API",
    allDairas: "جميع الدوائر",
    communeFilterPh: "تصفية البلديات...",
    posteFilterPh: "بحث بالرمز البريدي أو اسم المكتب أو العنوان...",
    noResults: "لا توجد نتائج مطابقة. جرّب اسماً بالعربية أو الفرنسية أو رمزاً بريدياً (مثال: 05000).",
    noRows: "لا توجد بيانات مطابقة للتصفية.",
    metaTel: "رمز الهاتف (ARPCE)",
    metaCP: "بادئة الرمز البريدي",
    metaLineage: "التوافق 69 ↔ 58 ↔ 48",
    metaSplit: "التقسيم الإداري",
    law1984: "1984 · قانون 84-09",
    law2019: "2019 · قانون 19-12",
    law2026: "2026 · قانون 26-06 (ولاية جديدة)",
    loadingCommunes: "جاري تحميل حدود البلديات...",
    communesLoaded: (n) => `تم عرض ${n} بلدية`,
    postsDisplayed: (n) => `${n} مكتب بريد ظاهر`,
    footerData: "بيانات رسمية 3NF: الجريدة الرسمية (قانون 84-09، 19-12، 26-06) · بريد الجزائر · OpenStreetMap",
    typeLabels: { w: "ولاية", d: "دائرة", c: "بلدية", p: "بريد" },
    dairaTypes: { daira: "دائرة", circonscription: "مقاطعة إدارية" },
    epWilayaDetail: "تفاصيل الولاية (JSON)",
    epWilayaPostes: "مكاتب البريد (JSON)",
    epCommunesGeo: "حدود البلديات (GeoJSON)",
    epSearchIndex: "فهرس البحث v1 (JSON)",
  },
};

const wilayaById = new Map(WILAYAS_DATA.map((w) => [w.id, w]));
const communeNameById = new Map();
for (const w of WILAYAS_DATA) {
  for (const c of w.communes) {
    communeNameById.set(c[0], { fr: c[1], ar: c[2], dFr: c[3], dAr: c[4], wid: w.id });
  }
}

const state = {
  lang: "fr",
  theme: "dark",
  mapMode: "svg", // svg | gis
  colorMode: "cohort", // cohort | communes | postes
  cohortFilter: "all", // all | 1984 | 2019 | 2026
  activeTab: "communes", // communes | postes | dairas | api
  snippetLang: "js", // js | curl | python | php
  searchType: "all",
  searchResults: [],
  searchFocusIdx: -1,
  currentWilayaId: 16,
  highlightedCommuneId: null,
  highlightedPostCp: null,
  postOfficesLoaded: false,
  postOfficesAll: [],
  postOfficesByWilaya: new Map(),
  searchEngine: new AlgeriaFuzzySearch(),
  // GIS state
  gisInitialized: false,
  gisShowPosts: false,
  gisWilayasLoaded: false,
  communeGeoCache: new Map(),
};

let gisMap = null;
let gisTileLayers = {};
let gisActiveTile = null;
let gisWilayasLayer = null;
let gisCommunesLayer = null;
let gisPostsCluster = null;
let gisPinMarker = null;

// --- Helpers ---
function t(key) {
  return I18N[state.lang][key];
}

function pad2(n) {
  return String(n).padStart(2, "0");
}

function escapeHtml(str = "") {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function choroColor(val, mode) {
  if (mode === "communes") {
    return val > 50 ? "#065f46"
      : val > 35 ? "#047857"
      : val > 20 ? "#10b981"
      : val > 10 ? "#34d399"
      : "#6ee7b7";
  }
  return val > 120 ? "#1d4ed8"
    : val > 80 ? "#2563eb"
    : val > 40 ? "#3b82f6"
    : val > 15 ? "#60a5fa"
    : "#93c5fd";
}

function getCohortColor(yr) {
  if (yr >= 2026) return "#d97706";
  if (yr >= 2019) return "#0d9488";
  return "#059669";
}

function getWilayaFill(w) {
  if (state.colorMode === "communes") return choroColor(w.cc, "communes");
  if (state.colorMode === "postes") return choroColor(w.pc, "postes");
  return getCohortColor(w.yr);
}

async function fetchJsonWithFallback(urls) {
  for (const url of urls) {
    try {
      const res = await fetch(url);
      if (res.ok) return await res.json();
    } catch (_) {
      // Try next URL
    }
  }
  return null;
}

// --- Indexation Recherche Floue ---
function indexCoreEntities() {
  const batch = [];
  for (const w of WILAYAS_DATA) {
    batch.push({
      t: "w",
      wid: w.id,
      wCode: w.code,
      fr: w.fr,
      ar: w.ar,
      yr: w.yr,
      lat: w.lat,
      lng: w.lng,
    });
    for (const d of w.dairas) {
      batch.push({
        t: "d",
        id: d[0],
        wid: w.id,
        wCode: w.code,
        fr: d[1],
        ar: d[2],
        extra: w.fr,
      });
    }
    for (const c of w.communes) {
      batch.push({
        t: "c",
        id: c[0],
        wid: w.id,
        wCode: w.code,
        fr: c[1],
        ar: c[2],
        dFr: c[3],
        dAr: c[4],
        cp: c[5] === "—" ? "" : c[5],
        lat: c[6],
        lng: c[7],
        extra: c[3],
      });
    }
  }
  state.searchEngine.addItems(batch);
}

async function loadPostOfficesData() {
  // Servi en same-origin depuis docs/data/post-offices.min.json (200 OK garanti sur GitHub Pages et en local)
  const raw = await fetchJsonWithFallback([
    "./data/post-offices.min.json",
    `${CDN_BASE}/docs/data/post-offices.min.json`,
  ]);
  if (!Array.isArray(raw)) return;

  const poSearchBatch = [];
  for (let i = 0; i < raw.length; i++) {
    const r = raw[i];
    // [cp, wid, cid, nom_fr, nom_ar, classe, lat, lng, adresse_fr, is_principal]
    const cInfo = communeNameById.get(r[2]);
    const po = {
      cp: r[0],
      wid: r[1],
      wCode: pad2(r[1]),
      cid: r[2],
      fr: r[3],
      ar: r[4],
      classe: r[5],
      lat: r[6],
      lng: r[7],
      addr: r[8],
      isPrincipal: r[9] === 1,
      cFr: cInfo ? cInfo.fr : "",
      cAr: cInfo ? cInfo.ar : "",
    };
    state.postOfficesAll.push(po);
    if (!state.postOfficesByWilaya.has(po.wid)) {
      state.postOfficesByWilaya.set(po.wid, []);
    }
    state.postOfficesByWilaya.get(po.wid).push(po);

    poSearchBatch.push({
      t: "p",
      cp: po.cp,
      wid: po.wid,
      wCode: po.wCode,
      cid: po.cid,
      fr: po.fr,
      ar: po.ar,
      cFr: po.cFr,
      cAr: po.cAr,
      classe: po.classe,
      addr: po.addr,
      lat: po.lat,
      lng: po.lng,
      extra: po.cFr,
    });
  }

  state.searchEngine.addItems(poSearchBatch);
  state.postOfficesLoaded = true;

  // Rafraîchir l'onglet Bureaux de Poste si déjà ouvert
  renderPostesTable();
  if (state.gisInitialized && state.gisShowPosts) {
    renderGisPostMarkers();
  }
}

// --- Rendu SVG Map & Styles ---
function updateSvgMapStyles() {
  const paths = document.querySelectorAll("#dzMap .wilaya");
  paths.forEach((pathEl) => {
    const id = Number(pathEl.dataset.id);
    const w = wilayaById.get(id);
    if (!w) return;

    const matchesCohort =
      state.cohortFilter === "all" || String(w.yr) === state.cohortFilter;
    pathEl.classList.toggle("dimmed", !matchesCohort);
    pathEl.classList.toggle("selected", id === state.currentWilayaId);
    pathEl.style.fill = getWilayaFill(w);
  });
}

function initSvgInteractions() {
  const svg = document.getElementById("dzMap");
  const tooltip = document.getElementById("svgTooltip");

  svg.addEventListener("click", (e) => {
    const pathEl = e.target.closest(".wilaya");
    if (!pathEl) return;
    selectWilaya(Number(pathEl.dataset.id));
  });

  svg.addEventListener("mousemove", (e) => {
    const pathEl = e.target.closest(".wilaya");
    if (!pathEl) {
      tooltip.hidden = true;
      return;
    }
    const w = wilayaById.get(Number(pathEl.dataset.id));
    if (!w) return;
    tooltip.hidden = false;
    tooltip.innerHTML = `
      <div class="tt-head">
        <span>${w.code} — ${escapeHtml(state.lang === "ar" ? w.ar : w.fr)}</span>
        <span style="color:var(--green)">${w.yr}</span>
      </div>
      <div class="tt-ar">${escapeHtml(state.lang === "ar" ? w.fr : w.ar)}</div>
      <div class="tt-meta">${w.dc} ${t("tabDairas")} · ${w.cc} ${t("tabCommunes")} · ${w.pc} ${t("thPostes")}</div>
    `;
    const offset = 14;
    let left = e.clientX + offset;
    let top = e.clientY + offset;
    if (left + 210 > window.innerWidth) left = e.clientX - 210;
    if (top + 85 > window.innerHeight) top = e.clientY - 85;
    tooltip.style.left = `${left}px`;
    tooltip.style.top = `${top}px`;
  });

  svg.addEventListener("mouseleave", () => {
    tooltip.hidden = true;
  });
}

// --- Légende dynamique ---
function renderLegend() {
  const el = document.getElementById("legendBar");
  if (state.colorMode === "cohort") {
    el.innerHTML = `
      <div class="legend-items">
        <span><i class="legend-dot" style="background:#059669"></i>${t("law1984")} (01–48)</span>
        <span><i class="legend-dot" style="background:#0d9488"></i>${t("law2019")} (49–58)</span>
        <span><i class="legend-dot" style="background:#d97706"></i>${t("law2026")} (59–69)</span>
      </div>
    `;
  } else if (state.colorMode === "communes") {
    el.innerHTML = `
      <div class="legend-items">
        <strong>${t("shadeCommunes")}</strong>
        <div class="legend-scale">
          <span>1–10</span>
          <i style="background:#6ee7b7"></i>
          <i style="background:#34d399"></i>
          <i style="background:#10b981"></i>
          <i style="background:#047857"></i>
          <i style="background:#065f46"></i>
          <span>50+</span>
        </div>
      </div>
    `;
  } else {
    el.innerHTML = `
      <div class="legend-items">
        <strong>${t("shadePostes")}</strong>
        <div class="legend-scale">
          <span>1–15</span>
          <i style="background:#93c5fd"></i>
          <i style="background:#60a5fa"></i>
          <i style="background:#3b82f6"></i>
          <i style="background:#2563eb"></i>
          <i style="background:#1d4ed8"></i>
          <span>120+</span>
        </div>
      </div>
    `;
  }
}

// --- Mode Carte GIS (Leaflet + OpenStreetMap + GeoJSON Lazy) ---
function setGisStatus(msg) {
  const pill = document.getElementById("gisStatusPill");
  if (!msg) {
    pill.hidden = true;
    pill.textContent = "";
  } else {
    pill.hidden = false;
    pill.textContent = msg;
  }
}

async function ensureGisMap() {
  if (state.gisInitialized) {
    setTimeout(() => gisMap.invalidateSize(), 60);
    return;
  }

  gisMap = L.map("gisMap", {
    center: [28.0339, 1.6596],
    zoom: 5,
    minZoom: 4,
    maxZoom: 16,
    zoomControl: false,
  });

  L.control.zoom({ position: "bottomright" }).addTo(gisMap);

  const osmAttr = '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>';
  gisTileLayers = {
    light: L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: osmAttr,
      maxZoom: 19,
    }),
    dark: L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: osmAttr,
      maxZoom: 19,
      className: "map-tiles-dark",
    }),
  };

  gisActiveTile = gisTileLayers[state.theme].addTo(gisMap);

  gisPostsCluster =
    typeof L.markerClusterGroup === "function"
      ? L.markerClusterGroup({ maxClusterRadius: 42, disableClusteringAtZoom: 13 })
      : L.layerGroup();

  state.gisInitialized = true;

  // Charger wilayas-69.geojson depuis docs/data/ (same-origin 200 OK)
  const wGeo = await fetchJsonWithFallback([
    "./data/wilayas-69.geojson",
    `${CDN_BASE}/data/geojson/wilayas-69.geojson`,
  ]);

  if (wGeo) {
    state.gisWilayasLoaded = true;
    gisWilayasLayer = L.geoJSON(wGeo, {
      style: styleGisWilaya,
      onEachFeature: (feature, layer) => {
        const code = pad2(feature.properties?.code);
        const w = wilayaById.get(Number(code));
        if (w) {
          layer.bindTooltip(
            () => `${w.code} — ${state.lang === "ar" ? w.ar : w.fr}`,
            { sticky: true, direction: "top" }
          );
        }
        layer.on({
          mouseover: (e) => e.target.setStyle({ weight: 2.4, fillOpacity: 0.55 }),
          mouseout: (e) => gisWilayasLayer.resetStyle(e.target),
          click: () => selectWilaya(Number(code), { flyGis: true }),
        });
      },
    }).addTo(gisMap);
  }
}

function styleGisWilaya(feature) {
  const code = pad2(feature.properties?.code);
  const id = Number(code);
  const w = wilayaById.get(id);
  const isSelected = id === state.currentWilayaId;
  const matchesCohort =
    !w || state.cohortFilter === "all" || String(w.yr) === state.cohortFilter;

  const fillColor = w ? getWilayaFill(w) : "#10b981";
  const baseOpacity = state.colorMode === "cohort" ? (w && w.yr >= 2026 ? 0.36 : 0.2) : 0.52;

  return {
    color: isSelected ? "#ef4444" : (state.theme === "dark" ? "#94a3b8" : "#1e293b"),
    weight: isSelected ? 2.6 : (w && w.yr >= 2026 ? 1.6 : 1),
    dashArray: w && w.yr >= 2026 && state.colorMode === "cohort" ? "4 2" : null,
    fillColor,
    fillOpacity: !matchesCohort ? 0.04 : (isSelected ? Math.min(0.6, baseOpacity + 0.14) : baseOpacity),
  };
}

async function syncGisToWilaya(wid, { fly = true } = {}) {
  if (!state.gisInitialized) return;
  const code = pad2(wid);
  const w = wilayaById.get(wid);

  if (gisWilayasLayer) {
    gisWilayasLayer.setStyle(styleGisWilaya);
  }

  // Fit to wilaya polygon immediately if loaded
  let matchedBounds = null;
  if (gisWilayasLayer) {
    gisWilayasLayer.eachLayer((layer) => {
      if (pad2(layer.feature?.properties?.code) === code) {
        matchedBounds = layer.getBounds();
      }
    });
  }
  if (fly) {
    if (matchedBounds && matchedBounds.isValid()) {
      gisMap.fitBounds(matchedBounds, { padding: [26, 26], maxZoom: 10 });
    } else if (w && w.lat != null && w.lng != null) {
      gisMap.flyTo([w.lat, w.lng], 9, { duration: 0.6 });
    }
  }

  // Lazy-load communes/wXX.geojson sans 404 (local sur localhost, jsDelivr CDN sur GitHub Pages)
  setGisStatus(t("loadingCommunes"));
  let cGeo = state.communeGeoCache.get(code);
  if (!cGeo) {
    const urls = IS_LOCAL
      ? [`../data/geojson/communes/w${code}.geojson`, `${CDN_BASE}/data/geojson/communes/w${code}.geojson`]
      : [`${CDN_BASE}/data/geojson/communes/w${code}.geojson`, `${RAW_BASE}/data/geojson/communes/w${code}.geojson`];
    cGeo = await fetchJsonWithFallback(urls);
    if (cGeo) state.communeGeoCache.set(code, cGeo);
  }

  if (gisCommunesLayer) {
    gisMap.removeLayer(gisCommunesLayer);
    gisCommunesLayer = null;
  }

  if (cGeo && Array.isArray(cGeo.features) && cGeo.features.length) {
    gisCommunesLayer = L.geoJSON(cGeo, {
      style: {
        color: "#14b8a6",
        weight: 1.3,
        fillColor: "#14b8a6",
        fillOpacity: 0.12,
      },
      onEachFeature: (feat, layer) => {
        const p = feat.properties || {};
        layer.bindTooltip(
          () => (state.lang === "ar" && p.nom_ar ? p.nom_ar : (p.nom_fr || "")),
          { sticky: true }
        );
      },
    }).addTo(gisMap);

    setGisStatus(t("communesLoaded")(cGeo.features.length));
  } else {
    setGisStatus("");
  }

  if (state.gisShowPosts) {
    renderGisPostMarkers();
  }
}

function renderGisPostMarkers() {
  if (!state.gisInitialized) return;
  gisPostsCluster.clearLayers();
  if (!state.gisShowPosts) {
    if (gisMap.hasLayer(gisPostsCluster)) gisMap.removeLayer(gisPostsCluster);
    return;
  }

  const list = state.postOfficesByWilaya.get(state.currentWilayaId) || state.postOfficesAll;
  const markers = [];
  for (let i = 0; i < list.length; i++) {
    const po = list[i];
    if (po.lat == null || po.lng == null) continue;
    const m = L.circleMarker([po.lat, po.lng], {
      radius: 6,
      color: "#1e3a8a",
      weight: 1.5,
      fillColor: "#facc15",
      fillOpacity: 0.95,
    });
    m.bindPopup(`
      <div class="dz-popup">
        <div class="pop-cp">${escapeHtml(po.cp)}</div>
        <div class="pop-title">${escapeHtml(po.fr)}</div>
        ${po.ar ? `<div class="pop-ar" dir="rtl">${escapeHtml(po.ar)}</div>` : ""}
        <div class="pop-meta">${escapeHtml(po.cFr)}${po.classe ? ` · ${escapeHtml(po.classe)}` : ""}${po.addr ? `<br>${escapeHtml(po.addr)}` : ""}</div>
      </div>
    `);
    markers.push(m);
  }

  if (typeof gisPostsCluster.addLayers === "function") {
    gisPostsCluster.addLayers(markers);
  } else {
    markers.forEach((m) => gisPostsCluster.addLayer(m));
  }
  if (!gisMap.hasLayer(gisPostsCluster)) gisPostsCluster.addTo(gisMap);
  setGisStatus(t("postsDisplayed")(markers.length));
}

async function flyGisToPoint({ lat, lng, title, ar = "", cp = "", meta = "", zoom = 13 }) {
  await setMapMode("gis");
  if (gisPinMarker) {
    gisMap.removeLayer(gisPinMarker);
    gisPinMarker = null;
  }
  if (lat == null || lng == null) return;
  gisPinMarker = L.marker([lat, lng])
    .addTo(gisMap)
    .bindPopup(`
      <div class="dz-popup">
        ${cp && cp !== "—" ? `<div class="pop-cp">${escapeHtml(cp)}</div>` : ""}
        <div class="pop-title">${escapeHtml(title)}</div>
        ${ar ? `<div class="pop-ar" dir="rtl">${escapeHtml(ar)}</div>` : ""}
        ${meta ? `<div class="pop-meta">${escapeHtml(meta)}</div>` : ""}
      </div>
    `)
    .openPopup();
  gisMap.flyTo([lat, lng], zoom, { duration: 0.75 });
}

async function setMapMode(mode) {
  state.mapMode = mode;
  document.getElementById("modeSvgBtn").classList.toggle("active", mode === "svg");
  document.getElementById("modeGisBtn").classList.toggle("active", mode === "gis");
  document.getElementById("svgMapView").hidden = mode !== "svg";
  document.getElementById("gisMapView").hidden = mode !== "gis";

  if (mode === "gis") {
    await ensureGisMap();
    await syncGisToWilaya(state.currentWilayaId, { fly: true });
  }
}

// --- Panneau Droit : Inspecteur Wilaya & 4 Onglets ---
function selectWilaya(wid, { flyGis = false } = {}) {
  const w = wilayaById.get(wid);
  if (!w) return;
  state.currentWilayaId = wid;
  state.highlightedCommuneId = null;
  state.highlightedPostCp = null;

  updateSvgMapStyles();
  renderInspectorHeader(w);
  populateDairaFilter(w);
  document.getElementById("communeFilter").value = "";
  document.getElementById("posteFilter").value = "";

  renderCommunesTable();
  renderPostesTable();
  renderDairasTable();
  renderApiPanel();

  document.getElementById("cntCommunes").textContent = w.cc;
  document.getElementById("cntPostes").textContent = w.pc;
  document.getElementById("cntDairas").textContent = w.dc;

  if (state.mapMode === "gis" || flyGis) {
    syncGisToWilaya(wid, { fly: true });
  }
}

function renderInspectorHeader(w) {
  const titleEl = document.getElementById("wTitle");
  const subEl = document.getElementById("wSubtitle");
  const metaEl = document.getElementById("wMeta");

  const primary = state.lang === "ar" ? w.ar : w.fr;
  const secondary = state.lang === "ar" ? w.fr : w.ar;
  const lawClass = w.yr >= 2026 ? "tag-2026" : w.yr >= 2019 ? "tag-2019" : "tag-1984";
  const lawLabel = w.yr >= 2026 ? t("law2026") : w.yr >= 2019 ? t("law2019") : t("law1984");

  titleEl.textContent = `${w.code} — ${primary}`;
  subEl.innerHTML = `
    <span>${escapeHtml(secondary)}</span>
    <span class="cohort-tag ${lawClass}">${escapeHtml(lawLabel)}</span>
  `;

  metaEl.innerHTML = `
    <div class="meta-item"><small>${t("metaTel")}</small><strong>${escapeHtml(w.tel)}</strong></div>
    <div class="meta-item"><small>${t("metaCP")}</small><strong>${escapeHtml(w.cp)}xxx</strong></div>
    <div class="meta-item"><small>${t("metaLineage")}</small><strong>W69: ${w.code} · W58: ${pad2(w.w58)} · W48: ${pad2(w.w48)}</strong></div>
    <div class="meta-item"><small>${t("metaSplit")}</small><strong>${w.dc} ${t("tabDairas")} · ${w.cc} ${t("tabCommunes")} · ${w.pc} ${t("thPostes")}</strong></div>
  `;
}

function populateDairaFilter(w) {
  const sel = document.getElementById("dairaFilter");
  sel.innerHTML =
    `<option value="">${t("allDairas")} (${w.dc})</option>` +
    w.dairas
      .map((d) => `<option value="${escapeHtml(d[1])}">${escapeHtml(state.lang === "ar" ? d[2] : d[1])} (${d[4]})</option>`)
      .join("");
}

function renderCommunesTable() {
  const w = wilayaById.get(state.currentWilayaId);
  if (!w) return;
  const dairaVal = document.getElementById("dairaFilter").value;
  const q = document.getElementById("communeFilter").value.trim().toLowerCase();
  const tbody = document.getElementById("communesBody");

  const filtered = w.communes.filter((c) => {
    if (dairaVal && c[3] !== dairaVal) return false;
    if (!q) return true;
    return (
      c[1].toLowerCase().includes(q) ||
      c[2].includes(q) ||
      c[3].toLowerCase().includes(q) ||
      c[5].includes(q)
    );
  });

  if (!filtered.length) {
    tbody.innerHTML = `<tr><td colspan="6" style="text-align:center;color:var(--muted);padding:1rem;">${t("noRows")}</td></tr>`;
    return;
  }

  tbody.innerHTML = filtered
    .map((c) => {
      const name = state.lang === "ar" ? c[2] : c[1];
      const subName = state.lang === "ar" ? c[1] : c[2];
      const daira = state.lang === "ar" ? c[4] : c[3];
      const isHl = state.highlightedCommuneId === c[0];
      return `
        <tr class="${isHl ? "row-highlight" : ""}" data-cid="${c[0]}">
          <td><strong>${escapeHtml(name)}</strong><div style="font-size:.72rem;color:var(--muted)">${escapeHtml(subName)}</div></td>
          <td>${escapeHtml(daira)}</td>
          <td><span class="cp-pill">${escapeHtml(c[5])}</span></td>
          <td class="gps-cell">${c[6] != null ? `${c[6]}, ${c[7]}` : "—"}</td>
          <td>${c[8]}</td>
          <td><button class="pin-btn" data-fly-commune="${c[0]}" type="button" title="Voir sur la carte GIS">📍</button></td>
        </tr>
      `;
    })
    .join("");
}

function renderPostesTable() {
  const tbody = document.getElementById("postesBody");
  if (!state.postOfficesLoaded) {
    tbody.innerHTML = `<tr><td colspan="5" style="text-align:center;color:var(--muted);padding:1rem;">Chargement...</td></tr>`;
    return;
  }

  const list = state.postOfficesByWilaya.get(state.currentWilayaId) || [];
  const q = document.getElementById("posteFilter").value.trim().toLowerCase();

  const filtered = list.filter((po) => {
    if (!q) return true;
    return (
      po.cp.includes(q) ||
      po.fr.toLowerCase().includes(q) ||
      po.ar.includes(q) ||
      po.cFr.toLowerCase().includes(q) ||
      po.addr.toLowerCase().includes(q)
    );
  });

  if (!filtered.length) {
    tbody.innerHTML = `<tr><td colspan="5" style="text-align:center;color:var(--muted);padding:1rem;">${t("noRows")}</td></tr>`;
    return;
  }

  tbody.innerHTML = filtered
    .map((po, idx) => {
      const isHl = state.highlightedPostCp === po.cp;
      const comm = state.lang === "ar" && po.cAr ? po.cAr : po.cFr;
      return `
        <tr class="${isHl ? "row-highlight" : ""}">
          <td><span class="cp-pill">${escapeHtml(po.cp)}</span></td>
          <td>
            <strong>${escapeHtml(state.lang === "ar" && po.ar ? po.ar : po.fr)}</strong>
            ${po.ar && state.lang === "fr" ? `<div style="font-size:.72rem;color:var(--muted)" dir="rtl">${escapeHtml(po.ar)}</div>` : ""}
          </td>
          <td>${po.classe ? `<span class="class-pill">${escapeHtml(po.classe)}</span>` : "—"}</td>
          <td style="font-size:.76rem;color:var(--text-soft)">${escapeHtml(comm)}${po.addr ? `<div style="font-size:.7rem;color:var(--muted)">${escapeHtml(po.addr)}</div>` : ""}</td>
          <td><button class="pin-btn" data-fly-post="${escapeHtml(po.cp)}" type="button" title="Voir sur la carte GIS">📍</button></td>
        </tr>
      `;
    })
    .join("");
}

function renderDairasTable() {
  const w = wilayaById.get(state.currentWilayaId);
  if (!w) return;
  const tbody = document.getElementById("dairasBody");
  tbody.innerHTML = w.dairas
    .map((d) => `
      <tr class="clickable-row" data-jump-daira="${escapeHtml(d[1])}">
        <td><strong>${escapeHtml(d[1])}</strong></td>
        <td dir="rtl">${escapeHtml(d[2])}</td>
        <td><span class="class-pill">${escapeHtml(t("dairaTypes")[d[3]] || d[3])}</span></td>
        <td><strong>${d[4]}</strong></td>
      </tr>
    `)
    .join("");
}

function buildSnippet(w) {
  const apiBase = `${CDN_BASE}/api/v1`;
  const geoBase = `${CDN_BASE}/data/geojson`;
  if (state.snippetLang === "curl") {
    return `# Détail wilaya ${w.code} (${w.fr}) + daïras + communes
curl -s "${apiBase}/wilayas/${w.id}.json"

# Bureaux Algérie Poste de la wilaya ${w.code}
curl -s "${apiBase}/wilayas/${w.id}/postoffices.json"

# Limites GeoJSON des communes de la wilaya ${w.code}
curl -s "${geoBase}/communes/w${w.code}.geojson"`;
  }
  if (state.snippetLang === "python") {
    return `import requests

BASE = "${apiBase}"
wilaya = requests.get(f"{BASE}/wilayas/${w.id}.json").json()
postes = requests.get(f"{BASE}/wilayas/${w.id}/postoffices.json").json()
print(wilaya["nom_fr"], len(postes), "bureaux de poste")`;
  }
  if (state.snippetLang === "php") {
    return `<?php
$wilaya = json_decode(file_get_contents("${apiBase}/wilayas/${w.id}.json"), true);
$postes = json_decode(file_get_contents("${apiBase}/wilayas/${w.id}/postoffices.json"), true);
echo $wilaya['nom_fr'] . ' — ' . count($postes) . ' bureaux de poste';`;
  }
  return `// API REST Statique Algeria-Cities (CORS activé, sans clé API)
const BASE = "${apiBase}";

const wilaya = await fetch(\`\${BASE}/wilayas/${w.id}.json\`).then(r => r.json());
const postes = await fetch(\`\${BASE}/wilayas/${w.id}/postoffices.json\`).then(r => r.json());
const geojson = await fetch("${geoBase}/communes/w${w.code}.geojson").then(r => r.json());`;
}

function renderApiPanel() {
  const w = wilayaById.get(state.currentWilayaId);
  if (!w) return;
  document.getElementById("apiSnippet").textContent = buildSnippet(w);
  document.getElementById("apiLiveBox").hidden = true;

  const linksEl = document.getElementById("endpointLinks");
  const links = [
    { label: t("epWilayaDetail"), url: `${CDN_BASE}/api/v1/wilayas/${w.id}.json`, short: `api/v1/wilayas/${w.id}.json` },
    { label: t("epWilayaPostes"), url: `${CDN_BASE}/api/v1/wilayas/${w.id}/postoffices.json`, short: `api/v1/wilayas/${w.id}/postoffices.json` },
    { label: t("epCommunesGeo"), url: `${CDN_BASE}/data/geojson/communes/w${w.code}.geojson`, short: `data/geojson/communes/w${w.code}.geojson` },
    { label: t("epSearchIndex"), url: `${CDN_BASE}/api/v1/search-index.json`, short: `api/v1/search-index.json` },
  ];
  linksEl.innerHTML = links
    .map((l) => `
      <div class="ep-card">
        <span>${escapeHtml(l.label)}</span>
        <a href="${l.url}" target="_blank" rel="noopener">${escapeHtml(l.short)}</a>
      </div>
    `)
    .join("");
}

function setActiveTab(tabName) {
  state.activeTab = tabName;
  document.querySelectorAll(".tab-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.tab === tabName);
  });
  document.querySelectorAll(".tab-pane").forEach((p) => {
    p.classList.toggle("active", p.id === `pane-${tabName}`);
  });
}

// --- Global Search UI ---
function runGlobalSearch() {
  const input = document.getElementById("globalSearch");
  const dropdown = document.getElementById("searchDropdown");
  const clearBtn = document.getElementById("searchClear");
  const listEl = document.getElementById("searchResults");
  const q = input.value.trim();

  clearBtn.hidden = !q;
  if (!q) {
    dropdown.hidden = true;
    state.searchResults = [];
    return;
  }

  const results = state.searchEngine.search(q, { type: state.searchType, limit: 22 });
  state.searchResults = results;
  state.searchFocusIdx = -1;
  dropdown.hidden = false;

  if (!results.length) {
    listEl.innerHTML = `<li class="sr-empty">${t("noResults")}</li>`;
    return;
  }

  const labels = t("typeLabels");
  listEl.innerHTML = results
    .map((it, idx) => {
      const pillTxt = it.t === "w" ? it.wCode : labels[it.t];
      const primary = state.lang === "ar" && it.ar ? it.ar : it.fr;
      const secondary = state.lang === "ar" ? it.fr : (it.ar || "");
      const w = wilayaById.get(it.wid);
      const wLabel = w ? `${w.code} ${state.lang === "ar" ? w.ar : w.fr}` : `W${it.wCode}`;
      const context = it.t === "c" ? `${wLabel} · ${it.dFr || ""}` : it.t === "p" ? `${wLabel}${it.cFr ? ` · ${it.cFr}` : ""}` : wLabel;
      return `
        <li class="sr-item" data-sr-idx="${idx}">
          <span class="sr-badge sr-${it.t}">${escapeHtml(pillTxt)}</span>
          <div class="sr-main">
            <div class="sr-top">
              <strong>${escapeHtml(primary)}</strong>
              ${it.cp ? `<span class="sr-cp">${escapeHtml(it.cp)}</span>` : ""}
              ${it.t === "w" && it.yr >= 2026 ? `<span style="color:var(--amber)">★</span>` : ""}
            </div>
            <div class="sr-sub">
              <span>${escapeHtml(secondary)}</span>
              <span>${escapeHtml(context)}</span>
            </div>
          </div>
        </li>
      `;
    })
    .join("");
}

function chooseSearchItem(item) {
  if (!item) return;
  document.getElementById("searchDropdown").hidden = true;

  selectWilaya(item.wid);

  if (item.t === "d") {
    document.getElementById("dairaFilter").value = item.fr;
    setActiveTab("communes");
    renderCommunesTable();
  } else if (item.t === "c") {
    state.highlightedCommuneId = item.id;
    setActiveTab("communes");
    renderCommunesTable();
    if (state.mapMode === "gis" && item.lat != null) {
      flyGisToPoint({
        lat: item.lat,
        lng: item.lng,
        title: item.fr,
        ar: item.ar,
        cp: item.cp,
        meta: `Wilaya ${item.wCode} · ${item.dFr || ""}`,
        zoom: 12,
      });
    }
  } else if (item.t === "p") {
    state.highlightedPostCp = item.cp;
    setActiveTab("postes");
    document.getElementById("posteFilter").value = item.cp;
    renderPostesTable();
    if (item.lat != null) {
      flyGisToPoint({
        lat: item.lat,
        lng: item.lng,
        title: item.fr,
        ar: item.ar,
        cp: item.cp,
        meta: `Wilaya ${item.wCode}${item.cFr ? ` · ${item.cFr}` : ""}${item.addr ? ` — ${item.addr}` : ""}`,
        zoom: 14,
      });
    }
  }
}

// --- Traduction complète FR / AR (RTL) ---
function applyTranslations() {
  document.documentElement.lang = state.lang;
  document.documentElement.dir = state.lang === "ar" ? "rtl" : "ltr";
  document.getElementById("langBtn").textContent = state.lang === "ar" ? "Français (LTR)" : "العربية (RTL)";
  document.getElementById("globalSearch").placeholder = t("searchPlaceholder");
  document.getElementById("communeFilter").placeholder = t("communeFilterPh");
  document.getElementById("posteFilter").placeholder = t("posteFilterPh");

  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const key = el.dataset.i18n;
    if (typeof I18N[state.lang][key] === "string") {
      el.textContent = I18N[state.lang][key];
    }
  });

  renderLegend();
  const w = wilayaById.get(state.currentWilayaId);
  if (w) {
    renderInspectorHeader(w);
    const prevDaira = document.getElementById("dairaFilter").value;
    populateDairaFilter(w);
    document.getElementById("dairaFilter").value = prevDaira;
    renderCommunesTable();
    renderPostesTable();
    renderDairasTable();
    renderApiPanel();
  }
}

// --- Bindings Événements ---
function bindEvents() {
  // Global search
  const searchInput = document.getElementById("globalSearch");
  let timer;
  searchInput.addEventListener("input", () => {
    clearTimeout(timer);
    timer = setTimeout(runGlobalSearch, 45);
  });
  searchInput.addEventListener("focus", () => {
    if (searchInput.value.trim()) runGlobalSearch();
  });
  searchInput.addEventListener("keydown", (e) => {
    const items = document.querySelectorAll("#searchResults .sr-item");
    if (e.key === "Escape") {
      document.getElementById("searchDropdown").hidden = true;
      return;
    }
    if (!items.length) return;
    if (e.key === "ArrowDown") {
      e.preventDefault();
      state.searchFocusIdx = (state.searchFocusIdx + 1) % items.length;
      items.forEach((el, i) => el.classList.toggle("focused", i === state.searchFocusIdx));
      items[state.searchFocusIdx]?.scrollIntoView({ block: "nearest" });
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      state.searchFocusIdx = (state.searchFocusIdx - 1 + items.length) % items.length;
      items.forEach((el, i) => el.classList.toggle("focused", i === state.searchFocusIdx));
      items[state.searchFocusIdx]?.scrollIntoView({ block: "nearest" });
    } else if (e.key === "Enter") {
      e.preventDefault();
      const idx = state.searchFocusIdx >= 0 ? state.searchFocusIdx : 0;
      chooseSearchItem(state.searchResults[idx]);
    }
  });

  document.getElementById("searchClear").addEventListener("click", () => {
    searchInput.value = "";
    runGlobalSearch();
    searchInput.focus();
  });

  document.getElementById("searchResults").addEventListener("click", (e) => {
    const li = e.target.closest("[data-sr-idx]");
    if (li) chooseSearchItem(state.searchResults[Number(li.dataset.srIdx)]);
  });

  document.querySelectorAll(".sf-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".sf-pill").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.searchType = btn.dataset.type;
      runGlobalSearch();
    });
  });

  document.addEventListener("click", (e) => {
    if (!document.getElementById("searchWrap").contains(e.target)) {
      document.getElementById("searchDropdown").hidden = true;
    }
  });

  // Language & Theme toggles
  document.getElementById("langBtn").addEventListener("click", () => {
    state.lang = state.lang === "fr" ? "ar" : "fr";
    applyTranslations();
  });

  document.getElementById("themeBtn").addEventListener("click", () => {
    state.theme = state.theme === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", state.theme);
    document.getElementById("themeBtn").textContent = state.theme === "dark" ? "☀️" : "🌙";
    if (state.gisInitialized) {
      gisMap.removeLayer(gisActiveTile);
      gisActiveTile = gisTileLayers[state.theme].addTo(gisMap);
      if (gisWilayasLayer) gisWilayasLayer.setStyle(styleGisWilaya);
    }
  });

  // Map mode & thematic shading & cohort filters
  document.getElementById("modeSvgBtn").addEventListener("click", () => setMapMode("svg"));
  document.getElementById("modeGisBtn").addEventListener("click", () => setMapMode("gis"));
  document.getElementById("openInGisBtn").addEventListener("click", () => setMapMode("gis"));

  document.getElementById("colorModeSelect").addEventListener("change", (e) => {
    state.colorMode = e.target.value;
    updateSvgMapStyles();
    renderLegend();
    if (gisWilayasLayer) gisWilayasLayer.setStyle(styleGisWilaya);
  });

  document.querySelectorAll(".cohort-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".cohort-pill").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.cohortFilter = btn.dataset.cohort;
      updateSvgMapStyles();
      if (gisWilayasLayer) gisWilayasLayer.setStyle(styleGisWilaya);
    });
  });

  document.getElementById("gisTogglePosts").addEventListener("change", (e) => {
    state.gisShowPosts = e.target.checked;
    renderGisPostMarkers();
  });

  document.getElementById("gisResetBtn").addEventListener("click", () => {
    if (!state.gisInitialized) return;
    if (gisCommunesLayer) { gisMap.removeLayer(gisCommunesLayer); gisCommunesLayer = null; }
    if (gisPinMarker) { gisMap.removeLayer(gisPinMarker); gisPinMarker = null; }
    setGisStatus("");
    if (gisWilayasLayer && gisWilayasLayer.getBounds().isValid()) {
      gisMap.fitBounds(gisWilayasLayer.getBounds(), { padding: [18, 18] });
    } else {
      gisMap.setView([28.0339, 1.6596], 5);
    }
  });

  // Inspector Tabs
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => setActiveTab(btn.dataset.tab));
  });

  document.getElementById("dairaFilter").addEventListener("change", renderCommunesTable);
  document.getElementById("communeFilter").addEventListener("input", renderCommunesTable);
  document.getElementById("posteFilter").addEventListener("input", renderPostesTable);

  // Fly to Commune / Post office on GIS map
  document.getElementById("communesBody").addEventListener("click", (e) => {
    const btn = e.target.closest("[data-fly-commune]");
    if (!btn) return;
    const cid = Number(btn.dataset.flyCommune);
    const w = wilayaById.get(state.currentWilayaId);
    const c = w?.communes.find((x) => x[0] === cid);
    if (!c) return;
    flyGisToPoint({
      lat: c[6],
      lng: c[7],
      title: c[1],
      ar: c[2],
      cp: c[5],
      meta: `${w.code} ${w.fr} · ${c[3]}`,
      zoom: 12,
    });
  });

  document.getElementById("postesBody").addEventListener("click", (e) => {
    const btn = e.target.closest("[data-fly-post]");
    if (!btn) return;
    const cp = btn.dataset.flyPost;
    const list = state.postOfficesByWilaya.get(state.currentWilayaId) || [];
    const po = list.find((x) => x.cp === cp);
    if (!po) return;
    flyGisToPoint({
      lat: po.lat,
      lng: po.lng,
      title: po.fr,
      ar: po.ar,
      cp: po.cp,
      meta: `${po.cFr}${po.classe ? ` · ${po.classe}` : ""}${po.addr ? ` — ${po.addr}` : ""}`,
      zoom: 14,
    });
  });

  document.getElementById("dairasBody").addEventListener("click", (e) => {
    const tr = e.target.closest("[data-jump-daira]");
    if (!tr) return;
    document.getElementById("dairaFilter").value = tr.dataset.jumpDaira;
    setActiveTab("communes");
    renderCommunesTable();
  });

  // API Snippets & Live Tester
  document.querySelectorAll("[data-snippet]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("[data-snippet]").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.snippetLang = btn.dataset.snippet;
      const w = wilayaById.get(state.currentWilayaId);
      if (w) document.getElementById("apiSnippet").textContent = buildSnippet(w);
    });
  });

  document.getElementById("copySnippetBtn").addEventListener("click", (e) => {
    const txt = document.getElementById("apiSnippet").textContent;
    navigator.clipboard?.writeText(txt);
    const btn = e.currentTarget;
    btn.textContent = t("copiedBtn");
    setTimeout(() => { btn.textContent = t("copyBtn"); }, 1200);
  });

  document.getElementById("testApiBtn").addEventListener("click", async () => {
    const w = wilayaById.get(state.currentWilayaId);
    if (!w) return;
    const url = `${CDN_BASE}/api/v1/wilayas/${w.id}.json`;
    const box = document.getElementById("apiLiveBox");
    const pre = document.getElementById("apiLivePre");
    const urlEl = document.getElementById("apiLiveUrl");
    const stEl = document.getElementById("apiLiveStatus");

    box.hidden = false;
    urlEl.textContent = `GET api/v1/wilayas/${w.id}.json`;
    stEl.textContent = "...";
    pre.textContent = "Loading...";

    try {
      const t0 = performance.now();
      const res = await fetch(url);
      const ms = Math.round(performance.now() - t0);
      const data = await res.json();
      stEl.textContent = `HTTP ${res.status} · ${ms} ms`;
      pre.textContent = JSON.stringify(data, null, 2).slice(0, 3500) + "\n...";
    } catch (err) {
      stEl.textContent = "Error";
      pre.textContent = String(err);
    }
  });
}

// --- Démarrage ---
window.addEventListener("DOMContentLoaded", () => {
  indexCoreEntities();
  initSvgInteractions();
  bindEvents();
  renderLegend();
  selectWilaya(16);
  // Charger les 3 907 bureaux Algérie Poste en arrière-plan (same-origin)
  loadPostOfficesData();
});
