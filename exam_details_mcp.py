from typing import Dict, Any, List, Optional
from rapidfuzz import fuzz

from langchain_core.tools import tool
from fake_exam_data import fake_exam_details_data  # your exam data list


def fuzzy_score(query: str, text: str) -> int:
    return fuzz.token_set_ratio(
        query.lower(),
        text.lower(),
    )


EXAM_DETAILS_DOCSTRING = """
Searches for exam details by exam name using fuzzy matching.

Args:
    exam_name: Name of the exam to search for (e.g., "JEE Main", "JEE Advanced", "NEET")

    include_eligibility: Set to True when the student is asking about:
        - Number of attempts allowed (e.g., "How many times can I give JEE Advanced?")
        - Category/caste-wise eligibility (e.g., "SC/ST age limit for JEE Main?")
        - Age limits per category
        - Minimum marks required per category (General, OBC-NCL, SC, ST, PwD, EWS)
        - Subject requirements
        - Passing year restrictions
        - Relaxations available for specific categories
        - Foreign student eligibility conditions
        Default is False.

    include_fees: Set to True when the student is asking about:
        - Application/registration fee for the exam
        - Fee for a specific category (e.g., "What is the fee for SC candidates in JEE Main?")
        - Fee difference between male/female candidates
        - Fee for appearing at foreign exam centres
        - Fee for both papers vs single paper
        Default is False.

Returns:
    A dict with:
    - query: the original exam_name input
    - results: list of matched exams, each containing:
        - examName
        - shortDescription
        - eligibility (list of category-wise eligibility details) — only if include_eligibility=True
        - fees (list of category-wise fee details) — only if include_fees=True
    - result_count: number of results returned
"""


@tool(description=EXAM_DETAILS_DOCSTRING)
def get_exam_details(
    exam_name: str,
    include_eligibility: Optional[bool] = False,
    include_fees: Optional[bool] = False,
) -> Dict[str, Any]:

    matches: List[Dict[str, Any]] = []

    for item in fake_exam_details_data:

        score = fuzzy_score(
            exam_name,
            item["examName"],
        )

        if score < 60:
            continue

        result = {
            "score": score,
            "examName": item["examName"],
            "shortDescription": item.get("shortDescription", ""),
        }

        if include_eligibility:
            result["eligibility"] = item.get("eligibity", [])

        if include_fees:
            result["fees"] = item.get("fees", [])

        matches.append(result)

    matches.sort(
        key=lambda x: x["score"],
        reverse=True,
    )

    return {
        "query": exam_name,
        "results": matches[:5],
        "result_count": len(matches[:5]),
    }


# Examples:
# get_exam_details(exam_name="JEE")
# get_exam_details(exam_name="JEE Advanced", include_eligibility=True)
# get_exam_details(exam_name="JEE Main", include_fees=True)
# get_exam_details(exam_name="JEE Main", include_eligibility=True, include_fees=True)