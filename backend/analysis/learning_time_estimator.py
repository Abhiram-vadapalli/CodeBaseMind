
from copy import deepcopy
from collections import Counter
from decimal import Decimal, ROUND_FLOOR
from math import ceil


# ==========================================
# Validate Input Profile
# ==========================================

def validate_time_estimation_input(
    activity_profile: dict
) -> None:

    if not activity_profile.get(
        "validation", {}
    ).get("is_valid", False):

        raise ValueError(
            "A valid learning activity profile is required."
        )

    if activity_profile.get("status") != "relevance_analyzed":

        raise ValueError(
            "Expected a relevance-analyzed activity profile."
        )

    if not activity_profile.get("repository_id"):

        raise ValueError(
            "Repository ID is required."
        )

    activities = activity_profile.get("activities", [])

    if not activities:

        raise ValueError(
            "At least one learning activity is required."
        )

    activity_ids = [
        activity["activity_id"]
        for activity in activities
    ]

    if len(activity_ids) != len(set(activity_ids)):

        raise ValueError(
            "Duplicate learning activity IDs detected."
        )

    for activity in activities:

        minutes = activity.get("estimated_minutes")

        if type(minutes) is not int or minutes <= 0:

            raise ValueError(
                "Activity duration must be a positive integer."
            )

        distribution = activity[
            "learning_time_distribution"
        ]["minute_distribution"]

        if any(
            type(value) is not int or value < 0
            for value in distribution.values()
        ):

            raise ValueError(
                "Invalid activity time distribution."
            )

        if sum(distribution.values()) != minutes:

            raise ValueError(
                "Activity time distribution is inconsistent."
            )


# ==========================================
# Calculate Developer Learning Budget
# ==========================================

def calculate_learning_budget(
    developer_profile: dict
) -> dict:

    available_days = developer_profile[
        "available_days"
    ]

    hours_per_day = Decimal(
        str(developer_profile["hours_per_day"])
    )

    if (
        type(available_days) is not int
        or not 1 <= available_days <= 90
    ):

        raise ValueError(
            "Available days must be between 1 and 90."
        )

    if (
        not hours_per_day.is_finite()
        or not Decimal("0.5") <= hours_per_day <= Decimal("12")
    ):

        raise ValueError(
            "Hours per day must be between 0.5 and 12."
        )

    # Round down to whole minutes so that the
    # schedule never exceeds the declared budget.

    daily_minutes = int(
        (hours_per_day * 60).to_integral_value(
            rounding=ROUND_FLOOR
        )
    )

    total_minutes = available_days * daily_minutes

    return {
        "available_days": available_days,

        "hours_per_day": float(hours_per_day),

        "daily_available_minutes": daily_minutes,

        "total_available_minutes": total_minutes,

        "total_available_hours": round(
            total_minutes / 60, 2
        )
    }


# ==========================================
# Calculate Learning Workload
# ==========================================

def calculate_learning_workload(
    activities: list[dict]
) -> dict:

    activity_type_minutes = Counter()

    priority_minutes = Counter()

    relevance_minutes = Counter()

    learning_method_minutes = Counter()

    total_minutes = 0

    total_base_minutes = 0

    for activity in activities:

        minutes = activity["estimated_minutes"]

        total_minutes += minutes

        total_base_minutes += activity.get(
            "base_estimated_minutes",
            minutes
        )

        activity_type_minutes[
            activity["activity_type"]
        ] += minutes

        priority_minutes[
            activity["priority"]
        ] += minutes

        relevance_minutes[
            activity["relevance_level"]
        ] += minutes

        learning_method_minutes.update(
            activity["learning_time_distribution"][
                "minute_distribution"
            ]
        )

    return {
        "total_activities": len(activities),

        "total_base_estimated_minutes": (
            total_base_minutes
        ),

        "total_estimated_minutes": total_minutes,

        "total_estimated_hours": round(
            total_minutes / 60, 2
        ),

        "average_activity_minutes": (
            round(total_minutes / len(activities), 2)
            if activities
            else 0
        ),

        "activity_type_minutes": dict(
            activity_type_minutes
        ),

        "priority_minutes": dict(
            priority_minutes
        ),

        "relevance_minutes": dict(
            relevance_minutes
        ),

        "learning_method_minutes": dict(
            learning_method_minutes
        )
    }


# ==========================================
# Analyze Learning Budget
# ==========================================

