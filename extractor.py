import os
import json
from typing import List
from google import genai
from google.genai import types
from schema import Claim


def extract_claims(memo_text: str) -> List[Claim]:
    """
    Uses Gemini API to parse raw financial memo text into Claim objects
    matching schema.py so checks.py can audit them directly.
    """
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("Set GEMINI_API_KEY in your environment first.")

    client = genai.Client(api_key=api_key)

    prompt = f"""
Extract every quantitative financial claim from the memo text below.
Return ONLY a JSON list of objects with these exact keys:
- "metric": must be one of "Revenue", "EBITDA", "EBITDA_Margin", "EV_Revenue", "EV_EBITDA", or a concise TitleCase metric name
- "period": string (e.g., "FY2025", "FY26E", "LTM", "NTM")
- "value": number (raw float, e.g., 120.5; for percentages like 25%, output 25.0)
- "unit": must be one of "USD_M", "USD_B", "PCT", or "MULTIPLE"
- "source_quote": string (exact sentence or snippet from the memo)
- "section": string (e.g., "summary", "body", "table", "comps")
- "entity": string (company ticker or name, e.g., "NBIS", "CRWV")

Memo:
{memo_text}
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.0,
        ),
    )

    raw_items = json.loads(response.text)
    return [Claim(**item) for item in raw_items]