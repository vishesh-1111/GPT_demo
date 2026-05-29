from typing import Optional, Literal, Dict, Any
from data import fake_data
from langchain_core.tools import tool

Category = Literal["general", "obc", "st"]
CollegeType = Literal["iit", "nit", "iiit", "other"]

from tool_docstring import predict_colleges_and_courses_docstring


@tool(description=predict_colleges_and_courses_docstring)
def predict_colleges_and_courses(
    exam: str,
    rank: Optional[int] = None,
    marks: Optional[int] = None,
    percentile: Optional[float] = None,
    category: Optional[Category] = None,
    round_no: int = 1,
    college_name: Optional[str] = None,
    college_type: Optional[CollegeType] = None,
    course: Optional[str] = None,
    state: Optional[str] = None,
    city: Optional[str] = None,
) -> Dict[str, Any]:

    # convert everything to lowercase before querying fake_data
    exam = exam.lower() if isinstance(exam, str) else exam
    category = category.lower() if isinstance(category, str) else category
    college_name = college_name.lower() if isinstance(college_name, str) else college_name
    college_type = college_type.lower() if isinstance(college_type, str) else college_type
    course = course.lower() if isinstance(course, str) else course
    state = state.lower() if isinstance(state, str) else state
    city = city.lower() if isinstance(city, str) else city

    request_params = {
        "exam": exam,
        "rank": rank,
        "marks": marks,
        "percentile": percentile,
        "category": category,
        "round_no": round_no,
        "college_name": college_name,
        "college_type": college_type,
        "course": course,
        "state": state,
        "city": city,
    }

    # BASE FILTER
    filtered = [
        item
        for item in fake_data
        if item["exam"].lower() == exam
        and item["round_no"] == round_no
        and (category is None or item["category"].lower() == category)
    ]

    # OPTIONAL FILTERS

    if college_type:
        filtered = [
            i for i in filtered
            if college_type in i.get("college_type", "").lower()
        ]

    if college_name:
        filtered = [
            i for i in filtered
            if college_name in i["college"].lower()
        ]

    if course:
        filtered = [
            i for i in filtered
            if course in i["course"].lower()
        ]

    if state:
        filtered = [
            i for i in filtered
            if state in i["state"].lower()
        ]

    if city:
        filtered = [
            i for i in filtered
            if city in i["city"].lower()
        ]

    # ELIGIBILITY FILTERING
    eligible = []

    for item in filtered:
        matched_metric: Optional[str] = None
        cutoff_value: Optional[float] = None

        # Deterministic preference when multiple metrics are provided.
        # Rank is the most common "primary" admission metric.
        if rank is not None and rank <= item["rank_cutoff"]:
            matched_metric = "rank_cutoff"
            cutoff_value = float(item["rank_cutoff"])
        elif marks is not None and marks >= item["marks_cutoff"]:
            matched_metric = "marks_cutoff"
            cutoff_value = float(item["marks_cutoff"])
        elif percentile is not None and percentile >= item["percentile_cutoff"]:
            matched_metric = "percentile_cutoff"
            cutoff_value = float(item["percentile_cutoff"])
        elif rank is None and marks is None and percentile is None:
            matched_metric = "none"
            cutoff_value = 0.0

        if matched_metric is not None and cutoff_value is not None:
            eligible.append(
                {
                    "college_type": item.get("college_type"),
                    "college": item["college"],
                    "course": item["course"],
                    "cutoff_type": matched_metric,
                    "cutoff_value": cutoff_value,
                    "rank_cutoff": item.get("rank_cutoff"),
                    "marks_cutoff": item.get("marks_cutoff"),
                    "percentile_cutoff": item.get("percentile_cutoff"),
                    "category": item["category"],
                    "state": item["state"],
                    "city": item["city"],
                }
            )

    # SMART SORTING
    if eligible:

        metric_priority = {
            "rank_cutoff": 0,
            "marks_cutoff": 1,
            "percentile_cutoff": 2,
            "none": 3,
        }

        def _sort_key(x: Dict[str, Any]):
            priority = metric_priority.get(x.get("cutoff_type"), 99)
            cutoff_type = x.get("cutoff_type")
            cutoff_value = x.get("cutoff_value", 0)

            if cutoff_type == "rank_cutoff":
                # smaller rank cutoff is better
                score = cutoff_value
            elif cutoff_type in ("marks_cutoff", "percentile_cutoff"):
                # higher marks/percentile cutoff is better
                score = -cutoff_value
            else:
                score = 0

            return (priority, score)

        eligible.sort(key=_sort_key)

    results = [
        {
            "college_type": i["college_type"],
            "college": i["college"],
            "course": i["course"],

            "cutoff_type": i["cutoff_type"],
            "cutoff_value": i["cutoff_value"],

            "rank_cutoff": i["rank_cutoff"],
            "marks_cutoff": i["marks_cutoff"],
            "percentile_cutoff": i["percentile_cutoff"],

            "category": i["category"],
            "state": i["state"],
            "city": i["city"],
        }
        for i in eligible[:5]
    ]

    return {
        "request_params": request_params,
        "results": results,
        "result_count": len(results),
    }