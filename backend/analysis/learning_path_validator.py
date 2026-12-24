
import re
import math
import json
import networkx as nx

from copy import deepcopy
from collections import Counter

from backend.schemas.developer_profile import DeveloperProfile

from backend.analysis.learning_time_estimator import (
    calculate_learning_budget
)

from backend.analysis.learning_relevance_analyzer import (
    classify_relevance
)

from backend.analysis.daily_schedule_generator import (
    validate_daily_schedule
)


# ==========================================
# Validation Result Helper
# ==========================================

def create_validation_result(
    category: str,
    checks: dict
) -> dict:

    failed_checks = [
        name
        for name, passed in checks.items()
        if not passed
    ]

    return {
        "category": category,
        "is_valid": not failed_checks,
        "total_checks": len(checks),
        "passed_checks": (
            len(checks) - len(failed_checks)
        ),
        "failed_checks": failed_checks,
        "checks": checks
    }


# ==========================================
# Validate Developer and Repository
# ==========================================

def validate_profile_identity(
    profile: dict
) -> dict:

    developer = deepcopy(
        profile["developer_profile"]
    )

    declared_hours = developer.pop(
        "total_learning_hours",
        None
    )

    validated_developer = DeveloperProfile.model_validate(
        developer
    )

    expected_budget = calculate_learning_budget(
        developer
    )

    actual_budget = profile[
        "time_estimation"
    ]["learning_budget"]

    checks = {

        "repository_id_valid": bool(
            re.fullmatch(
                r"repo_[a-f0-9]{32}",
                profile["repository_id"]
            )
        ),

        "developer_profile_valid": True,

        "developer_learning_hours_valid": (

            declared_hours is not None

            and math.isclose(
                declared_hours,
                validated_developer.total_learning_hours,
                abs_tol=0.01
            )
        ),

        "developer_budget_consistency_valid": (
            expected_budget == actual_budget
        ),

        "profile_status_valid": (
            profile["status"] == "schedule_generated"
        )
    }

    return create_validation_result(
        "profile_identity",
        checks
    )


# ==========================================
# Validate Activity Integrity
# ==========================================

def validate_activity_integrity(
    profile: dict
) -> dict:

    activities = profile["activities"]

    activity_ids = [
        activity["activity_id"]
        for activity in activities
    ]

    generation_orders = [
        activity["generation_order"]
        for activity in activities
    ]

    learning_positions = [
        activity["learning_position"]
        for activity in activities
    ]

    checks = {

        "activities_available": bool(activities),

        "unique_activity_ids_valid": (
            len(activity_ids) == len(set(activity_ids))
        ),

        "generation_order_valid": (
            sorted(generation_orders)
            == list(range(1, len(activities) + 1))
        ),

        "learning_position_valid": (
            learning_positions
            == list(range(1, len(activities) + 1))
        ),

        "activity_duration_valid": all(

            type(activity["estimated_minutes"]) is int

            and activity["estimated_minutes"] > 0

            for activity in activities
        ),

        "orientation_activity_valid": (

            sum(
                activity["activity_type"]
                == "repository_orientation"
                for activity in activities
            ) == 1

            and activities[0]["activity_type"]
            == "repository_orientation"
        ),

        "knowledge_review_activity_valid": (

            sum(
                activity["activity_type"]
                == "knowledge_review"
                for activity in activities
            ) == 1

            and activities[-1]["activity_type"]
            == "knowledge_review"
        ),

        "total_activity_count_valid": (

            len(activities)

            == profile["summary"]["total_activities"]
        )
    }

    return create_validation_result(
        "activity_integrity",
        checks
    )


# ==========================================
# Validate Personalization
# ==========================================

