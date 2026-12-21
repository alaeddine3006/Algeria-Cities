#!/usr/bin/env python3
"""Verify flagged commune coordinates against OpenStreetMap Nominatim (6-decimal WGS84 standard).

Features:
- Automatic parent-wilaya fallback for 2019 (49-58) and 2026 (59-69) wilayas.
- Arabic name + wilaya fallback and curated OSM spelling aliases for hard-to-match communes.
- Strict wilaya verification guard to prevent cross-wilaya homonym matches.
- Progressive CSV saving (flush after each row) and optional --insecure SSL bypass.
"""

import argparse
import csv
import json
import math
import re
import ssl
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

PARENT_WILAYA = {
    "49": ("Adrar", "أدرار"),
    "50": ("Adrar", "أدرار"),
    "51": ("Biskra", "بسكرة"),
    "52": ("Béchar", "بشار"),
    "53": ("Tamanrasset", "تمنراست"),
    "54": ("Tamanrasset", "تمنراست"),
    "55": ("Ouargla", "ورقلة"),
    "56": ("Illizi", "إليزي"),
    "57": ("El Oued", "الوادي"),
    "58": ("Ghardaïa", "غرداية"),
    "59": ("Laghouat", "الأغواط"),
    "60": ("Batna", "باتنة"),
    "61": ("Biskra", "بسكرة"),
    "62": ("Tébessa", "تبسة"),
    "63": ("Tlemcen", "تلمسان"),
    "64": ("Tiaret", "تيارت"),
    "65": ("Djelfa", "الجلفة"),
    "66": ("Djelfa", "الجلفة"),
    "67": ("Médéa", "المدية"),
    "68": ("M'Sila", "المسيلة"),
    "69": ("El Bayadh", "البيض"),
}

# Known OSM spelling variants for the 39 remaining communes
OSM_SPELLING_ALIASES = {
    "1492": ["Ouled Sidi Brahim, M'Sila", "أولاد سيدي إبراهيم, المسيلة"],
    "906": ["Oultem, M'Sila", "Oulteme, M'Sila", "ولتام, المسيلة"],
    "1314": ["Djeniene Bourezg, Naâma", "Djenien Bourezg, Naâma", "جنين بورزق, النعامة"],
    "957": ["Makdha, Mascara", "Makhda, Ghriss, Mascara", "ماقضة, معسكر"],
    "1358": ["Commune Zemmoura, Relizane", "Zemmoura, Daïra Zemmoura, Relizane", "زمورة, غليزان"],
    "900": ["Bouti Sayah, M'Sila", "بوطي السايح, المسيلة"],
    "1482": ["Bouira Lahdab, Djelfa", "بويرة الأحدب, الجلفة"],
    "821": ["Sidi Rabie, Médéa", "سيدي الربيع, المدية"],
    "1441": ["M'Rara, El Oued", "Mrara, El M'Ghair", "المرارة, المغير"],
    "1493": ["Sidi Ameur, M'Sila", "سيدي عامر, المسيلة"],
    "853": ["Chellalat El Adhaoura, Médéa", "شلالة العذاورة, المدية"],
    "913": ["Menaa, M'Sila", "مناعة, المسيلة"],
    "910": ["Bir Foda, M'Sila", "بئر الفضة, المسيلة"],
    "969": ["Nesmot, Mascara", "نسمط, معسكر"],
    "41": ["Abou El Hassan, Chlef", "أبو الحسن, الشلف"],
    "578": ["Kheiri Oued Adjoul, Jijel", "خيري واد عجول, جيجل"],
    "1030": ["El Anasser, Bordj Bou Arréridj", "العناصر, برج بوعريريج"],
    "1419": ["In Ghar, In Salah", "In Ghar, Tamanrasset", "عين غار, عين صالح"],
    "306": ["Abalessa, Tamanrasset", "أبلسة, تمنراست"],
    "560": ["Erraguene, Jijel", "أراقن سويسي, جيجل"],
    "1503": ["Maadid, M'Sila", "M'Cif, M'Sila", "مسيف, المسيلة"],
    "1484": ["Sidi Ladjel, Djelfa", "سيدي لعجال, الجلفة"],
    "596": ["Hammam Soukhna, Sétif", "حمام السخنة, سطيف"],
    "1491": ["Benzouh, M'Sila", "بن زوه, المسيلة"],
    "1501": ["El Houamed, M'Sila", "الحوامد, المسيلة"],
    "1483": ["Aïn Feka, Djelfa", "عين فقة, الجلفة"],
    "101": ["Lemsane, Batna", "لمسان, باتنة"],
    "1405": ["Besbes, Ouled Djellal", "El Besbes, Biskra", "البسباس, أولاد جلال"],
    "911": ["Sidi M'Hamed, M'Sila", "سيدي امحمد, المسيلة"],
    "1260": ["Oued Athmania, Mila", "وادي العثمانية, ميلة"],
    "1487": ["Birine, Djelfa", "البيرين, الجلفة"],
    "368": ["Sebaa Chioukh, Tlemcen", "سبعة شيوخ, تلمسان"],
    "303": ["Zbarbar, Bouira", "زبربر, البويرة"],
    "844": ["Ouled Maaref, Médéa", "أولاد معرف, المدية"],
    "238": ["Hammam Melouane, Blida", "حمام ملوان, البليدة"],
    "1025": ["El Hamadia, Bordj Bou Arréridj", "الحمادية, برج بوعريريج"],
    "518": ["Saoula, Alger", "السحاولة, الجزائر"],
    "166": ["Semaoun, Béjaïa", "سمعون, بجاية"],
    "1185": ["Hanancha, Souk Ahras", "الحنانشة, سوق أهراس"],
}
# Fix #1503 alias so it never queries Maadid
OSM_SPELLING_ALIASES["1503"] = ["M'Cif, M'Sila", "Mcif, M'Sila", "مسيف, المسيلة"]


