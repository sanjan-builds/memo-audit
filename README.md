# memo-audit

A lightweight Python tool that pairs LLM claim extraction (Gemini API) with deterministic rule-based verification to catch math errors, internal contradictions, and valuation period mismatches in financial memos.

## How It Works
`raw memo text` → `extractor.py` (Gemini `gemini-3.5-flash-lite` structured JSON) → `schema.py` (`Claim` dataclasses) → `checks.py` (deterministic audit rules) → `FAIL` / `PASS` findings

### Current Audit Rules (`checks.py`)
1. **`INTERNAL_CONSISTENCY`**: Flags when the same entity, metric, and period carry conflicting values across sections (automatically normalizes `USD_B` to `USD_M`).
2. **`EBITDA_IDENTITY`**: Verifies that `Revenue × EBITDA_Margin` matches stated `EBITDA` within a 2% tolerance.
3. **`MULTIPLE_PERIOD_MISMATCH`**: Flags mixed valuation periods (e.g., comparing `NTM` target multiples against `LTM` peer comps).

## Setup
```bash
pip3 install google-genai pydantic
export GEMINI_API_KEY="your-key-from-aistudio.google.com"
```

## Quickstart
```bash
python3 main.py
```

### Example Output
```text
Extracting claims...
Extracted 5 claims:

  - [summary] NBIS | Revenue (FY2025): 120.0 USD_M
  - [summary] NBIS | EBITDA (FY2025): 30.0 USD_M
  - [summary] NBIS | EBITDA_Margin (FY2025): 20.0 PCT
  - [table] NBIS | Revenue (FY2025): 1.2 USD_B
  - [comps] NBIS | EV_Revenue (NTM): 11.8 MULTIPLE

Running deterministic checks...

Found 3 issue(s):
  [FAIL] INTERNAL_CONSISTENCY: NBIS Revenue (FY2025) mismatch: 120.0 USD_M in 'summary' vs 1.2 USD_B in 'table'.
  [FAIL] EBITDA_IDENTITY: NBIS (FY2025): Implied EBITDA (24.0M) does not match stated EBITDA (30.0M).
  [FAIL] MULTIPLE_PERIOD_MISMATCH: Mixed valuation periods detected across comps -> ...
```

## Project Structure
- `schema.py` — `Claim` dataclass definition
- `extractor.py` — Gemini-powered raw-text-to-`Claim` parser
- `checks.py` — Deterministic audit rules
- `main.py` — End-to-end CLI entrypoint
- `demo.py` — Hardcoded v0.1 demo without API calls