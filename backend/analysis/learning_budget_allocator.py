
from copy import deepcopy
from collections import Counter

import networkx as nx


PRIORITY_LEVELS = {
    "critical": 1,
    "high": 2,
    "medium": 3,
    "low": 4
}


# ==========================================
# Validate Input Profile
# ==========================================

def validate_budget_allocation_input(
    activity_profile: dict
) -> None:

    if not activity_profile.get(
        "validation", {}
    ).get("is_valid", False):

        raise ValueError(
            "A valid activity profile is required."
        )

    if activity_profile.get("status") != (
        "dependencies_managed"
    ):

        raise ValueError(
            "Expected a dependency-managed activity profile."
        )

    activities = activity_profile.get("activities", [])

    if not activities:
        raise ValueError("No learning activities found.")

    activity_ids = [
        activity["activity_id"]
        for activity in activities
    ]

    if len(activity_ids) != len(set(activity_ids)):

        raise ValueError(
            "Duplicate activity IDs detected."
        )

    for activity in activities:

        minutes = activity["estimated_minutes"]

        if type(minutes) is not int or minutes <= 0:

            raise ValueError(
                "Activity durations must be positive integers."
            )

    budget = activity_profile[
        "time_estimation"
    ]["learning_budget"]["total_available_minutes"]

    if type(budget) is not int or budget <= 0:

        raise ValueError(
            "Available learning budget must be positive."
        )


# ==========================================
# Reconstruct Activity Dependency Graph
# ==========================================

def reconstruct_activity_graph(
    activities: list[dict]
) -> nx.DiGraph:

    graph = nx.DiGraph()

    activity_ids = {
        activity["activity_id"]
        for activity in activities
    }

    graph.add_nodes_from(activity_ids)

    for activity in activities:

        activity_id = activity["activity_id"]

        for prerequisite_id in activity.get(
            "prerequisite_activity_ids", []
        ):

            if prerequisite_id not in activity_ids:

                raise ValueError(
                    f"Unknown prerequisite: {prerequisite_id}"
                )

            graph.add_edge(
                prerequisite_id,
                activity_id
            )

    if not nx.is_directed_acyclic_graph(graph):

        raise ValueError(
            "Circular activity dependencies detected."
        )

    return graph


# ==========================================
# Generate Allocation Ranking
# ==========================================

def rank_activities_for_allocation(
    activities: list[dict]
) -> list[dict]:

    def ranking_key(activity):

        activity_type = activity["activity_type"]

        # Orientation receives first preference.
        # Full knowledge review receives last preference.

        if activity_type == "repository_orientation":
            boundary_priority = 0

        elif activity_type == "knowledge_review":
            boundary_priority = 2

        else:
            boundary_priority = 1

        return (
            boundary_priority,

            PRIORITY_LEVELS[
                activity["priority"]
            ],

            -activity["combined_relevance_score"],

            activity["learning_position"],

            activity["activity_id"]
        )

    return sorted(
        activities,
        key=ranking_key
    )


# ==========================================
# Calculate Prerequisite Allocation Cost
# ==========================================

def calculate_allocation_package(
    activity_id: str,
    graph: nx.DiGraph,
    activity_lookup: dict,
    allocated_ids: set
) -> dict:

    prerequisite_ids = nx.ancestors(
        graph,
        activity_id
    )

    required_ids = (
        prerequisite_ids | {activity_id}
    ) - allocated_ids

    required_minutes = sum(

        activity_lookup[item]["estimated_minutes"]

        for item in required_ids
    )

    ordered_required_ids = sorted(

        required_ids,

        key=lambda item: activity_lookup[item][
            "learning_position"
        ]
    )

    return {
        "activity_id": activity_id,

        "required_activity_ids": ordered_required_ids,

        "total_required_activities": len(
            required_ids
        ),

        "required_minutes": required_minutes
    }


# ==========================================
# Allocate Learning Activities
# ==========================================

def allocate_learning_activities(
    activities: list[dict],
    graph: nx.DiGraph,
    available_minutes: int
) -> dict:

    activity_lookup = {
        activity["activity_id"]: activity
        for activity in activities
    }

    ranked_activities = rank_activities_for_allocation(
        activities
    )

    allocated_ids = set()

    allocation_reasons = {}

    remaining_minutes = available_minutes

    allocation_log = []

    for activity in ranked_activities:

        activity_id = activity["activity_id"]

        if activity_id in allocated_ids:
            continue

        package = calculate_allocation_package(
            activity_id,
            graph,
            activity_lookup,
            allocated_ids
        )

        required_minutes = package["required_minutes"]

        if required_minutes > remaining_minutes:

            allocation_log.append({

                "activity_id": activity_id,

                "decision": "deferred",

                "required_minutes": required_minutes,

                "remaining_minutes": remaining_minutes
            })

            continue

        # Allocate the activity together with all
        # of its outstanding prerequisites.

        for required_id in package[
            "required_activity_ids"
        ]:

            allocated_ids.add(required_id)

            if required_id == activity_id:

                allocation_reasons[required_id] = (
                    "Selected by priority and relevance."
                )

            else:

                allocation_reasons[required_id] = (
                    f"Required prerequisite for {activity_id}."
                )

        remaining_minutes -= required_minutes

        allocation_log.append({

            "activity_id": activity_id,

            "decision": "allocated",

            "allocated_activity_ids": package[
                "required_activity_ids"
            ],

            "allocated_minutes": required_minutes,

            "remaining_minutes": remaining_minutes
        })

    return {
        "allocated_ids": allocated_ids,

        "allocation_reasons": allocation_reasons,

        "remaining_minutes": remaining_minutes,

        "allocation_log": allocation_log
    }