def analyze_learning_budget(
    workload: dict,
    budget: dict
) -> dict:

    required_minutes = workload[
        "total_estimated_minutes"
    ]

    available_minutes = budget[
        "total_available_minutes"
    ]

    daily_minutes = budget[
        "daily_available_minutes"
    ]

    if available_minutes <= 0 or daily_minutes <= 0:

        raise ValueError(
            "Learning budget must be positive."
        )

    remaining_minutes = max(
        0,
        available_minutes - required_minutes
    )

    deficit_minutes = max(
        0,
        required_minutes - available_minutes
    )

    utilization = round(
        required_minutes / available_minutes * 100,
        2
    )

    estimated_days = ceil(
        required_minutes / daily_minutes
    )

    additional_days = max(
        0,
        estimated_days - budget["available_days"]
    )

    if required_minutes > available_minutes:

        budget_status = "insufficient"

    elif required_minutes == available_minutes:

        budget_status = "fully_utilized"

    else:

        budget_status = "sufficient"

    return {
        "budget_status": budget_status,

        "workload_fits_budget": (
            required_minutes <= available_minutes
        ),

        "required_minutes": required_minutes,

        "available_minutes": available_minutes,

        "remaining_minutes": remaining_minutes,

        "remaining_hours": round(
            remaining_minutes / 60, 2
        ),

        "deficit_minutes": deficit_minutes,

        "deficit_hours": round(
            deficit_minutes / 60, 2
        ),

        "budget_utilization_percentage": utilization,

        "minimum_estimated_completion_days": (
            estimated_days
        ),

        "minimum_additional_days_required": (
            additional_days
        )
    }


# ==========================================
# Detect Oversized Activities
# ==========================================

def identify_oversized_activities(
    activities: list[dict],
    daily_available_minutes: int
) -> list[dict]:

    if daily_available_minutes <= 0:

        raise ValueError(
            "Daily learning capacity must be positive."
        )

    oversized = []

    for activity in activities:

        minutes = activity["estimated_minutes"]

        if minutes <= daily_available_minutes:

            continue

        oversized.append({

            "activity_id": activity["activity_id"],

            "title": activity["title"],

            "activity_type": activity["activity_type"],

            "estimated_minutes": minutes,

            "daily_available_minutes": (
                daily_available_minutes
            ),

            "excess_minutes": (
                minutes - daily_available_minutes
            ),

            "minimum_sessions_required": ceil(
                minutes / daily_available_minutes
            ),

            "requires_multi_session_planning": True
        })

    return oversized


# ==========================================
# Validate Workload Accounting
# ==========================================

def validate_learning_time_estimation(
    activities: list[dict],
    workload: dict,
    budget: dict,
    budget_analysis: dict,
    oversized_activities: list[dict]
) -> dict:

    total_minutes = sum(
        activity["estimated_minutes"]
        for activity in activities
    )

    workload_valid = (
        total_minutes
        == workload["total_estimated_minutes"]
    )

    distribution_valid = all(

        sum(workload[field].values()) == total_minutes

        for field in [
            "activity_type_minutes",
            "priority_minutes",
            "relevance_minutes",
            "learning_method_minutes"
        ]
    )

    budget_valid = (

        budget["total_available_minutes"]

        == budget["available_days"]
        * budget["daily_available_minutes"]
    )

    balance_valid = (

        budget["total_available_minutes"]
        + budget_analysis["deficit_minutes"]

        == total_minutes
        + budget_analysis["remaining_minutes"]

        and not (
            budget_analysis["deficit_minutes"] > 0
            and budget_analysis["remaining_minutes"] > 0
        )
    )

    expected_oversized_ids = {

        activity["activity_id"]

        for activity in activities

        if activity["estimated_minutes"]
        > budget["daily_available_minutes"]
    }

    actual_oversized_ids = {

        activity["activity_id"]

        for activity in oversized_activities
    }

    oversized_validation = (

        expected_oversized_ids == actual_oversized_ids

        and len(actual_oversized_ids)
        == len(oversized_activities)
    )

    checks = {
        "workload_accounting_valid": workload_valid,

        "time_distribution_valid": distribution_valid,

        "learning_budget_valid": budget_valid,

        "budget_balance_valid": balance_valid,

        "oversized_activity_detection_valid": (
            oversized_validation
        )
    }

    return {
        "is_valid": all(checks.values()),
        **checks
    }


# ==========================================
# Generate Time Estimation Recommendations
# ==========================================

