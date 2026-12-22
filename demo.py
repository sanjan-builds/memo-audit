from schema import Claim
from checks import run_all_checks

sample_claims = [
    # Error 1: $B vs $M / internal consistency mismatch
    Claim("Revenue", "FY26E", 1000.0, "USD_M", "FY26E revenue is $1,000M.", section="summary"),
    Claim("Revenue", "FY26E", 1.2, "USD_B", "We project $1.2B in FY26E revenue.", section="table"),

    # Error 2: Math identity broken (1000 * 30% = 300, not 420)
    Claim("EBITDA_Margin", "FY26E", 30.0, "PCT", "Assuming a 30% EBITDA margin.", section="summary"),
    Claim("EBITDA", "FY26E", 420.0, "USD_M", "Generating $420M in FY26E EBITDA.", section="summary"),

    # Error 3: Comparing NBIS NTM multiple against peer LTM multiple
    Claim("EV_Revenue", "NTM", 6.5, "MULTIPLE", "NBIS trades at 6.5x NTM EV/Revenue.", section="comps", entity="NBIS"),
    Claim("EV_Revenue", "LTM", 11.2, "MULTIPLE", "Peer averages 11.2x LTM EV/Revenue.", section="comps", entity="PEER_AVG"),
]

results = run_all_checks(sample_claims)

print(f"\nAudit complete: {len(results)} issue(s) found.\n")
for r in results:
    print(f"[{r['status']}] {r['rule']}: {r['message']}")