from extractor import extract_claims
from checks import run_all_checks


def audit_memo(memo_text: str) -> None:
    print("Extracting claims...")
    claims = extract_claims(memo_text)
    print(f"Extracted {len(claims)} claims:\n")
    for c in claims:
        print(f"  - [{c.section}] {c.entity} | {c.metric} ({c.period}): {c.value} {c.unit}")

    print("\nRunning deterministic checks...")
    findings = run_all_checks(claims)

    if not findings:
        print("PASS: No contradictions or alignment errors found.")
        return

    print(f"\nFound {len(findings)} issue(s):")
    for f in findings:
        print(f"  [{f['status']}] {f['rule']}: {f['message']}")


if __name__ == "__main__":
    sample_memo = (
        "Summary: NBIS reached FY2025 Revenue of $120M, with FY2025 EBITDA of $30M "
        "and a 20% EBITDA margin. "
        "Financials Table: NBIS FY2025 Revenue was $1.2B. "
        "Comps: NBIS trades at 11.8x NTM EV/Revenue, while peers trade at 15.0x LTM EV/Revenue."
    )
    audit_memo(sample_memo)