def build_ssl_context(insecure: bool) -> ssl.SSLContext:
    if insecure:
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        return ctx
    try:
        import certifi  # type: ignore
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return ssl.create_default_context()


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def norm_txt(s: str) -> str:
    s = str(s or "").lower()
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9\u0600-\u06ff]+", " ", s).strip()


def matches_wilaya(display_name: str, wid: str, wilaya_fr: str) -> bool:
    dn = norm_txt(display_name)
    targets = [norm_txt(wilaya_fr)]
    if wid in PARENT_WILAYA:
        targets.extend([norm_txt(PARENT_WILAYA[wid][0]), norm_txt(PARENT_WILAYA[wid][1])])
    return any(t and t in dn for t in targets)


def fetch_nominatim(query: str, user_agent: str, ssl_ctx: ssl.SSLContext, wid: str, wilaya_fr: str) -> dict | None:
    params = urllib.parse.urlencode({
        "q": f"{query}, Algeria" if "algeria" not in query.lower() else query,
        "format": "jsonv2",
        "limit": 5,
        "countrycodes": "dz",
        "addressdetails": 1,
    })
    url = f"https://nominatim.openstreetmap.org/search?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": user_agent})
    with urllib.request.urlopen(req, timeout=20, context=ssl_ctx) as resp:
        hits = json.loads(resp.read().decode("utf-8"))
    if not hits:
        return None
    # Filter to hits matching the expected wilaya (or parent wilaya) first
    same_w = [h for h in hits if matches_wilaya(h.get("display_name", ""), wid, wilaya_fr)]
    for h in same_w:
        if h.get("category") in ("boundary", "place"):
            return h
    return same_w[0] if same_w else None


