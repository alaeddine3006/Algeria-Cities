#!/usr/bin/env python3
"""Audit Algeria-Cities JSON datasets against JORADP 2026 invariants & ID persistence rules.

Requires only the Python 3.10+ standard library. Works across minor key variations
(e.g., id_wilaya / wilaya_id, nom_fr / name_fr, list or {"data": [...]} wrappers).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

TATWEEL = "\u0640"


def load_rows(path: Path) -> list[dict]:
    if not path.exists():
        raise FileNotFoundError(f"Missing required data file: {path}")
    raw = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(raw, list):
        return raw
    if isinstance(raw, dict):
        for key in ("data", "items", "records", "wilayas", "dairas", "communes", "bureaux_poste"):
            if isinstance(raw.get(key), list):
                return raw[key]
    raise ValueError(f"Unsupported JSON shape in {path}")


def pick(row: dict, *keys: str, default=None):
    for key in keys:
        if key in row and row[key] is not None:
            return row[key]
    return default


def norm(text: object) -> str:
    return re.sub(r"\s+", " ", str(text or "")).strip().lower()


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify JORADP 2026 administrative invariants.")
    parser.add_argument("--repo", default=".", help="Path to Algeria-Cities repository root")
    parser.add_argument(
        "--ledger",
        default="data/metadata/joradp_legal_audit_2026.json",
        help="Path to legal audit JSON ledger (relative to repo root unless absolute)",
    )
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    ledger_path = Path(args.ledger)
    if not ledger_path.is_absolute():
        ledger_path = repo / ledger_path

    if not ledger_path.exists():
        print(f"[FAIL] Legal audit ledger not found: {ledger_path}")
        return 1

    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    totals = ledger["official_totals"]
    invariants = ledger["critical_invariants"]
    gap_id = ledger["id_persistence_policy"]["intentional_daira_id_gap"]["missing_id"]

    json_dir = repo / "data" / "json"
    wilayas = load_rows(json_dir / "wilayas.json")
    dairas = load_rows(json_dir / "dairas.json")
    communes = load_rows(json_dir / "communes.json")
    post_path = json_dir / "bureaux_poste.json"
    post_offices = load_rows(post_path) if post_path.exists() else []

    errors: list[str] = []
    warnings: list[str] = []

    if len(wilayas) != totals["wilayas"]:
        errors.append(f"Wilaya count mismatch: got {len(wilayas)}, expected {totals['wilayas']}")
    if len(dairas) != totals["dairas_and_circonscriptions"]:
        errors.append(
            f"Daïra/circonscription count mismatch: got {len(dairas)}, "
            f"expected {totals['dairas_and_circonscriptions']}"
        )
    if len(communes) != totals["communes"]:
        errors.append(f"Commune count mismatch: got {len(communes)}, expected {totals['communes']}")
    if post_offices and len(post_offices) != totals["bureaux_poste"]:
        warnings.append(
            f"Post office count differs from ledger baseline: got {len(post_offices)}, "
            f"baseline {totals['bureaux_poste']}"
        )

    w_ids = [int(pick(w, "id", "code")) for w in wilayas]
    d_ids = [int(pick(d, "id")) for d in dairas]
    c_ids = [int(pick(c, "id")) for c in communes]

    for label, ids in (("wilayas", w_ids), ("dairas", d_ids), ("communes", c_ids)):
        dupes = [k for k, v in Counter(ids).items() if v > 1]
        if dupes:
            errors.append(f"Duplicate primary keys in {label}: {dupes[:10]}")

    d_id_set = set(d_ids)
    w_id_set = set(w_ids)
    if gap_id in d_id_set:
        warnings.append(
            f"Daïra ID #{gap_id} is present (confirm it was intentionally restored under W47 Mansoura "
            "and that total count matches JORADP)."
        )

    dairas_by_wilaya: dict[int, list[dict]] = defaultdict(list)
    daira_to_wilaya: dict[int, int] = {}
    dairas_by_id: dict[int, dict] = {}
    for d in dairas:
        did = int(pick(d, "id"))
        wid_raw = pick(d, "id_wilaya", "wilaya_id")
        if wid_raw is None:
            errors.append(f"Daïra #{did} missing wilaya foreign key")
            continue
        wid = int(wid_raw)
        if wid not in w_id_set:
            errors.append(f"Daïra #{did} references missing wilaya #{wid}")
        dairas_by_wilaya[wid].append(d)
        daira_to_wilaya[did] = wid
        dairas_by_id[did] = d

    communes_by_wilaya: dict[int, list[dict]] = defaultdict(list)
    commune_id_set = set(c_ids)
    for c in communes:
        cid = int(pick(c, "id"))
        did_raw = pick(c, "id_daira", "daira_id")
        if did_raw is None:
            errors.append(f"Commune #{cid} missing daira foreign key")
            continue
        did = int(did_raw)
        if did not in d_id_set:
            errors.append(f"Commune #{cid} references missing daïra #{did}")
            continue
        wid = daira_to_wilaya.get(did)
        if wid is not None:
            communes_by_wilaya[wid].append(c)

    for wid_str, rule in invariants.items():
        wid = int(wid_str)
        label = f"W{wid:02d} {rule['name']}"
        wd = dairas_by_wilaya[wid]
        wc = communes_by_wilaya[wid]
        names_fr = [norm(pick(d, "nom_fr", "name_fr")) for d in wd]

        if "expected_dairas" in rule and len(wd) != rule["expected_dairas"]:
            errors.append(
                f"{label}: expected {rule['expected_dairas']} daïras/circonscriptions, got {len(wd)} "
                f"({[pick(d, 'nom_fr', 'name_fr') for d in wd]})"
            )
        if "expected_communes" in rule and len(wc) != rule["expected_communes"]:
            errors.append(
                f"{label}: expected {rule['expected_communes']} communes, got {len(wc)}"
            )
        if "expected_type" in rule:
            bad_types = [
                f"#{pick(d, 'id')}:{d.get('type')}"
                for d in wd
                if norm(d.get("type")) != norm(rule["expected_type"])
            ]
            if bad_types:
                errors.append(
                    f"{label}: expected type='{rule['expected_type']}', found {bad_types}"
                )
        for token in rule.get("must_include", []):
            tok = norm(token)
            if not any(tok in n for n in names_fr):
                errors.append(
                    f"{label}: missing expected daïra matching '{token}'! Found: {names_fr}"
                )
        for token in rule.get("must_not_include", []):
            tok = norm(token)
            hits = [n for n in names_fr if tok in n]
            if hits:
                errors.append(
                    f"{label}: contains forbidden residual daïra matching '{token}': {hits}"
                )
        if "debdeb_expected_id" in rule:
            exp_id = int(rule["debdeb_expected_id"])
            deb = dairas_by_id.get(exp_id)
            if not deb or "debdeb" not in norm(pick(deb, "nom_fr", "name_fr")):
                errors.append(
                    f"{label}: persistent ID check failed — expected Debdeb at #{exp_id}"
                )

    c48 = sum(len(dairas_by_wilaya[w]) for w in range(1, 49))
    c58 = sum(len(dairas_by_wilaya[w]) for w in range(49, 59))
    c69 = sum(len(dairas_by_wilaya[w]) for w in range(59, 70))
    exp = totals["dairas_breakdown_by_cohort"]
    if (c48, c58, c69) != (
        exp["cohort_1984_w01_w48"],
        exp["cohort_2019_w49_w58"],
        exp["cohort_2026_w59_w69"],
    ):
        errors.append(
            f"Cohort daïra breakdown mismatch: got ({c48}, {c58}, {c69}), "
            f"expected ({exp['cohort_1984_w01_w48']}, {exp['cohort_2019_w49_w58']}, {exp['cohort_2026_w59_w69']})"
        )

    tatweel_hits = []
    for table_name, rows in (("wilayas", wilayas), ("dairas", dairas), ("communes", communes)):
        for r in rows:
            ar = str(pick(r, "nom_ar", "name_ar", default=""))
            if TATWEEL in ar:
                tatweel_hits.append(f"{table_name}#{pick(r, 'id')}:{ar}")
    if tatweel_hits:
        errors.append(f"Arabic tatweel (ـ) found in {len(tatweel_hits)} rows: {tatweel_hits[:10]}")

    if post_offices:
        principal_counts: Counter[int] = Counter()
        bad_fk = 0
        for p in post_offices:
            cid_raw = pick(p, "id_commune", "commune_id")
            if cid_raw is None or int(cid_raw) not in commune_id_set:
                bad_fk += 1
                continue
            if p.get("is_principal") is True:
                principal_counts[int(cid_raw)] += 1
        if bad_fk:
            errors.append(f"bureaux_poste has {bad_fk} rows with missing/invalid id_commune")
        multi_principal = [cid for cid, cnt in principal_counts.items() if cnt > 1]
        if multi_principal:
            errors.append(
                f"Communes with >1 is_principal=true post office: {multi_principal[:10]}"
            )
        missing_principal = len(commune_id_set - set(principal_counts.keys()))
        if missing_principal > 1:
            warnings.append(
                f"{missing_principal} communes have no is_principal=true post office "
                "(expected 1: Larbaa 0561)."
            )

    print("=== Algeria-Cities JORADP 2026 Audit ===")
    print(f"Wilayas: {len(wilayas)} | Daïras/Circons.: {len(dairas)} ({c48}+{c58}+{c69}) | Communes: {len(communes)}")
    if post_offices:
        print(f"Post offices: {len(post_offices)}")

    for w in warnings:
        print(f"[WARN] {w}")
    for e in errors:
        print(f"[FAIL] {e}")

    if errors:
        print(f"\nAudit failed with {len(errors)} error(s).")
        return 1

    print("[OK] All JORADP 2026 structural invariants & ID-persistence checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
