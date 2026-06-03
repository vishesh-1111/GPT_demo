from typing import Dict, Any, List, Optional
from rapidfuzz import fuzz

from langchain_core.tools import tool
from fake_courses_data import fake_courses_data  # your courses data list


def fuzzy_score(query: str, text: str) -> int:
    return fuzz.token_set_ratio(
        query.lower(),
        text.lower(),
    )


COURSES_DETAILS_DOCSTRING = """
Searches for course details by course name using fuzzy matching.

Args:
    course_name: Name of the course to search for (e.g., "Computer Science", "Computer Applications")

    include_entrance_exams: Set to True when the student is asking about:
        - Which entrance exams are required for a course
        - Which exams to appear for to get into a specific course
        - Exam options for a particular course
        Default is False.

    include_average_fee: Set to True when the student is asking about:
        - Fee/cost of a course
        - Fee for a specific degree level (UG, PG, PhD, Diploma)
        - How much does a course cost per year
        Default is False.

    include_average_salary: Set to True when the student is asking about:
        - Expected salary after completing a course
        - Salary/package for a specific degree level (UG, PG, PhD, Diploma)
        - Career earnings or placements for a course
        Default is False.

Returns:
    A dict with:
    - query: the original course_name input
    - results: list of matched courses, each containing:
        - name
        - stream
        - degree_types
        - entrance_exams (list of exams) — only if include_entrance_exams=True
        - average_fee (fee by degree level) — only if include_average_fee=True
        - average_salary (salary by degree level) — only if include_average_salary=True
    - result_count: number of results returned
"""


@tool(description=COURSES_DETAILS_DOCSTRING)
def get_course_details(
    course_name: str,
    include_entrance_exams: Optional[bool] = False,
    include_average_fee: Optional[bool] = False,
    include_average_salary: Optional[bool] = False,
) -> Dict[str, Any]:

    matches: List[Dict[str, Any]] = []

    for item in fake_courses_data:

        score = fuzzy_score(
            course_name,
            item["name"],
        )

        if score < 60:
            continue

        result = {
            "score": score,
            "name": item["name"],
            "stream": item.get("stream", ""),
            "degree_types": item.get("degree_types", []),
        }

        if include_entrance_exams:
            result["entrance_exams"] = item.get("entrance_exams", [])

        if include_average_fee:
            result["average_fee"] = item.get("average_fee", {})

        if include_average_salary:
            result["average_salary"] = item.get("average_salary", {})

        matches.append(result)

    matches.sort(
        key=lambda x: x["score"],
        reverse=True,
    )

    return {
        "query": course_name,
        "results": matches[:5],
        "result_count": len(matches[:5]),
    }


# Examples:
# get_course_details(course_name="Computer Science")
# get_course_details(course_name="Computer Science", include_entrance_exams=True)
# get_course_details(course_name="Computer Applications", include_average_fee=True)
# get_course_details(course_name="CSE", include_average_salary=True)
# get_course_details(course_name="Computer Science", include_entrance_exams=True, include_average_fee=True, include_average_salary=True)