def generate_time_recommendations(
    budget_analysis: dict,
    oversized_activities: list[dict]
) -> list[str]:

    recommendations = []

    if budget_analysis["budget_status"] == "insufficient":

        recommendations.append(
            "The complete learning workload exceeds "
            "the available time budget. Prioritize "
            "essential activities and their prerequisites "
            "during budget allocation."
        )

    elif budget_analysis["budget_status"] == "fully_utilized":

        recommendations.append(
            "The estimated workload exactly matches "
            "the available budget. No additional "
            "time buffer is currently available."
        )

    else:

        recommendations.append(
            "The estimated workload fits the available "
            "learning budget. Remaining time may be used "
            "for additional review or practical exercises."
        )

    if oversized_activities:

        recommendations.append(
            "Some activities exceed the daily learning "
            "capacity. Plan them across multiple sessions "
            "without violating prerequisite relationships."
        )

    recommendations.append(
        "Do not reduce activity durations automatically "
        "to force the workload into the available budget."
    )

    return recommendations


# ==========================================
# Unified Learning Time Estimation
# ==========================================

def estimate_learning_time(
    activity_profile: dict
) -> dict:

    validate_time_estimation_input(
        activity_profile
    )

    activities = activity_profile["activities"]

    developer = activity_profile["developer_profile"]

    # Step 1: Calculate available learning time.

    budget = calculate_learning_budget(
        developer
    )

    # Step 2: Calculate complete workload.

    workload = calculate_learning_workload(
        activities
    )

    # Step 3: Compare workload with available time.

    budget_analysis = analyze_learning_budget(
        workload,
        budget
    )

    # Step 4: Detect activities requiring multiple sessions.

    oversized_activities = identify_oversized_activities(
        activities,
        budget["daily_available_minutes"]
    )

    # Step 5: Validate time accounting.

    validation = validate_learning_time_estimation(
        activities,
        workload,
        budget,
        budget_analysis,
        oversized_activities
    )

    if not validation["is_valid"]:

        raise RuntimeError(
            "Learning time estimation validation failed."
        )

    # Step 6: Generate recommendations.

    recommendations = generate_time_recommendations(
        budget_analysis,
        oversized_activities
    )

    # Step 7: Preserve original activity profile.

    result = deepcopy(activity_profile)

    result["status"] = "time_estimated"

    result["time_estimation"] = {

        "learning_budget": budget,

        "learning_workload": workload,

        "budget_analysis": budget_analysis,

        "total_oversized_activities": len(
            oversized_activities
        ),

        "oversized_activities": oversized_activities,

        "recommendations": recommendations
    }

    result["summary"].update({

        "total_estimated_minutes": workload[
            "total_estimated_minutes"
        ],

        "total_estimated_hours": workload[
            "total_estimated_hours"
        ],

        "total_available_learning_minutes": budget[
            "total_available_minutes"
        ],

        "daily_available_learning_minutes": budget[
            "daily_available_minutes"
        ],

        "budget_status": budget_analysis[
            "budget_status"
        ],

        "workload_fits_budget": budget_analysis[
            "workload_fits_budget"
        ],

        "remaining_learning_minutes": budget_analysis[
            "remaining_minutes"
        ],

        "learning_time_deficit_minutes": budget_analysis[
            "deficit_minutes"
        ],

        "budget_utilization_percentage": budget_analysis[
            "budget_utilization_percentage"
        ],

        "minimum_estimated_completion_days": (
            budget_analysis[
                "minimum_estimated_completion_days"
            ]
        ),

        "total_oversized_activities": len(
            oversized_activities
        )
    })

    result["validation"] = {
        **validation,

        "relevance_analysis_validation": deepcopy(
            activity_profile["validation"]
        )
    }

    if not budget_analysis["workload_fits_budget"]:

        result["warnings"].append(
            "The estimated workload exceeds "
            "the developer's available learning budget."
        )

    if oversized_activities:

        result["warnings"].append(
            "Some activities require more than "
            "one daily learning session."
        )

    result["warnings"] = list(dict.fromkeys(
        result["warnings"]
    ))

    result["limitations"].extend([

        "Completion days are a theoretical minimum "
        "based on total workload and daily capacity.",

        "Budget sufficiency does not guarantee "
        "that a valid dependency-aware schedule exists.",

        "Learning durations are heuristic estimates "
        "rather than measured completion times.",

        "No activity has been removed, shortened "
        "or scheduled during time estimation.",

        "Oversized activities have been identified "
        "but not divided into learning sessions.",

        "Practical task recommendations from Step 14.8 "
        "are not included in the current workload."
    ])

    result["limitations"] = list(dict.fromkeys(
        result["limitations"]
    ))

    return result
