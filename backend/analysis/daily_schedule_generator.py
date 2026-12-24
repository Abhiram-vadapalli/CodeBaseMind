
from copy import deepcopy
from collections import Counter


# ==========================================
# Validate Schedule Input
# ==========================================

def validate_schedule_input(
    activity_profile: dict
) -> None:

    if not activity_profile.get(
        "validation", {}
    ).get("is_valid", False):

        raise ValueError(
            "A valid learning activity profile is required."
        )

    if activity_profile.get("status") != "budget_allocated":

        raise ValueError(
            "Expected a budget-allocated activity profile."
        )

    budget = activity_profile[
        "time_estimation"
    ]["learning_budget"]

    days = budget["available_days"]

    daily_minutes = budget["daily_available_minutes"]

    if type(days) is not int or not 1 <= days <= 90:
        raise ValueError("Invalid available days.")

    if (
        type(daily_minutes) is not int
        or not 30 <= daily_minutes <= 720
    ):
        raise ValueError("Invalid daily learning capacity.")

    if budget["total_available_minutes"] != (
        days * daily_minutes
    ):
        raise ValueError("Inconsistent learning budget.")

    activities = activity_profile[
        "budget_allocation"
    ]["allocated_activities"]

    completed_ids = set()

    total_minutes = 0

    for activity in activities:

        activity_id = activity["activity_id"]

        if activity_id in completed_ids:
            raise ValueError("Duplicate allocated activity.")

        if not set(
            activity["prerequisite_activity_ids"]
        ).issubset(completed_ids):

            raise ValueError(
                f"Invalid prerequisite order: {activity_id}"
            )

        minutes = activity["estimated_minutes"]

        if type(minutes) is not int or minutes <= 0:
            raise ValueError("Invalid activity duration.")

        distribution = activity[
            "learning_time_distribution"
        ]["minute_distribution"]

        if any(
            type(value) is not int or value < 0
            for value in distribution.values()
        ):
            raise ValueError("Invalid learning method minutes.")

        if sum(distribution.values()) != minutes:
            raise ValueError(
                "Inconsistent learning method distribution."
            )

        total_minutes += minutes

        completed_ids.add(activity_id)

    if total_minutes > budget["total_available_minutes"]:

        raise ValueError(
            "Allocated activities exceed the learning budget."
        )


# ==========================================
# Initialize Daily Schedule
# ==========================================

def initialize_daily_schedule(
    available_days: int,
    daily_minutes: int
) -> list[dict]:

    return [

        {
            "day_number": day,

            "available_minutes": daily_minutes,

            "scheduled_minutes": 0,

            "remaining_minutes": daily_minutes,

            "sessions": []
        }

        for day in range(1, available_days + 1)
    ]


# ==========================================
# Distribute Learning Method Minutes
# ==========================================

def distribute_session_learning_minutes(
    remaining_distribution: dict,
    session_minutes: int
) -> dict:

    total_remaining = sum(
        remaining_distribution.values()
    )

    if not 0 < session_minutes <= total_remaining:

        raise ValueError(
            "Invalid session duration."
        )

    # Proportionally distribute remaining method
    # minutes using integer arithmetic.

    distribution = {}

    remainders = {}

    for method, minutes in remaining_distribution.items():

        numerator = minutes * session_minutes

        distribution[method] = (
            numerator // total_remaining
        )

        remainders[method] = (
            numerator % total_remaining
        )

    unassigned_minutes = (
        session_minutes - sum(distribution.values())
    )

    ranked_methods = sorted(

        remainders,

        key=lambda method: (
            -remainders[method],
            method
        )
    )

    for method in ranked_methods:

        if unassigned_minutes == 0:
            break

        if distribution[method] < remaining_distribution[method]:

            distribution[method] += 1

            unassigned_minutes -= 1

    if unassigned_minutes != 0:

        raise RuntimeError(
            "Unable to distribute session learning minutes."
        )

    return distribution


# ==========================================
# Create Learning Session
# ==========================================

