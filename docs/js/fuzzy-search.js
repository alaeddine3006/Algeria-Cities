/**
 * Algeria-Cities — Moteur de recherche floue côté client (zéro dépendance).
 * Compatible FR (accents, tirets, élisions), AR (tashkeel, أ/إ/آ→ا, ة→ه, ى→ي),
 * codes wilaya (01..69) et codes postaux Algérie Poste (5 chiffres).
 */

const ARABIC_DIACRITICS_RE = /[\u064B-\u065F\u0670\u0640]/g;
const ARABIC_NORM_MAP = {
  "أ": "ا",
  "إ": "ا",
  "آ": "ا",
  "ٱ": "ا",
  "ة": "ه",
  "ى": "ي",
  "ؤ": "و",
  "ئ": "ي",
};

const TYPE_PRIORITY = { w: 40, d: 25, c: 15, p: 5 };

export function normalizeLatin(str = "") {
  return String(str)
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9\s]+/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

export function normalizeArabic(str = "") {
  return String(str)
    .replace(ARABIC_DIACRITICS_RE, "")
    .replace(/[أإآٱةىؤئ]/g, (ch) => ARABIC_NORM_MAP[ch] || ch)
    .replace(/[()\[\]{}«»"'.,;:!?/\-_]+/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

export function normalizeQuery(raw = "") {
  const trimmed = String(raw).trim();
  if (!trimmed) return { text: "", isArabic: false, isNumeric: false };
  const isArabic = /[\u0600-\u06FF]/.test(trimmed);
  const isNumeric = /^\d+$/.test(trimmed);
  const text = isArabic ? normalizeArabic(trimmed) : normalizeLatin(trimmed);
  return { text, isArabic, isNumeric };
}

/**
 * Distance de Levenshtein bornée (retourne maxDist + 1 dès dépassement pour rester < 5 ms).
 */
function boundedLevenshtein(a, b, maxDist = 2) {
  const la = a.length;
  const lb = b.length;
  if (Math.abs(la - lb) > maxDist) return maxDist + 1;
  if (a === b) return 0;

  let prev = new Array(lb + 1);
  let curr = new Array(lb + 1);
  for (let j = 0; j <= lb; j++) prev[j] = j;

  for (let i = 1; i <= la; i++) {
    curr[0] = i;
    let rowMin = curr[0];
    const ca = a.charCodeAt(i - 1);
    for (let j = 1; j <= lb; j++) {
      const cost = ca === b.charCodeAt(j - 1) ? 0 : 1;
      const val = Math.min(
        prev[j] + 1,
        curr[j - 1] + 1,
        prev[j - 1] + cost
      );
      curr[j] = val;
      if (val < rowMin) rowMin = val;
    }
    if (rowMin > maxDist) return maxDist + 1;
    [prev, curr] = [curr, prev];
  }
  return prev[lb];
}

export class AlgeriaFuzzySearch {
  constructor(items = []) {
    this.setItems(items);
  }

  setItems(items = []) {
    this.items = items.map((item) => {
      const keyStr = item.k || `${normalizeLatin(item.fr)}|${normalizeArabic(item.ar)}`;
      const segments = keyStr.split("|").filter(Boolean);
      const words = Array.from(
        new Set(segments.flatMap((seg) => seg.split(" ")).filter((w) => w.length >= 2))
      );
      return {
        ...item,
        _segments: segments,
        _words: words,
        _joined: ` ${segments.join(" ")} `,
      };
    });
  }

  /**
   * Recherche instantanée avec scoring hiérarchique.
   * @param {string} rawQuery
   * @param {{ type?: 'all'|'w'|'d'|'c'|'p', wilaya?: string, limit?: number }} options
   */
  search(rawQuery, options = {}) {
    const { type = "all", wilaya = "", limit = 15 } = options;
    const { text, isNumeric } = normalizeQuery(rawQuery);

    if (!text) {
      // Par défaut sans requête : renvoyer les premières wilayas (ou éléments filtrés)
      return this.items
        .filter((it) => (type === "all" ? it.t === "w" : it.t === type))
        .filter((it) => (!wilaya || it.w === wilaya))
        .slice(0, limit);
    }

    const qTokens = text.split(" ").filter(Boolean);
    const maxDist = text.length >= 6 ? 2 : text.length >= 4 ? 1 : 0;
    const scored = [];

    for (let idx = 0; idx < this.items.length; idx++) {
      const item = this.items[idx];
      if (type !== "all" && item.t !== type) continue;
      if (wilaya && item.w !== wilaya) continue;

      let score = 0;

      // 1. Correspondance exacte code postal ou code wilaya
      if (isNumeric) {
        if (item.cp && item.cp === text) {
          score = 1100;
        } else if (item.t === "w" && (item.w === text.padStart(2, "0") || String(Number(item.w)) === text)) {
          score = 1050;
        } else if (item.cp && item.cp.startsWith(text)) {
          score = 800 - (item.cp.length - text.length) * 10;
        } else if (item.cc && item.cc.startsWith(text)) {
          score = 720;
        }
      }

      // 2. Correspondance exacte / préfixe / sous-chaîne sur segments normalisés
      if (score === 0) {
        for (let s = 0; s < item._segments.length; s++) {
          const seg = item._segments[s];
          if (seg === text) {
            score = Math.max(score, 950);
            break;
          }
          if (seg.startsWith(text)) {
            score = Math.max(score, 780 - Math.min(80, seg.length - text.length));
          } else if (seg.includes(` ${text}`)) {
            score = Math.max(score, 660);
          } else if (seg.includes(text)) {
            score = Math.max(score, 540);
          }
        }
      }

      // 3. Requête multi-mots (ex: "batna fesdis", "ain oussera")
      if (score === 0 && qTokens.length > 1) {
        let allMatched = true;
        for (const qt of qTokens) {
          if (!item._joined.includes(qt)) {
            allMatched = false;
            break;
          }
        }
        if (allMatched) score = 480;
      }

      // 4. Tolérance aux fautes de frappe (Levenshtein borné sur mots-clés)
      if (score === 0 && maxDist > 0 && !isNumeric) {
        let bestDist = maxDist + 1;
        for (let w = 0; w < item._words.length; w++) {
          const word = item._words[w];
          // Comparaison rapide sur préfixe ou mot complet
          const candidate = word.length > text.length + 1 ? word.slice(0, text.length + 1) : word;
          const d = boundedLevenshtein(text, candidate, maxDist);
          if (d < bestDist) {
            bestDist = d;
            if (bestDist === 1) break;
          }
        }
        if (bestDist <= maxDist) {
          score = bestDist === 1 ? 360 : 240;
        }
      }

      if (score > 0) {
        scored.push({
          item,
          score: score + (TYPE_PRIORITY[item.t] || 0),
        });
      }
    }

    scored.sort((a, b) => b.score - a.score || a.item.fr.localeCompare(b.item.fr, "fr"));
    return scored.slice(0, limit).map((s) => s.item);
  }
}
