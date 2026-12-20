# Contributing to Algeria-Cities

Thank you for helping keep this dataset clean and accurate!

## Ways to Contribute

1. **Fix administrative data:** spelling corrections (FR/AR), GPS fixes, legacy `code_commune` updates (wilayas 49–69), or removing Arabic tatweel (`ـ`) artifacts.
2. **Improve examples:** add ready-to-use snippets for PHP/Laravel, Django, React, Vue, Flutter, or Dart.
3. **Report issues:** use the [Data Correction issue template](.github/ISSUE_TEMPLATE/data-correction.yml) with the exact `id` and current vs. expected value.

## How to Submit a Data Pull Request

Always edit the **single source of truth**:

```text
data/json/algeria_wilayas_dairas_communes.json
```

Then regenerate all split JSON, CSV, and SQL exports and validate integrity:

```bash
python scripts/build_exports.py
python scripts/validate.py
```

Both commands require only the Python 3 standard library (no `pip install` needed).

### Checklist Before Opening a PR

- [ ] Edited `data/json/algeria_wilayas_dairas_communes.json` (not only generated files)
- [ ] Ran `python scripts/build_exports.py` so JSON, CSV, and SQL stay synchronized
- [ ] Ran `python scripts/validate.py` and confirmed `[OK]` output
- [ ] Kept commit messages clear and concise (e.g., `fix: update code_commune for Branis`)