def create_learning_session(
    activity: dict,
    day_number: int,
    session_number: int,
    session_minutes: int,
    activity_minutes_completed: int,
    day_start_minute: int,
    method_distribution: dict
) -> dict:

    total_activity_minutes = activity[
        "estimated_minutes"
    ]

    completed_after_session = (
        activity_minutes_completed + session_minutes
    )

    return {

        "session_id": (
            f"{activity['activity_id']}"
            f"_session_{session_number:03d}"
        ),

        "activity_id": activity["activity_id"],

        "activity_type": activity["activity_type"],

        "title": activity["title"],

        "description": activity["description"],

        "day_number": day_number,

        "session_number": session_number,

        "priority": activity["priority"],

        "relevance_level": activity["relevance_level"],

        "scheduled_minutes": session_minutes,

        "scheduled_hours": round(
            session_minutes / 60, 2
        ),

        "day_start_minute": day_start_minute,

        "day_end_minute": (
            day_start_minute + session_minutes
        ),

        "activity_total_minutes": total_activity_minutes,

        "activity_minutes_completed_before_session": (
            activity_minutes_completed
        ),

        "activity_minutes_completed_after_session": (
            completed_after_session
        ),

        "activity_remaining_minutes": (
            total_activity_minutes
            - completed_after_session
        ),

        "is_first_session": session_number == 1,

        "is_final_session": (
            completed_after_session == total_activity_minutes
        ),

        "learning_objectives": deepcopy(
            activity["learning_objectives"]
        ),

        "source_files": deepcopy(
            activity["source_files"]
        ),

        "technologies": deepcopy(
            activity["technologies"]
        ),

        "prerequisite_activity_ids": deepcopy(
            activity["prerequisite_activity_ids"]
        ),

        "learning_method_minutes": method_distribution
    }


# ==========================================
# Schedule Allocated Activities
# ==========================================

def schedule_allocated_activities(
    activities: list[dict],
    available_days: int,
    daily_minutes: int
) -> list[dict]:

    schedule = initialize_daily_schedule(
        available_days,
        daily_minutes
    )

    current_day_index = 0

    completed_activity_ids = set()

    for activity in activities:

        activity_id = activity["activity_id"]

        prerequisites = set(
            activity["prerequisite_activity_ids"]
        )

        if not prerequisites.issubset(
            completed_activity_ids
        ):

            raise RuntimeError(
                f"Unscheduled prerequisite for {activity_id}"
            )

        remaining_minutes = activity[
            "estimated_minutes"
        ]

        completed_minutes = 0

        session_number = 1

        remaining_distribution = deepcopy(

            activity["learning_time_distribution"][
                "minute_distribution"
            ]
        )

        activity_sessions = []

        while remaining_minutes > 0:

            # Advance when the current day is full.

            while (

                current_day_index < len(schedule)

                and schedule[current_day_index][
                    "remaining_minutes"
                ] == 0
            ):

                current_day_index += 1

            if current_day_index >= len(schedule):

                raise RuntimeError(
                    "Insufficient daily scheduling capacity."
                )

            day = schedule[current_day_index]

            session_minutes = min(

                remaining_minutes,

                day["remaining_minutes"]
            )

            method_distribution = (
                distribute_session_learning_minutes(
                    remaining_distribution,
                    session_minutes
                )
            )

            session = create_learning_session(

                activity=activity,

                day_number=day["day_number"],

                session_number=session_number,

                session_minutes=session_minutes,

                activity_minutes_completed=completed_minutes,

                day_start_minute=day["scheduled_minutes"],

                method_distribution=method_distribution
            )

            day["sessions"].append(session)

            activity_sessions.append(session)

            day["scheduled_minutes"] += session_minutes

            day["remaining_minutes"] -= session_minutes

            remaining_minutes -= session_minutes

            completed_minutes += session_minutes

            for method, minutes in method_distribution.items():

                remaining_distribution[method] -= minutes

            session_number += 1

        # Preserve the total session count for each activity.

        for session in activity_sessions:

            session["total_activity_sessions"] = len(
                activity_sessions
            )

        completed_activity_ids.add(activity_id)

    return schedule


# ==========================================
# Enrich Daily Schedule
# ==========================================

def enrich_daily_schedule(
    schedule: list[dict],
    total_allocated_minutes: int
) -> list[dict]:

    cumulative_minutes = 0

    completed_activity_ids = set()

    for day in schedule:

        sessions = day["sessions"]

        cumulative_minutes += day["scheduled_minutes"]

        method_distribution = Counter()

        activity_ids = []

        objectives = []

        files = set()

        technologies = set()

        completed_today = []

        for session in sessions:

            activity_ids.append(
                session["activity_id"]
            )

            objectives.extend(
                session["learning_objectives"]
            )

            files.update(
                session["source_files"]
            )

            technologies.update(
                session["technologies"]
            )

            method_distribution.update(
                session["learning_method_minutes"]
            )

            if session["is_final_session"]:

                completed_today.append(
                    session["activity_id"]
                )

                completed_activity_ids.add(
                    session["activity_id"]
                )

        day.update({

            "day_status": (
                "learning_day"
                if sessions
                else "unallocated_day"
            ),

            "total_sessions": len(sessions),

            "total_activities": len(set(activity_ids)),

            "activity_ids": list(
                dict.fromkeys(activity_ids)
            ),

            "scheduled_hours": round(
                day["scheduled_minutes"] / 60, 2
            ),

            "remaining_hours": round(
                day["remaining_minutes"] / 60, 2
            ),

            "daily_utilization_percentage": round(

                day["scheduled_minutes"]
                / day["available_minutes"] * 100,

                2
            ),

            "learning_objectives": list(
                dict.fromkeys(objectives)
            ),

            "source_files": sorted(files),

            "technologies": sorted(technologies),

            "learning_method_minutes": dict(
                method_distribution
            ),

            "planned_activity_completions": completed_today,

            "cumulative_completed_activities": len(
                completed_activity_ids
            ),

            "cumulative_scheduled_minutes": (
                cumulative_minutes
            ),

            "cumulative_workload_percentage": (

                round(
                    cumulative_minutes
                    / total_allocated_minutes * 100,
                    2
                )

                if total_allocated_minutes
                else 0.0
            )
        })

    return schedule