def validate_personalization(
    profile: dict
) -> dict:

    activities = profile["activities"]

    developer = profile["developer_profile"]

    experience_level = developer["experience_level"]

    learning_preference = developer["learning_preference"]

    total_minutes = sum(
        activity["estimated_minutes"]
        for activity in activities
    )

    method_totals = Counter()

    for activity in activities:

        method_totals.update(
            activity["learning_time_distribution"][
                "minute_distribution"
            ]
        )

    checks = {

        "experience_level_consistency_valid": all(

            activity["experience_level"]
            == experience_level

            for activity in activities
        ),

        "experience_duration_valid": all(

            activity["estimated_minutes"]

            == activity["experience_adjusted_minutes"]

            == math.ceil(
                round(
                    activity["base_estimated_minutes"]
                    * activity["experience_duration_multiplier"],
                    8
                )
            )

            for activity in activities
        ),

        "learning_preference_consistency_valid": all(

            activity["learning_preference"]
            == learning_preference

            for activity in activities
        ),

        "learning_method_duration_valid": all(

            sum(
                activity["learning_time_distribution"][
                    "minute_distribution"
                ].values()
            ) == activity["estimated_minutes"]

            and all(
                type(minutes) is int and minutes >= 0

                for minutes in activity[
                    "learning_time_distribution"
                ]["minute_distribution"].values()
            )

            for activity in activities
        ),

        "learning_objective_preservation_valid": all(

            set(
                activity["original_learning_objectives"]
            ).issubset(
                activity["learning_objectives"]
            )

            for activity in activities
        ),

        "personalized_workload_valid": (

            total_minutes

            == profile["summary"]["total_estimated_minutes"]

            == profile["time_estimation"][
                "learning_workload"
            ]["total_estimated_minutes"]
        ),

        "learning_method_totals_valid": (

            dict(method_totals)

            == profile["time_estimation"][
                "learning_workload"
            ]["learning_method_minutes"]
        )
    }

    return create_validation_result(
        "personalization",
        checks
    )


# ==========================================
# Validate Relevance Scores
# ==========================================

def validate_relevance_scores(
    profile: dict
) -> dict:

    activities = profile["activities"]

    assigned_task = profile[
        "developer_profile"
    ].get("assigned_task")

    task_available = bool(
        assigned_task and assigned_task.strip()
    )

    score_range_valid = True

    combined_score_valid = True

    classification_valid = True

    scoring_mode_valid = True

    for activity in activities:

        objective_score = activity[
            "objective_relevance_score"
        ]

        task_score = activity[
            "task_relevance_score"
        ]

        combined_score = activity[
            "combined_relevance_score"
        ]

        score_range_valid &= (

            0 <= objective_score <= 100

            and 0 <= combined_score <= 100

            and (
                task_score is None
                or 0 <= task_score <= 100
            )
        )

        if task_available:

            if task_score is None:

                combined_score_valid = False

                continue

            expected_score = round(

                objective_score * 0.40

                + task_score * 0.60,

                2
            )

            expected_mode = "objectives_and_task"

        else:

            expected_score = objective_score

            expected_mode = "objectives_only"

            if task_score is not None:

                combined_score_valid = False

        combined_score_valid &= math.isclose(

            combined_score,

            expected_score,

            abs_tol=0.000001
        )

        classification_valid &= (

            activity["relevance_level"]

            == classify_relevance(combined_score)
        )

        scoring_mode_valid &= (

            activity["relevance_scoring_mode"]

            == expected_mode
        )

    ranking = profile[
        "relevance_analysis"
    ]["relevance_ranking"]

    expected_ranking = sorted(

        activities,

        key=lambda activity: (

            -activity["combined_relevance_score"],

            activity["generation_order"]
        )
    )

    ranking_valid = (

        [
            (
                item["activity_id"],
                item["combined_relevance_score"]
            )

            for item in ranking
        ]

        == [

            (
                activity["activity_id"],
                activity["combined_relevance_score"]
            )

            for activity in expected_ranking
        ]
    )

    checks = {

        "score_range_valid": score_range_valid,

        "combined_score_valid": combined_score_valid,

        "relevance_classification_valid": classification_valid,

        "relevance_scoring_mode_valid": scoring_mode_valid,

        "relevance_ranking_valid": ranking_valid
    }

    return create_validation_result(
        "relevance",
        checks
    )


# ==========================================
# Validate Activity Dependencies
# ==========================================

