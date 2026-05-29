predict_colleges_and_courses_docstring = """
Predicts likely colleges and courses a student may be eligible for based on
entrance exam performance and optional filtering criteria.

This tool searches historical cutoff-style admission data and returns the
top matching college-course combinations for a given exam and candidate profile.

Inputs:
    exam (str):
        Name of the entrance exam.
        Examples: "jee_main", "neet", "kcet"

    rank (Optional[int]):
        Candidate rank in the exam.
        Lower rank is better.

    marks (Optional[int]):
        Candidate marks/score in the exam.
        Higher marks are better.

    percentile (Optional[float]):
        Candidate percentile in the exam.
        Higher percentile is better.

    category (Optional[Category]):
        Reservation category used for cutoff matching.
        Examples: "general", "obc", "st"
        If omitted, results from all categories may be returned.

    round_no (int, default=1):
        Counseling/admission round number to evaluate cutoffs against.
        Example: 1 for Round 1 counseling data.

    college_name (Optional[str]):
        College name filter.
        Partial matching supported.
        Example: "iit delhi"

    college_type (Optional[CollegeType]):
        Filter by institute type.
        Examples: "iit", "nit", "iiit", "other"

    course (Optional[str]):
        Filter by course/branch name.
        Partial matching supported.
        Examples: "cse", "ece", "mechanical"

    state (Optional[str]):
        Filter colleges by state.
        Example: "telangana"

    city (Optional[str]):
        Filter colleges by city.
        Example: "hyderabad"

Validation Rules:
    - rank, marks, and percentile are all optional.
    - Multiple metrics may be provided together.
    - If none are provided, results are filtered only using the other criteria.

Filtering Logic:
    1. Filters records by:
        - exam
        - round number
        - category (if provided)

    2. Applies optional filters:
        - college_type
        - college_name
        - course
        - state
        - city

    3. Eligibility logic:
        - rank:
            candidate_rank <= college_rank_cutoff
            (smaller rank is better)

        - marks:
            candidate_marks >= college_marks_cutoff
            (higher marks is better)

        - percentile:
            candidate_percentile >= college_percentile_cutoff
            (higher percentile is better)

        - If multiple metrics are provided:
            records satisfying ANY provided metric may be considered eligible.

    4. If no performance metric is provided:
        - returns records matching the remaining filters.

Ranking Logic:
    - Rank-based results are sorted by ascending rank cutoff.
    - Marks/percentile-based results are sorted by descending cutoff.
    - Returns up to 5 best matching results.

Returns:
    Dict[str, Any] containing:

    {
        "request_params": {
            ...original input parameters...
        },

        "results": [
            {
                "college_type": str,
                "college": str,
                "course": str,
                "cutoff_type": str,
                "cutoff_value": int | float,
                "rank_cutoff": int,
                "marks_cutoff": int,
                "percentile_cutoff": float,
                "category": str,
                "state": str,
                "city": str
            }
        ],

        "result_count": int
    }

Example Usage:
    predict_colleges_and_courses(
        exam="jee_main",
        rank=1200,
        category="obc",
        college_type="iiit",
        course="cse"
    )

Example Output:
    {
        "results": [
            {
                "college": "iiit hyderabad",
                "course": "cse",
                "cutoff_type": "rank_cutoff",
                "cutoff_value": 2500,
                "category": "obc",
                "state": "telangana",
                "city": "hyderabad"
            }
        ],
        "result_count": 1
    }

Notes:
    - This tool uses historical/fake cutoff-style data for prediction purposes.
    - Results should be treated as approximate eligibility indicators, not guaranteed admissions.
    - Cutoffs may vary across rounds, categories, seat types, and counseling years.
    - All string matching is case-insensitive.
"""


get_college_details_docstring = """
Retrieves detailed information about colleges using fuzzy name matching.

This tool searches a structured college metadata dataset and returns
the best matching colleges along with institutional, placement,
ranking, and admission-related information.

The tool supports:
    - exact name matching
    - partial matching
    - fuzzy matching
    - abbreviation-friendly matching

Examples:
    - "iit delhi"
    - "IITD"
    - "nit trichy"
    - "iiit hyderabad"

Inputs:
    college_name (str):
        Full, partial, or approximate college name.

        Matching is case-insensitive and fuzzy-search enabled.

        Examples:
            "iit delhi"
            "indian institute technology delhi"
            "nit surathkal"
            "iiit hyderabad"

Search Logic:
    1. Normalizes input and stored college names to lowercase.

    2. Attempts:
        - exact matching
        - partial matching
        - fuzzy similarity matching

    3. Fuzzy matching uses token-based similarity scoring:
        - handles abbreviations
        - handles reordered words
        - handles incomplete names
        - handles common shorthand formats

    4. Results are ranked by descending similarity score.

    5. Returns up to 5 best matching colleges.

Returns:
    Dict[str, Any] containing:

    {
        "query": str,

        "results": [
            {
                "id": int,
                "college_name": str,
                "city": str,
                "state": str,
                "college_type": str,
                "institution_type": str,
                "nirf_ranking_2025": str,
                "highest_package_2025": str,
                "average_package_2025": str,
                "established_year": int,
                "top_course": str,
                "exam_accepted": str,
                "score": int
            }
        ],

        "result_count": int
    }

Returned Fields:
    - id:
        Unique college identifier.

    - college_name:
        Official institute name.

    - city:
        College city location.

    - state:
        College state location.

    - college_type:
        Institute category.
        Examples:
            "iit"
            "nit"
            "iiit"
            "other"

    - institution_type:
        Ownership type.
        Examples:
            "Public"
            "Private"

    - nirf_ranking_2025:
        NIRF ranking information for 2025.

    - highest_package_2025:
        Highest placement package reported.

    - average_package_2025:
        Average placement package reported.

    - established_year:
        Year the institute was established.

    - top_course:
        Popular or flagship course.

    - exam_accepted:
        Primary entrance exam accepted.

    - score:
        Internal fuzzy-match similarity score.
        Higher score indicates better match confidence.

Example Usage:
    get_college_details(
        college_name="IIT Delhi"
    )

Example Output:
    {
        "query": "IIT Delhi",

        "results": [
            {
                "id": 142,
                "college_name": "Indian Institute of Technology Delhi",
                "city": "New Delhi",
                "state": "Delhi",
                "college_type": "iit",
                "institution_type": "Public",
                "nirf_ranking_2025": "2 (Engineering)",
                "highest_package_2025": "Rs. 2.05 CPA",
                "average_package_2025": "Rs. 25.30 LPA",
                "established_year": 1961,
                "top_course": "B.Tech Computer Science & Engineering",
                "exam_accepted": "JEE Advanced",
                "score": 96
            }
        ],

        "result_count": 1
    }

Notes:
    - This tool uses fuzzy matching and may return approximate matches.
    - All matching is case-insensitive.
    - Results are informational and based on fake/sample data.
    - Placement and ranking values may vary year-to-year.
"""