# ==========================================
# Validate Generated Schedule
# ==========================================

def validate_daily_schedule(
    schedule: list[dict],
    activities: list[dict],
    budget: dict
) -> dict:

    activity_lookup = {
        activity["activity_id"]: activity
        for activity in activities
    }

    expected_minutes = {
        activity["activity_id"]: activity["estimated_minutes"]
        for activity in activities
    }

    scheduled_minutes = Counter()

    scheduled_methods = {}

    completed_ids = set()

    session_ids = set()

    dependency_order_valid = True

    session_sequence_valid = True

    daily_capacity_valid = True

    session_accounting_valid = True

    session_counts = Counter()

    for day in schedule:

        cursor = 0

        daily_capacity_valid &= (

            day["available_minutes"]
            == budget["daily_available_minutes"]

            and 0 <= day["scheduled_minutes"]
            <= day["available_minutes"]

            and day["scheduled_minutes"]
            + day["remaining_minutes"]
            == day["available_minutes"]
        )

        for session in day["sessions"]:

            activity_id = session["activity_id"]

            if activity_id not in activity_lookup:

                raise ValueError(
                    "Schedule contains an unknown activity."
                )

            activity = activity_lookup[activity_id]

            minutes = session["scheduled_minutes"]

            if session["session_id"] in session_ids:
                session_sequence_valid = False

            session_ids.add(session["session_id"])

            session_counts[activity_id] += 1

            previous_minutes = scheduled_minutes[
                activity_id
            ]

            dependency_order_valid &= set(

                activity["prerequisite_activity_ids"]

            ).issubset(completed_ids)

            session_sequence_valid &= (

                activity_id not in completed_ids

                and session["session_number"]
                == session_counts[activity_id]

                and session["day_number"]
                == day["day_number"]

                and session["day_start_minute"] == cursor

                and session["day_end_minute"]
                == cursor + minutes

                and session[
                    "activity_minutes_completed_before_session"
                ] == previous_minutes

                and session[
                    "activity_minutes_completed_after_session"
                ] == previous_minutes + minutes

                and session["is_first_session"]
                == (session_counts[activity_id] == 1)

                and session["is_final_session"]
                == (
                    previous_minutes + minutes
                    == expected_minutes[activity_id]
                )
            )

            methods = session["learning_method_minutes"]

            session_accounting_valid &= (

                type(minutes) is int

                and minutes > 0

                and all(
                    type(value) is int and value >= 0
                    for value in methods.values()
                )

                and sum(methods.values()) == minutes
            )

            scheduled_methods.setdefault(
                activity_id, Counter()
            ).update(methods)

            scheduled_minutes[activity_id] += minutes

            cursor += minutes

            if session["is_final_session"]:

                completed_ids.add(activity_id)

        session_accounting_valid &= (
            cursor == day["scheduled_minutes"]
        )

    activity_coverage_valid = (

        dict(scheduled_minutes) == expected_minutes

        and completed_ids == set(expected_minutes)
    )

    method_preservation_valid = all(

        dict(scheduled_methods.get(activity_id, {}))

        == activity["learning_time_distribution"][
            "minute_distribution"
        ]

        for activity_id, activity in activity_lookup.items()
    )

    total_scheduled = sum(
        day["scheduled_minutes"]
        for day in schedule
    )

    total_remaining = sum(
        day["remaining_minutes"]
        for day in schedule
    )

    checks = {

        "day_count_valid": (

            len(schedule) == budget["available_days"]

            and [
                day["day_number"]
                for day in schedule
            ] == list(
                range(1, budget["available_days"] + 1)
            )
        ),

        "daily_capacity_valid": daily_capacity_valid,

        "activity_coverage_valid": activity_coverage_valid,

        "dependency_order_valid": dependency_order_valid,

        "session_sequence_valid": session_sequence_valid,

        "session_accounting_valid": session_accounting_valid,

        "learning_method_preservation_valid": (
            method_preservation_valid
        ),

        "workload_preservation_valid": (

            total_scheduled == sum(expected_minutes.values())
        ),

        "budget_balance_valid": (

            total_scheduled + total_remaining

            == budget["total_available_minutes"]
        )
    }

    return {
        "is_valid": all(checks.values()),
        **checks
    }