def validate_dependency_integrity(
    profile: dict
) -> dict:

    activities = profile["activities"]

    dependency_profile = profile[
        "activity_dependencies"
    ]

    activity_ids = [
        activity["activity_id"]
        for activity in activities
    ]

    positions = {
        activity_id: position

        for position, activity_id in enumerate(
            activity_ids
        )
    }

    graph = nx.DiGraph()

    graph.add_nodes_from(activity_ids)

    for activity in activities:

        for prerequisite in activity[
            "prerequisite_activity_ids"
        ]:

            graph.add_edge(
                prerequisite,
                activity["activity_id"]
            )

    saved_edges = {

        (
            edge["prerequisite_activity_id"],
            edge["dependent_activity_id"]
        )

        for edge in dependency_profile["edges"]
    }

    checks = {

        "dependency_nodes_valid": (
            set(graph.nodes) == set(activity_ids)
        ),

        "dependency_graph_acyclic": (
            nx.is_directed_acyclic_graph(graph)
        ),

        "dependency_edges_valid": (

            set(graph.edges) == saved_edges

            and len(saved_edges)
            == len(dependency_profile["edges"])
        ),

        "dependency_node_count_valid": (

            graph.number_of_nodes()

            == dependency_profile["total_nodes"]
        ),

        "dependency_edge_count_valid": (

            graph.number_of_edges()

            == dependency_profile["total_edges"]
        ),

        "dependency_learning_order_valid": all(

            source in positions

            and target in positions

            and positions[source] < positions[target]

            for source, target in graph.edges
        ),

        "saved_learning_order_valid": (

            dependency_profile["learning_order"]

            == activity_ids
        ),

        "dependent_activity_mapping_valid": all(

            set(activity["dependent_activity_ids"])

            == set(graph.successors(
                activity["activity_id"]
            ))

            for activity in activities
        )
    }

    return create_validation_result(
        "dependency_integrity",
        checks
    )


# ==========================================
# Validate Budget Allocation
# ==========================================

def validate_allocation_integrity(
    profile: dict
) -> dict:

    allocation = profile["budget_allocation"]

    summary = allocation["summary"]

    activities = profile["activities"]

    allocated = allocation["allocated_activities"]

    deferred = allocation["deferred_activities"]

    original_lookup = {

        activity["activity_id"]: activity

        for activity in activities
    }

    allocated_ids = [
        activity["activity_id"]
        for activity in allocated
    ]

    deferred_ids = [
        activity["activity_id"]
        for activity in deferred
    ]

    allocated_set = set(allocated_ids)

    allocated_minutes = sum(
        activity["estimated_minutes"]
        for activity in allocated
    )

    deferred_minutes = sum(
        activity["estimated_minutes"]
        for activity in deferred
    )

    available_minutes = profile[
        "time_estimation"
    ]["learning_budget"]["total_available_minutes"]

    original_minutes = sum(
        activity["estimated_minutes"]
        for activity in activities
    )

    expected_status = (

        "fully_allocated"

        if not deferred

        else "partially_allocated"

        if allocated

        else "no_activities_allocated"
    )

    checks = {

        "activity_partition_valid": (

            Counter(allocated_ids + deferred_ids)

            == Counter(original_lookup.keys())
        ),

        "allocation_exclusivity_valid": (

            not allocated_set.intersection(deferred_ids)
        ),

        "allocated_id_mapping_valid": (

            allocated_ids

            == allocation["allocated_activity_ids"]
        ),

        "deferred_id_mapping_valid": (

            deferred_ids

            == allocation["deferred_activity_ids"]
        ),

        "allocation_metadata_valid": all(

            activity["activity_id"] in original_lookup

            and all(

                activity.get(key) == value

                for key, value in original_lookup[
                    activity["activity_id"]
                ].items()
            )

            for activity in allocated + deferred
        ),

        "allocation_status_valid": (

            summary["allocation_status"] == expected_status

            and all(
                activity["allocation_status"] == "allocated"
                for activity in allocated
            )

            and all(
                activity["allocation_status"] == "deferred"
                for activity in deferred
            )
        ),

        "allocation_count_valid": (

            len(allocated)
            == summary["total_allocated_activities"]

            and len(deferred)
            == summary["total_deferred_activities"]
        ),

        "allocation_workload_valid": (

            allocated_minutes + deferred_minutes

            == original_minutes

            == summary["total_workload_minutes"]
        ),

        "allocation_duration_valid": (

            allocated_minutes
            == summary["total_allocated_minutes"]

            and deferred_minutes
            == summary["total_deferred_minutes"]
        ),

        "budget_limit_valid": (

            allocated_minutes <= available_minutes

            and summary["total_available_minutes"]
            == available_minutes
        ),

        "budget_balance_valid": (

            summary["remaining_budget_minutes"] >= 0

            and allocated_minutes

            + summary["remaining_budget_minutes"]

            == available_minutes
        ),

        "allocated_prerequisites_valid": all(

            set(
                activity["prerequisite_activity_ids"]
            ).issubset(allocated_set)

            for activity in allocated
        )
    }

    return create_validation_result(
        "budget_allocation",
        checks
    )


