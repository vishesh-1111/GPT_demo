from typing import Dict, Any, List, Optional
from rapidfuzz import fuzz
import re

from langchain_core.tools import tool
from data import fake_college_details_data
from tool_docstring import get_college_details_docstring


def fuzzy_score(query: str, text: str) -> int:
    return fuzz.token_set_ratio(
        query.lower(),
        text.lower(),
    )


def extract_fee_amount(fee_text: str) -> float:
    """
    Converts:
    'Rs. 9.80 Lakhs' -> 9.8
    """
    if not fee_text:
        return 0.0

    match = re.search(r"(\d+(\.\d+)?)", fee_text)

    if match:
        return float(match.group(1))

    return 0.0


@tool(description=get_college_details_docstring)
def get_college_details(
    college_name: str,
    max_fees: Optional[float] = None,
) -> Dict[str, Any]:

    matches: List[Dict[str, Any]] = []

    for item in fake_college_details_data:

        score = fuzzy_score(
            college_name,
            item["college_name"],
        )

        if score < 60:
            continue

        total_fees = extract_fee_amount(
            item.get("total_fees", "")
        )

        # Apply fees filter only if provided
        if max_fees is not None:
            if total_fees > max_fees:
                continue

        matches.append(
            {
                "score": score,
                **item,
            }
        )

    matches.sort(
        key=lambda x: x["score"],
        reverse=True,
    )

    return {
        "query": college_name,
        "filters": {
            "max_fees": max_fees,
        },
        "results": matches[:5],
        "result_count": len(matches[:5]),
    }


# Example:
# get_college_details(
#     college_name="IIT",
#     max_fees=9.0
# )