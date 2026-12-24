
from collections import Counter


ACTIVITY_TYPES = {
    "repository_orientation",
    "technology_learning",
    "skill_assessment",
    "skill_clarification",
    "technology_review",
    "file_review",
    "learning_group_review",
    "knowledge_review"
}


ACTION_ACTIVITY_MAPPING = {
    "learn": "technology_learning",
    "assess_first": "skill_assessment",
    "clarify_declaration": "skill_clarification",
    "review_repository_usage": "technology_review"
}


# Initial duration estimates.
# These will be personalized in later steps.

BASE_ACTIVITY_MINUTES = {
    "repository_orientation": 30,
    "technology_learning": 60,
    "skill_assessment": 15,
    "skill_clarification": 10,
    "technology_review": 20,
    "file_review": 30,
    "learning_group_review": 60,
    "knowledge_review": 30
}


# ==========================================
# Validate Input Profiles
# ==========================================

def validate_activity_input_profiles(
    skill_gap_profile: dict,
    learning_order_profile: dict
) -> str:

    repository_id = skill_gap_profile.get(
        "repository_id"
    )

    if (
        not repository_id
        or repository_id
        != learning_order_profile.get("repository_id")
    ):
        raise ValueError(
            "Input profiles must belong "
            "to the same repository."
        )

    if not skill_gap_profile.get(
        "validation", {}
    ).get("is_valid", False):

        raise ValueError(
            "A valid skill gap profile is required."
        )

    if not learning_order_profile.get(
        "validation", {}
    ).get("is_valid", False):

        raise ValueError(
            "A valid learning order profile is required."
        )

    skill_architecture_timestamp = (
        skill_gap_profile.get("input_profiles", {})
        .get("architecture_profile_generated_at")
    )

    learning_architecture_timestamp = (
        learning_order_profile.get(
            "architecture_profile_generated_at"
        )
    )

    skill_file_timestamp = (
        skill_gap_profile.get("input_profiles", {})
        .get("important_file_profile_generated_at")
    )

    learning_file_timestamp = (
        learning_order_profile.get(
            "important_file_profile_generated_at"
        )
    )

    if (
        not skill_architecture_timestamp
        or not skill_file_timestamp
        or skill_architecture_timestamp
        != learning_architecture_timestamp
        or skill_file_timestamp
        != learning_file_timestamp
    ):

        raise ValueError(
            "Skill gap and learning order profiles "
            "are inconsistent. Regenerate the profiles."
        )

    return repository_id


# ==========================================
# Create Standard Learning Activity
# ==========================================

def create_learning_activity(
    activity_type: str,
    title: str,
    description: str,
    priority: str,
    estimated_minutes: int,
    learning_objectives: list[str],
    source_files: list[str] | None = None,
    technologies: list[str] | None = None,
    source_reference: dict | None = None
) -> dict:

    if activity_type not in ACTIVITY_TYPES:
        raise ValueError(
            f"Unsupported activity type: {activity_type}"
        )

    if priority not in {
        "critical", "high", "medium", "low"
    }:
        raise ValueError(
            f"Invalid activity priority: {priority}"
        )

    if estimated_minutes <= 0:
        raise ValueError(
            "Activity duration must be positive."
        )

    return {
        "activity_type": activity_type,
        "title": title,
        "description": description,
        "priority": priority,
        "estimated_minutes": estimated_minutes,
        "learning_objectives": learning_objectives,
        "source_files": sorted(set(source_files or [])),
        "technologies": sorted(set(technologies or [])),
        "source_reference": source_reference or {},
        "prerequisite_activity_ids": []
    }


# ==========================================
# Generate Repository Orientation
# ==========================================

def generate_orientation_activity() -> dict:

    return create_learning_activity(
        activity_type="repository_orientation",

        title="Understand the repository",

        description=(
            "Explore the repository structure, "
            "purpose, technologies and main components."
        ),

        priority="high",

        estimated_minutes=BASE_ACTIVITY_MINUTES[
            "repository_orientation"
        ],

        learning_objectives=[
            "Understand the repository purpose",
            "Identify major application components",
            "Understand the detected technology stack"
        ]
    )


# ==========================================
# Generate Technology Activities
# ==========================================