# ==========================================
# Unified Daily Schedule Generation
# ==========================================

def generate_daily_learning_schedule(
    activity_profile: dict
) -> dict:

    validate_schedule_input(activity_profile)

    budget = activity_profile[
        "time_estimation"
    ]["learning_budget"]

    allocation = activity_profile[
        "budget_allocation"
    ]

    activities = allocation["allocated_activities"]

    total_allocated_minutes = sum(

        activity["estimated_minutes"]

        for activity in activities
    )

    # Step 1: Generate daily learning sessions.

    schedule = schedule_allocated_activities(

        activities,

        budget["available_days"],

        budget["daily_available_minutes"]
    )

    # Step 2: Enrich each day with learning metadata.

    schedule = enrich_daily_schedule(

        schedule,

        total_allocated_minutes
    )

    # Step 3: Validate the complete schedule.

    validation = validate_daily_schedule(

        schedule,

        activities,

        budget
    )

    if not validation["is_valid"]:

        raise RuntimeError(
            "Daily learning schedule validation failed."
        )

    # Step 4: Calculate schedule statistics.

    sessions = [

        session

        for day in schedule

        for session in day["sessions"]
    ]

    activity_session_counts = Counter(

        session["activity_id"]

        for session in sessions
    )

    learning_days = [

        day["day_number"]

        for day in schedule

        if day["sessions"]
    ]

    total_remaining_minutes = sum(

        day["remaining_minutes"]

        for day in schedule
    )

    summary = {

        "total_available_days": budget["available_days"],

        "total_scheduled_days": len(learning_days),

        "total_unallocated_days": (

            budget["available_days"] - len(learning_days)
        ),

        "total_scheduled_activities": len(activities),

        "total_learning_sessions": len(sessions),

        "total_multi_session_activities": sum(

            count > 1

            for count in activity_session_counts.values()
        ),

        "total_scheduled_minutes": total_allocated_minutes,

        "total_scheduled_hours": round(
            total_allocated_minutes / 60, 2
        ),

        "total_unscheduled_budget_minutes": (
            total_remaining_minutes
        ),

        "total_unscheduled_budget_hours": round(
            total_remaining_minutes / 60, 2
        ),

        "schedule_utilization_percentage": round(

            total_allocated_minutes
            / budget["total_available_minutes"] * 100,

            2
        ),

        "planned_completion_day": (

            max(learning_days)

            if learning_days

            else None
        ),

        "all_allocated_activities_scheduled": True,

        "full_learning_workload_scheduled": not bool(
            allocation["deferred_activities"]
        )
    }

    result = deepcopy(activity_profile)

    result["status"] = "schedule_generated"

    result["daily_schedule"] = {

        "algorithm": (
            "Sequential dependency-aware session scheduling"
        ),

        "summary": summary,

        "daily_learning_capacity_minutes": budget[
            "daily_available_minutes"
        ],

        "days": schedule,

        "activity_session_counts": dict(
            activity_session_counts
        )
    }

    result["summary"].update(summary)

    result["validation"] = {

        **validation,

        "budget_allocation_validation": deepcopy(
            activity_profile["validation"]
        )
    }

    # Remove outdated warnings.

    result["warnings"] = [

        warning

        for warning in result.get("warnings", [])

        if warning != (
            "Activity dependencies have been assigned, "
            "but daily scheduling has not been performed."
        )
    ]

    if not activities:

        result["warnings"].append(
            "No activities were allocated. "
            "The daily schedule contains no learning sessions."
        )

    outdated_limitations = {

        "Daily scheduling and multi-session activity "
        "splitting have not been performed.",

        "Oversized activities have been identified "
        "but not divided into learning sessions.",

        "The generated learning order has not yet been "
        "allocated within the developer's time budget."
    }

    result["limitations"] = [

        limitation

        for limitation in result.get("limitations", [])

        if limitation not in outdated_limitations
    ]

    result["limitations"].extend([

        "Daily sessions represent planned learning time, "
        "not actual developer progress.",

        "Activities may be split at time boundaries "
        "rather than conceptual learning boundaries.",

        "Learning objectives are inherited from activities "
        "and are not yet customized for each session.",

        "The schedule does not include calendar dates, "
        "breaks or real-world interruptions.",

        "Deferred activities remain outside the schedule."
    ])

    result["warnings"] = list(dict.fromkeys(
        result["warnings"]
    ))

    result["limitations"] = list(dict.fromkeys(
        result["limitations"]
    ))

    return result