def query_with_fallbacks(row: dict, user_agent: str, ssl_ctx: ssl.SSLContext) -> tuple[dict | None, str]:
    cid = str(row["id_commune"]).strip()
    wid = str(row["wilaya_id"]).strip()
    queries = []
    if cid in OSM_SPELLING_ALIASES:
        queries.extend(OSM_SPELLING_ALIASES[cid])
    queries.append(f"{row['commune_fr']}, {row['wilaya_fr']}")
    if wid in PARENT_WILAYA:
        queries.append(f"{row['commune_fr']}, {PARENT_WILAYA[wid][0]}")
    if row.get("commune_ar"):
        if wid in PARENT_WILAYA:
            queries.append(f"{row['commune_ar']}, {PARENT_WILAYA[wid][1]}")
        queries.append(f"{row['commune_ar']}, {row['wilaya_fr']}")

    seen = set()
    for q in queries:
        if q in seen:
            continue
        seen.add(q)
        hit = fetch_nominatim(q, user_agent, ssl_ctx, wid, row["wilaya_fr"])
        if hit:
            return hit, q
        time.sleep(1.15)
    return None, queries[0]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--audit-csv", required=True)
    parser.add_argument("--severity", nargs="+", default=["CRITICAL", "HIGH", "MEDIUM"])
    parser.add_argument("--out", default="overrides/gps_osm_retry_results.csv")
    parser.add_argument("--insecure", action="store_true")
    parser.add_argument("--user-agent", default="Algeria-Cities-Maintainer/2.1 (https://github.com/alaeddine3006/Algeria-Cities)")
    args = parser.parse_args()

    ssl_ctx = build_ssl_context(args.insecure)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    with Path(args.audit_csv).open("r", encoding="utf-8-sig") as f:
        rows = [r for r in csv.DictReader(f) if r["severity"] in args.severity]

    print(f"Verifying {len(rows)} communes with smart OSM fallbacks...")
    fieldnames = [
        "id_commune", "wilaya_id", "wilaya_fr", "commune_fr", "severity", "flags",
        "old_lat", "old_long", "osm_lat_6dec", "osm_long_6dec",
        "delta_km", "osm_place_id", "osm_display_name", "query_used", "review_status"
    ]

    with out_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for idx, r in enumerate(rows, 1):
            old_lat, old_long = float(r["current_lat"]), float(r["current_long"])
            try:
                hit, q_used = query_with_fallbacks(r, args.user_agent, ssl_ctx)
                if hit:
                    new_lat, new_lon = round(float(hit["lat"]), 6), round(float(hit["lon"]), 6)
                    delta = round(haversine_km(old_lat, old_long, new_lat, new_lon), 3)
                    status = "REVIEW_LARGE_SHIFT" if delta > 50 else ("UPDATE_RECOMMENDED" if delta > 0.5 else "PRECISION_IMPROVED")
                    writer.writerow({
                        "id_commune": r["id_commune"], "wilaya_id": r["wilaya_id"],
                        "wilaya_fr": r["wilaya_fr"], "commune_fr": r["commune_fr"],
                        "severity": r["severity"], "flags": r["flags"],
                        "old_lat": old_lat, "old_long": old_long,
                        "osm_lat_6dec": f"{new_lat:.6f}", "osm_long_6dec": f"{new_lon:.6f}",
                        "delta_km": delta, "osm_place_id": hit.get("place_id", ""),
                        "osm_display_name": hit.get("display_name", ""),
                        "query_used": q_used, "review_status": status,
                    })
                    print(f"[{idx}/{len(rows)}] {r['commune_fr']} ({r['wilaya_fr']}): delta={delta} km -> {status}")
                else:
                    writer.writerow({
                        "id_commune": r["id_commune"], "wilaya_id": r["wilaya_id"],
                        "wilaya_fr": r["wilaya_fr"], "commune_fr": r["commune_fr"],
                        "severity": r["severity"], "flags": r["flags"],
                        "old_lat": old_lat, "old_long": old_long,
                        "osm_lat_6dec": "", "osm_long_6dec": "", "delta_km": "",
                        "osm_place_id": "", "osm_display_name": "",
                        "query_used": q_used, "review_status": "NOT_FOUND_MANUAL_CHECK",
                    })
                    print(f"[{idx}/{len(rows)}] {r['commune_fr']} ({r['wilaya_fr']}): NOT FOUND")
            except Exception as exc:
                print(f"[{idx}/{len(rows)}] ERROR on {r['commune_fr']}: {exc}")
            f.flush()
            time.sleep(1.15)
    print(f"Done. Review {out_path} before merging.")


if __name__ == "__main__":
    main()
