#!/usr/bin/env python3
"""
Utilitaires de normalisation linguistique (FR / AR) et gestion des alias
pour l'index de recherche floue d'Algeria-Cities (stdlib Python 3 uniquement).
"""

import re
import unicodedata
from typing import Iterable, List, Optional

# Diacritiques arabes (tashkeel) + tatweel (ـ)
ARABIC_DIACRITICS_RE = re.compile(r"[\u064B-\u065F\u0670\u0640]")
ARABIC_CHAR_MAP = str.maketrans({
    "أ": "ا",
    "إ": "ا",
    "آ": "ا",
    "ٱ": "ا",
    "ة": "ه",
    "ى": "ي",
    "ؤ": "و",
    "ئ": "ي",
})

NON_ALNUM_LATIN_RE = re.compile(r"[^a-z0-9\s]+")
MULTISPACE_RE = re.compile(r"\s+")

# Alias courants (noms usuels, variantes orthographiques, translittérations)
# Clé = forme normalisée du nom français
COMMON_ALIASES = {
    "alger": ["algiers", "dzayer", "el djazair", "algerie"],
    "oran": ["wahran"],
    "constantine": ["qacentina", "cirta", "ksantina"],
    "bejaia": ["bgayet", "bougie", "vgayet"],
    "tizi ouzou": ["tizi", "tizi wezzu"],
    "tamanrasset": ["tamanghasset", "tam"],
    "tlemcen": ["tilimsen"],
    "annaba": ["bona", "bone"],
    "setif": ["stif"],
    "batna": ["aures", "tbatent"],
    "ghardaia": ["mzab", "taghardayt"],
    "el oued": ["souf", "oued souf"],
    "bordj bou arreridj": ["bba", "bordj"],
    "sidi bel abbes": ["sba", "bel abbes"],
    "oum el bouaghi": ["oeb"],
    "souk ahras": ["tagaste"],
    "el tarf": ["taref", "el taref"],
    "ain temouchent": ["temouchent"],
    "ain defla": ["defla"],
    "bou saada": ["boussaada", "bousaada"],
    "boussaada": ["bou saada", "bousaada"],
    "ain ouessara": ["ain oussera", "oussera", "ouessara"],
    "ain oussera": ["ain ouessara", "oussera", "ouessara"],
    "el m ghair": ["el mghair", "mghair", "el meghaier"],
    "el meniaa": ["el menia", "menia", "el golea"],
    "el menia": ["el meniaa", "menia", "el golea"],
    "bordj badji mokhtar": ["bbm"],
    "ouled djellal": ["djellal"],
    "beni abbes": ["bani abbes"],
    "in salah": ["ain salah"],
    "in guezzam": ["ain guezzam"],
    "el abiodh sidi cheikh": ["labiodh", "sidi cheikh"],
    "ksar el boukhari": ["boukhari", "boghari"],
    "ksar chellala": ["chellala"],
    "bir el ater": ["birelater"],
    "l arbaa": ["larbaa", "arbaa"],
    "l arbaa nath irathen": ["larbaa nath irathen", "lni"],
}


def strip_accents(text: str) -> str:
    nfkd = unicodedata.normalize("NFD", text)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def normalize_latin(text: Optional[str]) -> str:
    """Normalise une chaîne latine : minuscules, sans accents, tirets/apostrophes -> espaces."""
    if not text:
        return ""
    cleaned = strip_accents(str(text)).lower()
    # Remplacer ponctuation, tirets, apostrophes, parenthèses par espace
    cleaned = NON_ALNUM_LATIN_RE.sub(" ", cleaned)
    return MULTISPACE_RE.sub(" ", cleaned).strip()


def normalize_arabic(text: Optional[str]) -> str:
    """Normalise une chaîne arabe : supprime tashkeel/tatweel et unifie أ/إ/آ, ة, ى."""
    if not text:
        return ""
    cleaned = ARABIC_DIACRITICS_RE.sub("", str(text))
    cleaned = cleaned.translate(ARABIC_CHAR_MAP)
    cleaned = re.sub(r"[()\[\]{}«»\"'.,;:!?/\-_]+", " ", cleaned)
    return MULTISPACE_RE.sub(" ", cleaned).strip()


def compact_elisions(norm_latin: str) -> List[str]:
    """
    Génère des variantes sans espace après l'article élidé (ex. "l arbaa" -> "larbaa",
    "d alger" -> "dalger", "el oued" -> "eloued") pour faciliter la recherche rapide.
    """
    variants: List[str] = []
    if not norm_latin:
        return variants
    # "l arbaa" -> "larbaa", "m sila" -> "msila", "z barbar" -> "zbarbar"
    collapsed_single = re.sub(r"\b([a-z])\s+([a-z])", r"\1\2", norm_latin)
    if collapsed_single != norm_latin:
        variants.append(collapsed_single)
    # "el oued" -> "eloued"
    if norm_latin.startswith("el "):
        variants.append("el" + norm_latin[3:])
    return variants


def build_search_key(
    nom_fr: Optional[str] = "",
    nom_ar: Optional[str] = "",
    codes: Iterable[Optional[str]] = (),
    extra_aliases: Iterable[Optional[str]] = (),
) -> str:
    """
    Construit une chaîne de recherche compacte, dédupliquée et normalisée
    combinant FR, variantes d'élision, AR normalisé, codes et alias courants.
    """
    tokens: List[str] = []
    seen = set()

    def push(val: str) -> None:
        v = val.strip()
        if v and v not in seen:
            seen.add(v)
            tokens.append(v)

    fr_norm = normalize_latin(nom_fr)
    ar_norm = normalize_arabic(nom_ar)

    if fr_norm:
        push(fr_norm)
        for v in compact_elisions(fr_norm):
            push(v)
        # Ajouter les alias connus
        for alias in COMMON_ALIASES.get(fr_norm, []):
            push(normalize_latin(alias))

    if ar_norm:
        push(ar_norm)
        # Variante arabe sans préfixe ال sur le premier mot pour faciliter la frappe
        if ar_norm.startswith("ال") and len(ar_norm) > 3:
            push(ar_norm[2:])

    for code in codes:
        if code is not None:
            c = str(code).strip().lower()
            if c:
                push(c)

    for alias in extra_aliases:
        if alias:
            a_lat = normalize_latin(alias)
            if a_lat:
                push(a_lat)
            else:
                a_ar = normalize_arabic(alias)
                if a_ar:
                    push(a_ar)

    return "|".join(tokens)
