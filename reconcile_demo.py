import json
import sys
from schema import Claim
from ground_truth import load_model_csv
from checks import run_all_checks


def run_reconcile_demo(csv_path: str = "test_model.csv", as_json: bool = False):
    model_claims = load_model_csv(csv_path)

    memo_claims = [
        # 1. UNIT_ERROR: $47.3M instead of $47.3B
        Claim("Enterprise_Value", "Current", 47.3, "USD_M", "NBIS trades at an Enterprise Value of $47.3M.", "valuation", "NBIS"),
        # 2. VALUE_MISMATCH: $12.0B cash instead of $8.0B
        Claim("Cash", "Current", 12.0, "USD_B", "The company holds roughly $12.0B of cash on hand.", "balance_sheet", "NBIS"),
        # 3. VALUE_MISMATCH: $6.5B debt instead of $8.5B
        Claim("Debt", "Current", 6.5, "USD_B", "Investors assume roughly $6.5B of debt.", "balance_sheet", "NBIS"),
        # 4. MULTIPLE_PERIOD_MISMATCH (and UNGROUNDED_CLAIM): Peer multiple cited as LTM instead of NTM
        Claim("EV_EBITDA", "NTM", 22.5, "MULTIPLE", "NBIS trades at 22.5x NTM EBITDA.", "comps", "NBIS"),
        Claim("Peer_EV_EBITDA_Low", "LTM", 32.0, "MULTIPLE", "Peers trade at 32.0x LTM EBITDA.", "comps", "PEERS"),
        # 5. UNGROUNDED_CLAIM: Hallucinated stat not in model CSV
        Claim("ARR", "Current", 4.2, "USD_B", "Annualized ARR reached $4.2B this quarter.", "summary", "NBIS"),
    ]

    findings = run_all_checks(memo_claims, model_claims)

    if as_json:
        print(json.dumps(findings, indent=2))
        return

    print(f"\n=== memo-audit v0.3 Reconciliation Report ({len(findings)} issues found) ===\n")
    for i, f in enumerate(findings, start=1):
        print(f"{i}. [{f['rule']}] {f['message']}")
        if f.get("cell_ref"):
            print(f"   -> Source Cell: {f['cell_ref']}")
        if f.get("source_quote"):
            print(f"   -> Memo Quote:  \"{f['source_quote']}\"")
        print()


if __name__ == "__main__":
    use_json = "--json" in sys.argv
    run_reconcile_demo(as_json=use_json)