# ==========================================
# Validate Daily Schedule Integrity
# ==========================================

def validate_schedule_integrity(
    profile: dict
) -> dict:

    daily_schedule = profile["daily_schedule"]

    days = daily_schedule["days"]

    allocation = profile["budget_allocation"]

    allocated = allocation["allocated_activities"]

    budget = profile[
        "time_estimation"
    ]["learning_budget"]

    # Reuse the existing detailed schedule validator.

    existing_validation = validate_daily_schedule(
        days,
        allocated,
        budget
    )

    sessions = [

        session

        for day in days

        for session in day["sessions"]
    ]

    scheduled_ids = {
        session["activity_id"]
        for session in sessions
    }

    allocated_ids = set(
        allocation["allocated_activity_ids"]
    )

    deferred_ids = set(
        allocation["deferred_activity_ids"]
    )

    total_scheduled_minutes = sum(
        day["scheduled_minutes"]
        for day in days
    )

    total_remaining_minutes = sum(
        day["remaining_minutes"]
        for day in days
    )

    session_counts = Counter(
        session["activity_id"]
        for session in sessions
    )

    summary = daily_schedule["summary"]

    checks = {

        "detailed_schedule_validation_valid": (
            existing_validation["is_valid"]
        ),

        "scheduled_activity_coverage_valid": (
            scheduled_ids == allocated_ids
        ),

        "deferred_activity_exclusion_valid": (
            not scheduled_ids.intersection(deferred_ids)
        ),

        "scheduled_workload_valid": (

            total_scheduled_minutes

            == allocation["summary"][
                "total_allocated_minutes"
            ]

            == summary["total_scheduled_minutes"]
        ),

        "remaining_budget_consistency_valid": (

            total_remaining_minutes

            == allocation["summary"][
                "remaining_budget_minutes"
            ]

            == summary[
                "total_unscheduled_budget_minutes"
            ]
        ),

        "session_count_valid": (

            len(sessions)

            == summary["total_learning_sessions"]
        ),

        "activity_session_count_valid": (

            dict(session_counts)

            == daily_schedule["activity_session_counts"]

            and all(

                session["total_activity_sessions"]

                == session_counts[session["activity_id"]]

                for session in sessions
            )
        ),

        "scheduled_day_count_valid": (

            sum(bool(day["sessions"]) for day in days)

            == summary["total_scheduled_days"]
        ),

        "full_workload_status_valid": (

            summary["full_learning_workload_scheduled"]

            == (not bool(deferred_ids))
        )
    }

    result = create_validation_result(
        "daily_schedule",
        checks
    )

    result["detailed_schedule_validation"] = (
        existing_validation
    )

    return result


# ==========================================
# Validate Cross-Module Consistency
# ==========================================

def validate_cross_module_consistency(
    profile: dict
) -> dict:

    summary = profile["summary"]

    workload = profile[
        "time_estimation"
    ]["learning_workload"]

    allocation = profile[
        "budget_allocation"
    ]["summary"]

    schedule = profile[
        "daily_schedule"
    ]["summary"]

    checks = {

        "workload_consistency_valid": (

            summary["total_estimated_minutes"]

            == workload["total_estimated_minutes"]

            == allocation["total_workload_minutes"]
        ),

        "allocated_workload_consistency_valid": (

            summary["total_allocated_minutes"]

            == allocation["total_allocated_minutes"]

            == schedule["total_scheduled_minutes"]
        ),

        "deferred_workload_consistency_valid": (

            summary["total_deferred_minutes"]

            == allocation["total_deferred_minutes"]
        ),

        "remaining_budget_consistency_valid": (

            allocation["remaining_budget_minutes"]

            == schedule["total_unscheduled_budget_minutes"]
        ),

        "activity_count_consistency_valid": (

            summary["total_activities"]

            == workload["total_activities"]

            == allocation["total_activities"]
        ),

        "scheduled_activity_count_valid": (

            allocation["total_allocated_activities"]

            == schedule["total_scheduled_activities"]
        ),

        "previous_module_validation_valid": (

            profile["validation"]["is_valid"] is True
        )
    }

    return create_validation_result(
        "cross_module_consistency",
        checks
    )


# ==========================================
# Execute Validation Safely
# ==========================================

