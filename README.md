# memo-audit

I made this tool after constructing a pitch on Nebius Group(NBIS) and realizing how easy it is to
drop a unit or misquote a cell when moving numbers from a model into prose. Rather than asking an
LLM to check math, it utilizes Python architecture to reconcile claims directly against a CSV export
and return the exact reference to the problematic cell when something is incorrect.

## Run It

python3 reconcile_demo.py
python3 reconcile_demo.py --json
pytest -v

## What It Checks

- **VALUE_MISMATCH**: memo number differs from the CSV cell beyond tolerance (returns `cell_ref`)
- **UNIT_ERROR**: 10x / 100x / 1000x slip (e.g., `$47.3M` vs `$47.3B`)
- **SIGN_ERROR**: same magnitude, flipped sign (e.g., `$50M` vs `-$50M`)
- **UNGROUNDED_CLAIM**: claim in the memo has no matching row in the model CSV
- **INTERNAL_CONSISTENCY**: conflicting values for the same metric across memo sections
- **EBITDA_IDENTITY**: `Revenue * EBITDA_Margin` does not match stated `EBITDA`
- **MULTIPLE_PERIOD_MISMATCH**: mixing `NTM` target multiples with `LTM` peer comps

## Known Limitations

- **No Synonym Mapping**: If a memo says "Adj. EBITDA" and the CSV says "EBITDA", it gets flagged
  as an ungrounded claim
- **Rigidity**: Only reads flat CSV right now, cannot perform in live multi-tab environments
- **Verification issue**: Live text mode(main.py) relies on extractor to pull claims out first.
  If the parser missed something in prose, the checks never see it.

## Files

- `schema.py` — `Claim` dataclass (`source`, `cell_ref`)
- `ground_truth.py` — loads source-of-truth CSV rows
- `checks.py` — deterministic reconciliation and math checks
- `reconcile_demo.py` — NBIS demo runner (CLI + `--json`)
- `test_model.csv` — sample NBIS model fixture
- `test_checks.py` — `pytest` suite
- `extractor.py` / `main.py` — optional Gemini API extraction pipeline