# ==========================================
# Classify Allocated and Deferred Activities
# ==========================================

def classify_allocated_activities(
    activities: list[dict],
    graph: nx.DiGraph,
    allocation_result: dict
) -> tuple[list[dict], list[dict]]:

    allocated_ids = allocation_result[
        "allocated_ids"
    ]

    remaining_minutes = allocation_result[
        "remaining_minutes"
    ]

    activity_lookup = {
        activity["activity_id"]: activity
        for activity in activities
    }

    allocated_activities = []

    deferred_activities = []

    # Preserve the existing dependency-aware order.

    for original_activity in activities:

        activity = deepcopy(original_activity)

        activity_id = activity["activity_id"]

        if activity_id in allocated_ids:

            activity.update({

                "allocation_status": "allocated",

                "allocation_position": (
                    len(allocated_activities) + 1
                ),

                "allocated_minutes": activity[
                    "estimated_minutes"
                ],

                "allocation_reason": allocation_result[
                    "allocation_reasons"
                ][activity_id]
            })

            allocated_activities.append(activity)

        else:

            missing_prerequisites = sorted(

                nx.ancestors(graph, activity_id)
                - allocated_ids
            )

            package = calculate_allocation_package(
                activity_id,
                graph,
                activity_lookup,
                allocated_ids
            )

            activity.update({

                "allocation_status": "deferred",

                "allocated_minutes": 0,

                "deferred_minutes": activity[
                    "estimated_minutes"
                ],

                "missing_prerequisite_activity_ids": (
                    missing_prerequisites
                ),

                "required_package_minutes": package[
                    "required_minutes"
                ],

                "additional_minutes_required": max(
                    0,
                    package["required_minutes"]
                    - remaining_minutes
                ),

                "allocation_reason": (
                    "Activity and its outstanding "
                    "prerequisites cannot fit within "
                    "the remaining learning budget."
                )
            })

            deferred_activities.append(activity)

    return allocated_activities, deferred_activities


# ==========================================
# Validate Budget Allocation
# ==========================================

def validate_budget_allocation(
    original_activities: list[dict],
    allocated_activities: list[dict],
    deferred_activities: list[dict],
    available_minutes: int,
    remaining_minutes: int
) -> dict:

    original_ids = [
        activity["activity_id"]
        for activity in original_activities
    ]

    allocated_ids = [
        activity["activity_id"]
        for activity in allocated_activities
    ]

    deferred_ids = [
        activity["activity_id"]
        for activity in deferred_activities
    ]

    allocated_set = set(allocated_ids)

    positions = {
        activity_id: position
        for position, activity_id in enumerate(
            allocated_ids
        )
    }

    original_lookup = {
        activity["activity_id"]: activity
        for activity in original_activities
    }

    allocated_minutes = sum(

        activity["estimated_minutes"]

        for activity in allocated_activities
    )

    deferred_minutes = sum(

        activity["estimated_minutes"]

        for activity in deferred_activities
    )

    original_minutes = sum(

        activity["estimated_minutes"]

        for activity in original_activities
    )

    checks = {

        "activity_preservation_valid": (
            Counter(original_ids)
            == Counter(allocated_ids + deferred_ids)
        ),

        "allocation_exclusivity_valid": (
            not allocated_set.intersection(deferred_ids)
        ),

        "budget_limit_valid": (
            allocated_minutes <= available_minutes
            and remaining_minutes >= 0
        ),

        "budget_balance_valid": (
            allocated_minutes + remaining_minutes
            == available_minutes
        ),

        "workload_preservation_valid": (
            allocated_minutes + deferred_minutes
            == original_minutes
        ),

        "prerequisite_preservation_valid": all(

            set(
                activity["prerequisite_activity_ids"]
            ).issubset(allocated_set)

            for activity in allocated_activities
        ),

        "dependency_order_valid": all(

            prerequisite_id in positions

            and positions[prerequisite_id]
            < positions[activity["activity_id"]]

            for activity in allocated_activities

            for prerequisite_id in activity[
                "prerequisite_activity_ids"
            ]
        ),

        "metadata_preservation_valid": all(

            activity.get(key) == value

            for activity in (
                allocated_activities + deferred_activities
            )

            for key, value in original_lookup[
                activity["activity_id"]
            ].items()
        )
    }

    return {
        "is_valid": all(checks.values()),
        **checks
    }