def run_validation_category(
    category: str,
    validator,
    profile: dict
) -> dict:

    try:

        return validator(profile)

    except (
        KeyError,
        TypeError,
        ValueError,
        IndexError,
        AttributeError,
        OverflowError
    ) as error:

        result = create_validation_result(

            category,

            {
                "required_structure_valid": False
            }
        )

        result["error_type"] = type(error).__name__

        return result


# ==========================================
# Unified Learning Path Validation
# ==========================================

def validate_personalized_learning_path(
    profile: dict
) -> dict:

    if not isinstance(profile, dict):

        raise ValueError(
            "Learning path profile must be a dictionary."
        )

    validators = [

        (
            "profile_identity",
            validate_profile_identity
        ),

        (
            "activity_integrity",
            validate_activity_integrity
        ),

        (
            "personalization",
            validate_personalization
        ),

        (
            "relevance",
            validate_relevance_scores
        ),

        (
            "dependency_integrity",
            validate_dependency_integrity
        ),

        (
            "budget_allocation",
            validate_allocation_integrity
        ),

        (
            "daily_schedule",
            validate_schedule_integrity
        ),

        (
            "cross_module_consistency",
            validate_cross_module_consistency
        )
    ]

    category_results = [

        run_validation_category(
            category,
            validator,
            profile
        )

        for category, validator in validators
    ]

    # Verify JSON compatibility.

    try:

        json.dumps(profile, allow_nan=False)

        json_valid = True

    except (TypeError, ValueError, OverflowError):

        json_valid = False

    category_results.append(

        create_validation_result(

            "serialization",

            {
                "json_serialization_valid": json_valid
            }
        )
    )

    failed_categories = [

        result["category"]

        for result in category_results

        if not result["is_valid"]
    ]

    errors = [

        f"{result['category']}: {check}"

        for result in category_results

        for check in result["failed_checks"]
    ]

    total_checks = sum(

        result["total_checks"]

        for result in category_results
    )

    passed_checks = sum(

        result["passed_checks"]

        for result in category_results
    )

    is_valid = not failed_categories

    if not is_valid:

        readiness = "invalid_learning_path"

    else:

        allocation = profile[
            "budget_allocation"
        ]["summary"]

        if allocation["total_allocated_activities"] == 0:

            readiness = "valid_empty_learning_path"

        elif allocation["total_deferred_activities"] > 0:

            readiness = "valid_partial_learning_path"

        else:

            readiness = "valid_complete_learning_path"

    return {

        "is_valid": is_valid,

        "readiness": readiness,

        "total_validation_categories": len(
            category_results
        ),

        "passed_validation_categories": (

            len(category_results)
            - len(failed_categories)
        ),

        "total_checks": total_checks,

        "passed_checks": passed_checks,

        "failed_checks": total_checks - passed_checks,

        "validation_pass_percentage": round(

            passed_checks / total_checks * 100,

            2
        ),

        "failed_categories": failed_categories,

        "errors": errors,

        "category_results": category_results
    }


# ==========================================
# Finalize Validated Learning Path
# ==========================================

def finalize_validated_learning_path(
    profile: dict
) -> dict:

    validation = validate_personalized_learning_path(
        profile
    )

    result = deepcopy(profile)

    result["learning_path_validation"] = validation

    result["status"] = (

        "learning_path_validated"

        if validation["is_valid"]

        else "learning_path_invalid"
    )

    result["validation"] = {

        "is_valid": validation["is_valid"],

        "centralized_validation_passed": (
            validation["is_valid"]
        ),

        "schedule_generation_validation": deepcopy(
            profile.get("validation", {})
        )
    }

    result.setdefault("summary", {}).update({

        "learning_path_valid": validation["is_valid"],

        "learning_path_readiness": validation["readiness"],

        "total_final_validation_checks": (
            validation["total_checks"]
        ),

        "passed_final_validation_checks": (
            validation["passed_checks"]
        ),

        "failed_final_validation_checks": (
            validation["failed_checks"]
        )
    })

    if not validation["is_valid"]:

        result.setdefault("warnings", []).append(
            "The personalized learning path failed "
            "centralized validation."
        )

    result.setdefault("limitations", []).extend([

        "Centralized validation verifies structural "
        "and accounting consistency, not actual "
        "developer learning outcomes.",

        "A valid partial learning path may contain "
        "deferred activities and incomplete objectives.",

        "Repository dependency accuracy and learning "
        "duration estimates remain subject to limitations."
    ])

    result["limitations"] = list(dict.fromkeys(
        result["limitations"]
    ))

    return result
