/**
 * Algeria-Cities v2.3.0 — Moteur de recherche floue côté client (zéro dépendance)
 * Supporte : Français (accents, tirets, élisions), Arabe (tashkeel, أ/إ/آ→ا, ة→ه, ى→ي),
 * alias courants algériens, codes wilaya (01..69), codes postaux (5 chiffres) et fautes de frappe.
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

const COMMON_ALIASES = {
  "alger": ["algiers", "dzayer", "el djazair"],
  "oran": ["wahran"],
  "constantine": ["qacentina", "cirta", "ksantina"],
  "bejaia": ["bgayet", "bougie"],
  "tizi ouzou": ["tizi"],
  "tamanrasset": ["tamanghasset", "tam"],
  "batna": ["aures", "tbatent"],
  "setif": ["stif"],
  "bordj bou arreridj": ["bba", "bordj"],
  "sidi bel abbes": ["sba", "bel abbes"],
  "oum el bouaghi": ["oeb"],
  "el oued": ["souf", "oued souf"],
  "ghardaia": ["mzab"],
  "bou saada": ["boussaada", "bousaada"],
  "ain ouessara": ["ain oussera", "oussera", "ouessara"],
  "el meghaier": ["el mghair", "mghair", "meghaier"],
  "el menia": ["el meniaa", "menia", "el golea"],
  "bordj badji mokhtar": ["bbm"],
  "ain salah": ["in salah"],
  "ain guezzam": ["in guezzam"],
  "el abiodh sidi cheikh": ["labiodh", "sidi cheikh"],
  "ksar el boukhari": ["boukhari", "boghari"],
  "ksar chellala": ["chellala"],
  "bir el ater": ["birelater"],
  "larbaa": ["l arbaa", "arbaa"],
};

const TYPE_PRIORITY = { w: 45, d: 28, c: 18, p: 8 };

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

function buildKeySegments(item) {
  const set = new Set();
  const push = (val) => {
    const v = String(val || "").trim();
    if (v) set.add(v);
  };

  const fr = normalizeLatin(item.fr);
  const ar = normalizeArabic(item.ar);

  if (fr) {
    push(fr);
    const collapsed = fr.replace(/\b([a-z])\s+([a-z])/g, "$1$2");
    if (collapsed !== fr) push(collapsed);
    if (fr.startsWith("el ")) push("el" + fr.slice(3));
    const aliases = COMMON_ALIASES[fr];
    if (aliases) aliases.forEach((a) => push(normalizeLatin(a)));
  }

  if (ar) {
    push(ar);
    if (ar.startsWith("ال") && ar.length > 3) push(ar.slice(2));
  }

  if (item.cp && item.cp !== "—") push(String(item.cp).toLowerCase());
  if (item.wCode) {
    push(item.wCode);
    push(String(Number(item.wCode)));
  }
  if (item.extra) {
    const exFr = normalizeLatin(item.extra);
    if (exFr) push(exFr);
  }

  return Array.from(set);
}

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
    let rowMin = i;
    const ca = a.charCodeAt(i - 1);
    for (let j = 1; j <= lb; j++) {
      const cost = ca === b.charCodeAt(j - 1) ? 0 : 1;
      const val = Math.min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost);
      curr[j] = val;
      if (val < rowMin) rowMin = val;
    }
    if (rowMin > maxDist) return maxDist + 1;
    [prev, curr] = [curr, prev];
  }
  return prev[lb];
}

export class AlgeriaFuzzySearch {
  constructor() {
    this.items = [];
  }

  addItems(rawItems) {
    for (let i = 0; i < rawItems.length; i++) {
      const item = rawItems[i];
      const segments = buildKeySegments(item);
      const words = Array.from(
        new Set(segments.flatMap((seg) => seg.split(" ")).filter((w) => w.length >= 2))
      );
      this.items.push({
        ...item,
        _segments: segments,
        _words: words,
        _joined: ` ${segments.join(" ")} `,
      });
    }
  }

  search(rawQuery, { type = "all", limit = 20 } = {}) {
    const { text, isNumeric } = normalizeQuery(rawQuery);
    if (!text) return [];

    const qTokens = text.split(" ").filter(Boolean);
    const maxDist = text.length >= 6 ? 2 : text.length >= 4 ? 1 : 0;
    const scored = [];

    for (let idx = 0; idx < this.items.length; idx++) {
      const item = this.items[idx];
      if (type !== "all" && item.t !== type) continue;

      let score = 0;

      if (isNumeric) {
        if (item.cp && item.cp === text) {
          score = item.t === "p" ? 1150 : 1120;
        } else if (item.t === "w" && (item.wCode === text.padStart(2, "0") || String(item.wid) === text)) {
          score = 1080;
        } else if (item.cp && item.cp.startsWith(text)) {
          score = 820 - (item.cp.length - text.length) * 10;
        }
      }

      if (score === 0) {
        for (let s = 0; s < item._segments.length; s++) {
          const seg = item._segments[s];
          if (seg === text) {
            score = Math.max(score, 960);
            break;
          }
          if (seg.startsWith(text)) {
            score = Math.max(score, 800 - Math.min(90, seg.length - text.length));
          } else if (seg.includes(` ${text}`)) {
            score = Math.max(score, 680);
          } else if (seg.includes(text)) {
            score = Math.max(score, 540);
          }
        }
      }

      if (score === 0 && qTokens.length > 1) {
        let allMatched = true;
        for (let t = 0; t < qTokens.length; t++) {
          if (!item._joined.includes(qTokens[t])) {
            allMatched = false;
            break;
          }
        }
        if (allMatched) score = 500;
      }

      if (score === 0 && maxDist > 0 && !isNumeric) {
        let bestDist = maxDist + 1;
        for (let w = 0; w < item._words.length; w++) {
          const word = item._words[w];
          const cand = word.length > text.length + 1 ? word.slice(0, text.length + 1) : word;
          const d = boundedLevenshtein(text, cand, maxDist);
          if (d < bestDist) {
            bestDist = d;
            if (bestDist === 1) break;
          }
        }
        if (bestDist <= maxDist) {
          score = bestDist === 1 ? 370 : 250;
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