def generate_technology_activities(
    skill_gap_profile: dict
) -> list[dict]:

    activities = []

    for recommendation in skill_gap_profile[
        "learning_recommendations"
    ]:

        technology = recommendation[
            "technology_name"
        ]

        action = recommendation[
            "recommended_action"
        ]

        activity_type = ACTION_ACTIVITY_MAPPING[
            action
        ]

        if action == "learn":

            title = f"Learn {technology}"

            objectives = [
                f"Understand the fundamentals of {technology}",
                f"Understand how {technology} is used "
                "in the repository"
            ]

        elif action == "assess_first":

            title = f"Assess familiarity with {technology}"

            objectives = [
                f"Evaluate existing knowledge of {technology}",
                "Determine whether additional learning is needed"
            ]

        elif action == "clarify_declaration":

            title = f"Clarify {technology} skill declaration"

            objectives = [
                f"Resolve conflicting declarations "
                f"about {technology}"
            ]

        else:

            title = f"Review repository usage of {technology}"

            objectives = [
                f"Identify repository-specific uses "
                f"of {technology}",
                "Review relevant implementation patterns"
            ]

        source_files = [
            file["file_path"]
            for file in recommendation.get(
                "associated_files", []
            )
        ]

        activity = create_learning_activity(
            activity_type=activity_type,

            title=title,

            description=recommendation[
                "recommendation"
            ],

            priority=recommendation[
                "personalized_priority"
            ],

            estimated_minutes=BASE_ACTIVITY_MINUTES[
                activity_type
            ],

            learning_objectives=objectives,

            source_files=source_files,

            technologies=[technology],

            source_reference={
                "source_type": "skill_gap_recommendation",

                "normalized_key": recommendation[
                    "normalized_key"
                ],

                "match_status": recommendation[
                    "match_status"
                ],

                "recommended_action": action,

                "personalized_priority_score": (
                    recommendation[
                        "personalized_priority_score"
                    ]
                )
            }
        )

        activity["warnings"] = recommendation.get(
            "warnings", []
        )

        activities.append(activity)

    return activities


# ==========================================
# Convert File Priority
# ==========================================

def convert_file_priority(
    file_priority: str
) -> str:

    mapping = {
        "essential": "high",
        "recommended": "medium",
        "supporting": "low",
        "optional": "low"
    }

    return mapping.get(
        file_priority,
        "medium"
    )


# ==========================================
# Generate Repository File Activities
# ==========================================

def generate_file_activities(
    learning_order_profile: dict
) -> list[dict]:

    activities = []

    for group in learning_order_profile[
        "ordered_learning_groups"
    ]:

        group_id = group["group_id"]

        files = group.get("files", [])

        if not files:
            raise ValueError(
                f"Learning group {group_id} has no files."
            )

        file_paths = [
            file["file_path"]
            for file in files
        ]

        is_circular = group.get(
            "is_circular", False
        )

        objectives = []

        for file in files:

            objectives.extend(
                file.get("learning_objectives", [])
            )

        objectives = list(
            dict.fromkeys(objectives)
        )

        if not objectives:

            objectives = [
                "Understand the responsibilities "
                "of the associated repository files"
            ]

        if is_circular:

            activity_type = "learning_group_review"

            title = (
                f"Study interconnected files: {group_id}"
            )

            description = (
                "Review these mutually dependent files "
                "together because a strict internal "
                "learning order cannot be established."
            )

        else:

            activity_type = "file_review"

            title = (
                "Review " + ", ".join(file_paths)
            )

            description = (
                "Understand file responsibilities, "
                "implementation and repository relationships."
            )

        estimated_minutes = group.get(
            "estimated_review_minutes",
            BASE_ACTIVITY_MINUTES[activity_type]
        )

        activity = create_learning_activity(
            activity_type=activity_type,

            title=title,

            description=description,

            priority=convert_file_priority(
                group.get("priority", "recommended")
            ),

            estimated_minutes=max(
                1, int(estimated_minutes)
            ),

            learning_objectives=objectives,

            source_files=file_paths,

            source_reference={
                "source_type": "dependency_learning_group",

                "group_id": group_id,

                "learning_position": group[
                    "learning_position"
                ],

                "prerequisite_groups": group.get(
                    "prerequisite_groups", []
                ),

                "is_circular": is_circular
            }
        )

        activities.append(activity)

    return activities


# ==========================================
# Generate Knowledge Review
# ==========================================

def generate_knowledge_review_activity() -> dict:

    return create_learning_activity(
        activity_type="knowledge_review",

        title="Review onboarding knowledge",

        description=(
            "Consolidate repository understanding "
            "and identify remaining learning needs."
        ),

        priority="medium",

        estimated_minutes=BASE_ACTIVITY_MINUTES[
            "knowledge_review"
        ],

        learning_objectives=[
            "Summarize the repository architecture",
            "Review completed learning objectives",
            "Identify unresolved skill gaps",
            "Identify remaining onboarding questions"
        ]
    )


# ==========================================
# Assign Unique Activity IDs
# ==========================================

def assign_activity_ids(
    activities: list[dict]
) -> list[dict]:

    return [
        {
            **activity,

            "activity_id": f"activity_{position:04d}",

            "generation_order": position
        }

        for position, activity in enumerate(
            activities,
            start=1
        )
    ]


# ==========================================
# Validate Generated Activities
# ==========================================

