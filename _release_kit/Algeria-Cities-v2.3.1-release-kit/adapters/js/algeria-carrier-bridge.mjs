/**
 * Algeria-Cities Carrier Bridge (ES Module, zero dependencies)
 * Normalizes FR/AR names + aliases, resolves 69 <-> 58 <-> 48 wilaya lineage,
 * and returns authoritative Algérie Poste principal postal codes (is_principal).
 *
 * Compatible with Yalidine, ZR Express, Maystro Delivery, Noest & WooCommerce checkouts.
 */

const TATWEEL_RE = /\u0640+/g;
const DIACRITICS_AR_RE = /[\u064B-\u065F\u0670]/g;
const PUNCT_RE = /['’`"()\[\]{}.,;/\\_-]+/g;

/**
 * Normalize French or Arabic administrative names for reliable fuzzy/carrier matching.
 * @param {string} input
 * @returns {string}
 */
export function normalizeName(input) {
  if (!input) return "";
  return String(input)
    .normalize("NFKD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(TATWEEL_RE, "")
    .replace(DIACRITICS_AR_RE, "")
    .replace(/[أإآٱ]/g, "ا")
    .replace(/ة/g, "ه")
    .replace(/ى/g, "ي")
    .replace(/ؤ/g, "و")
    .replace(/ئ/g, "ي")
    .replace(/\bou\b/gi, "o")
    .replace(PUNCT_RE, " ")
    .replace(/\s+/g, " ")
    .trim()
    .toLowerCase();
}

function pick(obj, ...keys) {
  for (const key of keys) {
    if (obj && obj[key] !== undefined && obj[key] !== null) return obj[key];
  }
  return null;
}

export class AlgeriaCarrierBridge {
  /**
   * @param {{ wilayas?: Array, dairas?: Array, communes?: Array, postOffices?: Array, aliases?: Record<string, number> }} dataset
   */
  constructor({ wilayas = [], dairas = [], communes = [], postOffices = [], aliases = {} } = {}) {
    this.wilayas = wilayas;
    this.dairas = dairas;
    this.communes = communes;
    this.postOffices = postOffices;

    this.wilayaById = new Map();
    this.wilayaLookup = new Map();
    this.dairaById = new Map();
    this.communeById = new Map();
    this.principalPostalByCommune = new Map();

    for (const w of wilayas) {
      const id = Number(pick(w, "id", "code"));
      if (!Number.isFinite(id)) continue;
      this.wilayaById.set(id, w);
      this.wilayaLookup.set(String(id), id);
      this.wilayaLookup.set(String(id).padStart(2, "0"), id);
      for (const candidate of [pick(w, "nom_fr", "name_fr"), pick(w, "nom_ar", "name_ar"), ...(w.aliases || [])]) {
        const key = normalizeName(candidate);
        if (key) this.wilayaLookup.set(key, id);
      }
    }

    const defaultAliases = {
      "el menia": 58,
      "el meniaa": 58,
      "el goleah": 58,
      "el golea": 58,
      "in salah": 53,
      "ain salah": 53,
      "in guezzam": 54,
      "ain guezzam": 54,
      "el mghair": 57,
      "el meghaier": 57,
      "el m ghaier": 57,
      "ain oussera": 65,
      "ain ouessara": 65,
      "bou saada": 68,
      "boussaada": 68,
      "bousaada": 68,
      "tamanrasset": 11,
      "tamenghasset": 11,
      "algiers": 16,
      "alger": 16,
      "bordj bou arreridj": 34,
      "bba": 34,
      "sidi bel abbes": 22,
      "sba": 22,
      "oum el bouaghi": 4,
      "oeb": 4,
      ...aliases,
    };
    for (const [alias, id] of Object.entries(defaultAliases)) {
      if (this.wilayaById.has(Number(id))) {
        this.wilayaLookup.set(normalizeName(alias), Number(id));
      }
    }

    for (const d of dairas) {
      const id = Number(pick(d, "id"));
      if (Number.isFinite(id)) this.dairaById.set(id, d);
    }

    for (const c of communes) {
      const id = Number(pick(c, "id"));
      if (!Number.isFinite(id)) continue;
      this.communeById.set(id, c);
      const cp = pick(c, "code_postal");
      if (cp) this.principalPostalByCommune.set(id, String(cp));
    }

    for (const office of postOffices) {
      const cid = Number(pick(office, "id_commune", "commune_id"));
      const cp = pick(office, "code_postal");
      if (Number.isFinite(cid) && cp && office.is_principal === true) {
        this.principalPostalByCommune.set(cid, String(cp));
      }
    }
  }

  /**
   * Resolve a wilaya name/code/alias and optionally project onto a 69/58/48 carrier scheme.
   * @param {string|number} query
   * @param {{ targetScheme?: 69|58|48 }} [options]
   */
  resolveWilaya(query, { targetScheme = 69 } = {}) {
    const raw = String(query ?? "").trim();
    if (!raw) return null;

    let id = null;
    if (/^\d{1,2}$/.test(raw)) {
      const num = Number(raw);
      if (this.wilayaById.has(num)) id = num;
    }
    if (id === null) {
      const key = normalizeName(raw);
      if (this.wilayaLookup.has(key)) id = this.wilayaLookup.get(key);
    }
    if (id === null) return null;

    const w = this.wilayaById.get(id);
    let mappedId = id;
    if (targetScheme === 58) mappedId = Number(pick(w, "wilaya_code_58") ?? id);
    if (targetScheme === 48) mappedId = Number(pick(w, "wilaya_code_48") ?? id);
    const mapped = this.wilayaById.get(mappedId) || w;

    return {
      official_id_69: id,
      target_scheme: targetScheme,
      carrier_wilaya_id: mappedId,
      fallback_applied: mappedId !== id,
      nom_fr: pick(w, "nom_fr", "name_fr"),
      nom_ar: pick(w, "nom_ar", "name_ar"),
      carrier_nom_fr: pick(mapped, "nom_fr", "name_fr"),
      carrier_nom_ar: pick(mapped, "nom_ar", "name_ar"),
      code_postal_prefixe: pick(w, "code_postal_prefixe"),
      indicatif_tel: pick(w, "indicatif_tel"),
    };
  }

  /**
   * Return the principal 5-digit Algérie Poste postal code for a commune ID (or null for Larbaa 0561).
   * @param {number|string} communeId
   * @returns {string|null}
   */
  getPrincipalPostalCode(communeId) {
    const id = Number(communeId);
    return this.principalPostalByCommune.has(id) ? this.principalPostalByCommune.get(id) : null;
  }

  /**
   * Resolve carrier payload for checkout (e.g., Yalidine / ZR Express / Maystro / Noest).
   * @param {{ wilaya: string|number, commune: string, carrier?: string, scheme?: 69|58|48 }} order
   */
  mapCheckoutAddress({ wilaya, commune, carrier = "generic", scheme = 58 }) {
    const w = this.resolveWilaya(wilaya, { targetScheme: scheme });
    if (!w) {
      return { matched: false, carrier, reason: "wilaya_not_found", input_wilaya: wilaya, input_commune: commune };
    }
    const targetCommune = normalizeName(commune);
    const matchedCommune = this.communes.find((c) => {
      const did = Number(pick(c, "id_daira", "daira_id"));
      const d = this.dairaById.get(did);
      const wid = d ? Number(pick(d, "id_wilaya", "wilaya_id")) : null;
      if (wid !== w.official_id_69) return false;
      const candidates = [pick(c, "nom_fr", "name_fr"), pick(c, "nom_ar", "name_ar"), ...(c.aliases || [])];
      return candidates.some((name) => normalizeName(name) === targetCommune);
    });

    if (!matchedCommune) {
      return {
        matched: false,
        carrier,
        reason: "commune_not_found_in_wilaya",
        wilaya: w,
        input_commune: commune,
      };
    }

    const cid = Number(pick(matchedCommune, "id"));
    return {
      matched: true,
      carrier,
      wilaya: w,
      commune: {
        id: cid,
        code_commune: pick(matchedCommune, "code_commune"),
        nom_fr: pick(matchedCommune, "nom_fr", "name_fr"),
        nom_ar: pick(matchedCommune, "nom_ar", "name_ar"),
        code_postal_principal: this.getPrincipalPostalCode(cid),
      },
    };
  }
}
