from typing import List, Dict
from schema import Claim

def normalize_to_millions(value: float, unit: str) -> float:
    """Converts USD_B to USD_M so units can be compared apples-to-apples."""
    if unit == "USD_B":
        return value * 1000.0
    return value

def check_internal_consistency(claims: List[Claim]) -> List[Dict]:
    """Rule 1: Same entity + metric + period must have the same value across sections."""
    findings = []
    seen = {}
    for c in claims:
        key = (c.entity, c.metric, c.period)
        val = normalize_to_millions(c.value, c.unit) if c.unit in ("USD_M", "USD_B") else c.value
        if key in seen:
            prev_val, prev_claim = seen[key]
            if abs(val - prev_val) > 0.01:
                findings.append({
                    "rule": "INTERNAL_CONSISTENCY",
                    "status": "FAIL",
                    "message": f"{c.entity} {c.metric} ({c.period}) mismatch: "
                               f"{prev_claim.value} {prev_claim.unit} in '{prev_claim.section}' "
                               f"vs {c.value} {c.unit} in '{c.section}'."
                })
        else:
            seen[key] = (val, c)
    return findings

def check_ebitda_identity(claims: List[Claim], tolerance: float = 0.02) -> List[Dict]:
    """Rule 2: Revenue * EBITDA_Margin must equal EBITDA for the same entity & period."""
    findings = []
    by_ep = {}
    for c in claims:
        by_ep.setdefault((c.entity, c.period), {})[c.metric] = c

    for (entity, period), metrics in by_ep.items():
        if {"Revenue", "EBITDA_Margin", "EBITDA"}.issubset(metrics.keys()):
            rev = normalize_to_millions(metrics["Revenue"].value, metrics["Revenue"].unit)
            margin = metrics["EBITDA_Margin"].value / 100.0  # e.g., 25.0 -> 0.25
            ebitda = normalize_to_millions(metrics["EBITDA"].value, metrics["EBITDA"].unit)
            implied_ebitda = rev * margin
            if abs(implied_ebitda - ebitda) > rev * tolerance:
                findings.append({
                    "rule": "EBITDA_IDENTITY",
                    "status": "FAIL",
                    "message": f"{entity} ({period}): Implied EBITDA ({implied_ebitda:.1f}M) "
                               f"does not match stated EBITDA ({ebitda:.1f}M)."
                })
    return findings

def check_multiple_period_alignment(claims: List[Claim]) -> List[Dict]:
    """Rule 3: Flag if target company multiple period != peer multiple period."""
    findings = []
    multiples = [c for c in claims if c.unit == "MULTIPLE"]
    periods = set(c.period for c in multiples)
    if len(periods) > 1:
        details = ", ".join(f"{c.entity}: {c.value}x ({c.period})" for c in multiples)
        findings.append({
            "rule": "MULTIPLE_PERIOD_MISMATCH",
            "status": "FAIL",
            "message": f"Mixed valuation periods detected across comps -> {details}"
        })
    return findings

def run_all_checks(claims: List[Claim]) -> List[Dict]:
    return (
        check_internal_consistency(claims)
        + check_ebitda_identity(claims)
        + check_multiple_period_alignment(claims)
    )