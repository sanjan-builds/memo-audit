from dataclasses import dataclass
from typing import Optional

@dataclass
class Claim:
    metric: str                 # e.g., "Revenue", "EBITDA", "EBITDA_Margin", "EV_Revenue"
    period: str                 # e.g., "FY26E", "LTM", "NTM"
    value: float                # numeric value, e.g., 450.0
    unit: str                   # e.g., "USD_M", "USD_B", "PCT", "MULTIPLE"
    source_quote: str           # exact sentence from the AI memo
    section: str = "body"       # e.g., "summary", "table", "comps"
    entity: str = "NBIS"        # company ticker or peer name