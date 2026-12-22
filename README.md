# memo-audit

Deterministic verification layer for AI-generated financial memos.

## Why This Exists
LLMs are useful for drafting equity research summaries and investment memos, but they routinely introduce subtle logical errors—mixing up `LTM` vs. `NTM` valuation multiples, dropping unit conversions (`$M` vs. `$B`), or breaking basic accounting identities. 

Instead of asking another LLM to "double-check" the text, `memo-audit` separates extraction from verification: financial claims are represented in a strict Python schema (`Claim`), then validated with pure, deterministic rule checks that cannot hallucinate.

## Current Features (v0.1)
* **Formal `Claim` Schema (`schema.py`):** Captures entity, metric, period, numeric value, unit, source quote, and memo section.
* **Deterministic Rule Engine (`checks.py`):**
  * **Internal Consistency:** Flags when the same metric and period disagree across sections (normalizing `$B` and `$M`).
  * **EBITDA Identity Check:** Verifies that `Revenue * EBITDA Margin ≈ EBITDA` within a configurable tolerance.
  * **Valuation Period Alignment:** Catches mixed `LTM` vs. `NTM` multiples across comps.

## Quickstart
```bash
python3 demo.py