# ==========================================
# Unified Learning Budget Allocation
# ==========================================

def allocate_learning_budget(
    activity_profile: dict
) -> dict:

    validate_budget_allocation_input(
        activity_profile
    )

    activities = activity_profile["activities"]

    available_minutes = activity_profile[
        "time_estimation"
    ]["learning_budget"]["total_available_minutes"]

    graph = reconstruct_activity_graph(
        activities
    )

    allocation = allocate_learning_activities(
        activities,
        graph,
        available_minutes
    )

    allocated, deferred = classify_allocated_activities(
        activities,
        graph,
        allocation
    )

    remaining_minutes = allocation[
        "remaining_minutes"
    ]

    validation = validate_budget_allocation(
        activities,
        allocated,
        deferred,
        available_minutes,
        remaining_minutes
    )

    if not validation["is_valid"]:

        raise RuntimeError(
            "Learning budget allocation validation failed."
        )

    allocated_minutes = sum(
        activity["estimated_minutes"]
        for activity in allocated
    )

    deferred_minutes = sum(
        activity["estimated_minutes"]
        for activity in deferred
    )

    total_minutes = (
        allocated_minutes + deferred_minutes
    )

    if not deferred:

        allocation_status = "fully_allocated"

    elif not allocated:

        allocation_status = "no_activities_allocated"

    else:

        allocation_status = "partially_allocated"

    allocated_priority_distribution = Counter(
        activity["priority"]
        for activity in allocated
    )

    deferred_priority_distribution = Counter(
        activity["priority"]
        for activity in deferred
    )

    summary = {

        "allocation_status": allocation_status,

        "total_activities": len(activities),

        "total_allocated_activities": len(allocated),

        "total_deferred_activities": len(deferred),

        "total_available_minutes": available_minutes,

        "total_workload_minutes": total_minutes,

        "total_allocated_minutes": allocated_minutes,

        "total_allocated_hours": round(
            allocated_minutes / 60, 2
        ),

        "total_deferred_minutes": deferred_minutes,

        "total_deferred_hours": round(
            deferred_minutes / 60, 2
        ),

        "remaining_budget_minutes": remaining_minutes,

        "allocated_budget_utilization_percentage": round(
            allocated_minutes / available_minutes * 100,
            2
        ),

        "workload_coverage_percentage": round(
            allocated_minutes / total_minutes * 100,
            2
        ),

        "activity_coverage_percentage": round(
            len(allocated) / len(activities) * 100,
            2
        ),

        "total_deferred_critical_activities": (
            deferred_priority_distribution.get(
                "critical", 0
            )
        ),

        "knowledge_review_allocated": any(
            activity["activity_type"] == "knowledge_review"
            for activity in allocated
        )
    }

    result = deepcopy(activity_profile)

    result["status"] = "budget_allocated"

    # Preserve all original activities.
    # Store allocated and deferred activities separately.

    result["budget_allocation"] = {

        "algorithm": (
            "Greedy prerequisite-aware budget allocation"
        ),

        "summary": summary,

        "allocated_activities": allocated,

        "deferred_activities": deferred,

        "allocated_activity_ids": [
            activity["activity_id"]
            for activity in allocated
        ],

        "deferred_activity_ids": [
            activity["activity_id"]
            for activity in deferred
        ],

        "allocated_priority_distribution": dict(
            allocated_priority_distribution
        ),

        "deferred_priority_distribution": dict(
            deferred_priority_distribution
        ),

        "allocation_log": allocation[
            "allocation_log"
        ]
    }

    result["summary"].update(summary)

    result["validation"] = {

        **validation,

        "dependency_management_validation": deepcopy(
            activity_profile["validation"]
        )
    }

    if deferred:

        result["warnings"].append(
            "Some learning activities have been deferred "
            "because of the available time budget."
        )

    if not allocated:

        result["warnings"].append(
            "No complete activity package fits "
            "within the available budget."
        )

    if summary["total_deferred_critical_activities"]:

        result["warnings"].append(
            "One or more critical learning activities "
            "could not be allocated."
        )

    if not summary["knowledge_review_allocated"]:

        result["warnings"].append(
            "The complete onboarding knowledge review "
            "has been deferred."
        )

    result["warnings"] = list(dict.fromkeys(
        result["warnings"]
    ))

    result["limitations"].extend([

        "Greedy allocation does not guarantee "
        "a globally optimal learning activity selection.",

        "Activities are allocated as complete units "
        "without reducing their estimated durations.",

        "Unused budget may remain when no complete "
        "activity package fits.",

        "Workload coverage measures estimated learning "
        "time, not actual developer proficiency.",

        "Deferred activities may leave learning "
        "objectives incomplete.",

        "Daily scheduling and multi-session activity "
        "splitting have not been performed."
    ])

    result["limitations"] = list(dict.fromkeys(
        result["limitations"]
    ))

    return result