def validate_generated_activities(
    activities: list[dict],
    skill_gap_profile: dict,
    learning_order_profile: dict
) -> dict:

    activity_ids = [
        activity["activity_id"]
        for activity in activities
    ]

    unique_ids_valid = (
        len(activity_ids)
        == len(set(activity_ids))
    )

    activity_types_valid = all(
        activity["activity_type"] in ACTIVITY_TYPES
        for activity in activities
    )

    duration_valid = all(
        activity["estimated_minutes"] > 0
        for activity in activities
    )

    expected_technology_keys = [
        recommendation["normalized_key"]
        for recommendation in skill_gap_profile[
            "learning_recommendations"
        ]
    ]

    generated_technology_keys = [
        activity["source_reference"]["normalized_key"]
        for activity in activities
        if activity["source_reference"].get(
            "source_type"
        ) == "skill_gap_recommendation"
    ]

    technology_coverage_valid = (
        Counter(expected_technology_keys)
        == Counter(generated_technology_keys)
    )

    expected_groups = [
        group["group_id"]
        for group in learning_order_profile[
            "ordered_learning_groups"
        ]
    ]

    generated_groups = [
        activity["source_reference"]["group_id"]
        for activity in activities
        if activity["source_reference"].get(
            "source_type"
        ) == "dependency_learning_group"
    ]

    group_coverage_valid = (
        expected_groups == generated_groups
    )

    expected_files = [
        file["file_path"]
        for file in learning_order_profile[
            "file_learning_sequence"
        ]
    ]

    generated_files = [
        file_path
        for activity in activities
        if activity["activity_type"] in {
            "file_review",
            "learning_group_review"
        }
        for file_path in activity["source_files"]
    ]

    file_coverage_valid = (
        Counter(expected_files)
        == Counter(generated_files)
    )

    checks = {
        "unique_activity_ids_valid": unique_ids_valid,
        "activity_types_valid": activity_types_valid,
        "duration_valid": duration_valid,
        "technology_coverage_valid": technology_coverage_valid,
        "learning_group_coverage_valid": group_coverage_valid,
        "file_coverage_valid": file_coverage_valid
    }

    return {
        "is_valid": all(checks.values()),
        **checks
    }


# ==========================================
# Unified Learning Activity Generation
# ==========================================

def generate_learning_activities(
    skill_gap_profile: dict,
    learning_order_profile: dict
) -> dict:

    repository_id = validate_activity_input_profiles(
        skill_gap_profile,
        learning_order_profile
    )

    # Step 1: Generate individual activities.

    orientation = generate_orientation_activity()

    technology_activities = (
        generate_technology_activities(
            skill_gap_profile
        )
    )

    file_activities = generate_file_activities(
        learning_order_profile
    )

    knowledge_review = (
        generate_knowledge_review_activity()
    )

    # Step 2: Combine generated activities.

    activities = [
        orientation,
        *technology_activities,
        *file_activities,
        knowledge_review
    ]

    # Step 3: Assign unique IDs.

    activities = assign_activity_ids(
        activities
    )

    # Step 4: Validate activity coverage.

    validation = validate_generated_activities(
        activities,
        skill_gap_profile,
        learning_order_profile
    )

    if not validation["is_valid"]:

        raise RuntimeError(
            "Learning activity validation failed."
        )

    # Step 5: Calculate summary metrics.

    type_distribution = Counter(
        activity["activity_type"]
        for activity in activities
    )

    priority_distribution = Counter(
        activity["priority"]
        for activity in activities
    )

    total_minutes = sum(
        activity["estimated_minutes"]
        for activity in activities
    )

    developer = skill_gap_profile[
        "developer_profile"
    ]

    warnings = list(dict.fromkeys(
        skill_gap_profile.get("warnings", [])
        + learning_order_profile.get("warnings", [])
    ))

    warnings.append(
        "Activities have been generated but not "
        "scheduled or assigned activity prerequisites."
    )

    # Step 6: Return the activity profile.

    return {
        "repository_id": repository_id,

        "profile_version": "1.0",

        "status": "activities_generated",

        "developer_profile": developer,

        "summary": {
            "total_activities": len(activities),

            "total_technology_activities": len(
                technology_activities
            ),

            "total_file_learning_activities": len(
                file_activities
            ),

            "total_technology_learning_activities": (
                type_distribution.get(
                    "technology_learning", 0
                )
            ),

            "total_skill_assessment_activities": (
                type_distribution.get(
                    "skill_assessment", 0
                )
            ),

            "total_skill_clarification_activities": (
                type_distribution.get(
                    "skill_clarification", 0
                )
            ),

            "total_estimated_minutes": total_minutes,

            "total_estimated_hours": round(
                total_minutes / 60, 2
            ),

            "available_learning_hours": developer[
                "total_learning_hours"
            ]
        },

        "activity_type_distribution": dict(
            type_distribution
        ),

        "priority_distribution": dict(
            priority_distribution
        ),

        "activities": activities,

        "validation": validation,

        "warnings": warnings,

        "limitations": [
            "Activity durations are initial estimates.",

            "Generation order is not the final "
            "learning schedule.",

            "Activity prerequisites will be assigned "
            "during dependency management.",

            "Experience and learning preferences "
            "have not been applied yet.",

            "Unreported skills are assessment activities, "
            "not confirmed learning gaps.",

            "Activities have not been allocated "
            "within the developer's time budget."
        ]
    }
