## Summary
Explain what changed and link the related issue (if any).

## Legal / Data Source Reference
Cite the JORADP decree/law, ONS register, Algérie Poste record, or OpenStreetMap relation backing this change.

## Verification Checklist
- [ ] Edited the single source of truth (`data/json/algeria_wilayas_dairas_communes.json`) when modifying administrative data
- [ ] No unnecessary ID renumbering (`Debdeb #552` and existing primary keys preserved)
- [ ] Verified `W47 Ghardaïa` (8 daïras incl. `Mansoura`) and `W58 El Meniaâ` (1 daïra) remain compliant with Decree `21-198`
- [ ] No electoral (`26-282`) or judicial (`26-370`/`26-371`) data mixed into administrative tables
- [ ] `python scripts/run_all_checks.py` passes locally
