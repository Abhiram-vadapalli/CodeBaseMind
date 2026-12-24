
from copy import deepcopy
from collections import Counter
from math import ceil

from backend.analysis.learning_activity_generator import (
    ACTIVITY_TYPES
)


# ==========================================
# Experience Configuration
# ==========================================

EXPERIENCE_CONFIGURATION = {

    "beginner": {
        "learning_depth": "foundational",
        "guidance_level": "detailed",

        "duration_multipliers": {
            "repository_orientation": 1.30,
            "technology_learning": 1.50,
            "skill_assessment": 1.00,
            "skill_clarification": 1.00,
            "technology_review": 1.25,
            "file_review": 1.40,
            "learning_group_review": 1.50,
            "knowledge_review": 1.20
        }
    },

    "intermediate": {
        "learning_depth": "implementation",
        "guidance_level": "moderate",

        "duration_multipliers": {
            activity_type: 1.00
            for activity_type in ACTIVITY_TYPES
        }
    },

    "advanced": {
        "learning_depth": "architectural",
        "guidance_level": "minimal",

        "duration_multipliers": {
            "repository_orientation": 0.80,
            "technology_learning": 0.75,
            "skill_assessment": 1.00,
            "skill_clarification": 1.00,
            "technology_review": 0.80,
            "file_review": 0.80,
            "learning_group_review": 0.85,
            "knowledge_review": 0.85
        }
    }
}


# ==========================================
# Experience-Based Learning Objectives
# ==========================================

EXPERIENCE_OBJECTIVES = {

    "beginner": {

        "repository_orientation": [
            "Understand basic repository terminology",
            "Identify the purpose of major folders"
        ],

        "technology_learning": [
            "Understand essential concepts and terminology",
            "Study a simple introductory example",
            "Connect foundational concepts to repository usage"
        ],

        "technology_review": [
            "Refresh essential concepts where necessary",
            "Identify familiar patterns in repository code"
        ],

        "file_review": [
            "Understand the purpose of the file",
            "Trace the implementation step by step",
            "Identify important variables and functions"
        ],

        "learning_group_review": [
            "Understand each file individually",
            "Trace relationships between interconnected files"
        ],

        "knowledge_review": [
            "Explain learned concepts in simple terms",
            "Identify topics requiring additional guidance"
        ]
    },

    "intermediate": {

        "repository_orientation": [
            "Identify application boundaries and workflows"
        ],

        "technology_learning": [
            "Understand common implementation patterns",
            "Relate technology concepts to existing code"
        ],

        "technology_review": [
            "Compare familiar patterns with repository usage"
        ],

        "file_review": [
            "Trace data flow and function interactions",
            "Understand implementation responsibilities"
        ],

        "learning_group_review": [
            "Trace interactions between dependent components",
            "Understand shared implementation responsibilities"
        ],

        "knowledge_review": [
            "Summarize implementation workflows",
            "Identify remaining technical knowledge gaps"
        ]
    },

    "advanced": {

        "repository_orientation": [
            "Identify architectural boundaries",
            "Understand major integration points"
        ],

        "technology_learning": [
            "Establish essential technology fundamentals",
            "Examine repository-specific implementation choices",
            "Identify relevant technical trade-offs"
        ],

        "technology_review": [
            "Evaluate repository-specific usage patterns",
            "Identify integration constraints"
        ],

        "file_review": [
            "Examine architectural responsibilities",
            "Identify coupling and implementation constraints",
            "Evaluate relevant design trade-offs"
        ],

        "learning_group_review": [
            "Analyze relationships between coupled components",
            "Identify dependency and architectural constraints"
        ],

        "knowledge_review": [
            "Summarize architectural understanding",
            "Identify unresolved design questions"
        ]
    }
}


# ==========================================
# Validate Activity Profile
# ==========================================

def validate_experience_input(
    activity_profile: dict
) -> str:

    if not activity_profile.get(
        "validation", {}
    ).get("is_valid", False):

        raise ValueError(
            "A valid learning activity profile is required."
        )

    if activity_profile.get("status") != (
        "activities_generated"
    ):

        raise ValueError(
            "Expected an original generated activity profile."
        )

    if not activity_profile.get("repository_id"):

        raise ValueError(
            "Repository ID is required."
        )

    developer = activity_profile.get(
        "developer_profile", {}
    )

    experience_level = developer.get(
        "experience_level"
    )

    if experience_level not in EXPERIENCE_CONFIGURATION:

        raise ValueError(
            f"Unsupported experience level: "
            f"{experience_level}"
        )

    return experience_level


# ==========================================
# Adjust Activity Duration
# ==========================================

def calculate_experience_duration(
    base_minutes: int,
    activity_type: str,
    experience_level: str
) -> dict:

    if activity_type not in ACTIVITY_TYPES:

        raise ValueError(
            f"Unsupported activity type: {activity_type}"
        )

    if experience_level not in EXPERIENCE_CONFIGURATION:

        raise ValueError(
            f"Unsupported experience level: "
            f"{experience_level}"
        )

    if (
        type(base_minutes) is not int
        or base_minutes <= 0
    ):

        raise ValueError(
            "Base duration must be a positive integer."
        )

    multiplier = EXPERIENCE_CONFIGURATION[
        experience_level
    ]["duration_multipliers"][activity_type]

    adjusted_minutes = max(
        1,
        ceil(round(base_minutes * multiplier, 8))
    )

    return {
        "base_estimated_minutes": base_minutes,

        "experience_duration_multiplier": multiplier,

        "experience_adjusted_minutes": adjusted_minutes,

        "duration_change_minutes": (
            adjusted_minutes - base_minutes
        )
    }


# ==========================================
# Personalize Learning Objectives
# ==========================================

def personalize_learning_objectives(
    original_objectives: list[str],
    activity_type: str,
    experience_level: str
) -> list[str]:

    additional_objectives = (
        EXPERIENCE_OBJECTIVES[experience_level]
        .get(activity_type, [])
    )

    # Preserve original repository-specific objectives.

    return list(dict.fromkeys(
        original_objectives
        + additional_objectives
    ))


# ==========================================
# Generate Learning Guidance
# ==========================================

def generate_experience_guidance(
    activity_type: str,
    experience_level: str
) -> str:

    # Skill assessments and clarifications
    # must preserve their original purpose.

    if activity_type == "skill_assessment":

        return (
            "Assess actual familiarity with this "
            "technology before assigning further learning."
        )

    if activity_type == "skill_clarification":

        return (
            "Resolve conflicting skill declarations "
            "before deciding whether learning is required."
        )

    if experience_level == "beginner":

        return (
            "Use step-by-step explanations, "
            "foundational concepts and simple examples. "
            "Avoid assuming prior repository knowledge."
        )

    if experience_level == "intermediate":

        return (
            "Focus on implementation patterns, "
            "repository workflows and technical relationships."
        )

    if activity_type == "technology_learning":

        return (
            "Cover essential fundamentals of the unfamiliar "
            "technology before examining advanced usage. "
            "Do not assume familiarity based on overall "
            "developer experience."
        )

    return (
        "Focus on architectural responsibilities, "
        "integration patterns, design trade-offs "
        "and repository-specific constraints."
    )


# ==========================================
# Personalize Individual Activity
# ==========================================

def personalize_activity_by_experience(
    activity: dict,
    experience_level: str
) -> dict:

    configuration = EXPERIENCE_CONFIGURATION[
        experience_level
    ]

    activity_type = activity["activity_type"]

    duration = calculate_experience_duration(
        activity["estimated_minutes"],
        activity_type,
        experience_level
    )

    original_objectives = list(
        activity["learning_objectives"]
    )

    personalized_objectives = (
        personalize_learning_objectives(
            original_objectives,
            activity_type,
            experience_level
        )
    )

    learning_depth = configuration[
        "learning_depth"
    ]

    guidance_level = configuration[
        "guidance_level"
    ]

    if activity_type == "skill_assessment":

        learning_depth = "assessment"
        guidance_level = "assessment_first"

    elif activity_type == "skill_clarification":

        learning_depth = "clarification"
        guidance_level = "clarification_first"

    elif activity_type == "technology_learning":

        # Overall experience does not establish
        # proficiency in an unfamiliar technology.

        if experience_level != "beginner":

            learning_depth = "foundations_and_application"

    return {

        **deepcopy(activity),

        "experience_level": experience_level,

        "learning_depth": learning_depth,

        "guidance_level": guidance_level,

        "experience_guidance": (
            generate_experience_guidance(
                activity_type,
                experience_level
            )
        ),

        "original_learning_objectives": (
            original_objectives
        ),

        "learning_objectives": (
            personalized_objectives
        ),

        **duration,

        "estimated_minutes": duration[
            "experience_adjusted_minutes"
        ]
    }


# ==========================================
# Validate Personalized Activities
# ==========================================

def validate_experience_personalization(
    original_activities: list[dict],
    personalized_activities: list[dict]
) -> dict:

    original_ids = [
        activity["activity_id"]
        for activity in original_activities
    ]

    personalized_ids = [
        activity["activity_id"]
        for activity in personalized_activities
    ]

    activity_preservation_valid = (

        original_ids == personalized_ids

        and len(original_ids)
        == len(set(original_ids))
    )

    preserved_fields = [
        "activity_id",
        "activity_type",
        "title",
        "description",
        "priority",
        "source_files",
        "technologies",
        "source_reference",
        "prerequisite_activity_ids",
        "generation_order"
    ]

    metadata_preservation_valid = all(

        original.get(field)
        == personalized.get(field)

        for original, personalized in zip(
            original_activities,
            personalized_activities
        )

        for field in preserved_fields
    )

    objective_preservation_valid = all(

        set(original["learning_objectives"])
        .issubset(
            personalized["learning_objectives"]
        )

        for original, personalized in zip(
            original_activities,
            personalized_activities
        )
    )

    duration_valid = all(

        type(activity["estimated_minutes"]) is int

        and activity["estimated_minutes"] > 0

        and activity["estimated_minutes"]
        == activity["experience_adjusted_minutes"]

        and activity["duration_change_minutes"]
        == (
            activity["estimated_minutes"]
            - activity["base_estimated_minutes"]
        )

        for activity in personalized_activities
    )

    base_duration_preservation_valid = all(

        original["estimated_minutes"]
        == personalized["base_estimated_minutes"]

        for original, personalized in zip(
            original_activities,
            personalized_activities
        )
    )

    checks = {

        "activity_preservation_valid": (
            activity_preservation_valid
        ),

        "metadata_preservation_valid": (
            metadata_preservation_valid
        ),

        "objective_preservation_valid": (
            objective_preservation_valid
        ),

        "duration_valid": duration_valid,

        "base_duration_preservation_valid": (
            base_duration_preservation_valid
        )
    }

    return {
        "is_valid": all(checks.values()),
        **checks
    }


# ==========================================
# Unified Experience Personalization
# ==========================================

def personalize_learning_activities_by_experience(
    activity_profile: dict
) -> dict:

    experience_level = validate_experience_input(
        activity_profile
    )

    original_activities = activity_profile[
        "activities"
    ]

    personalized_activities = [

        personalize_activity_by_experience(
            activity,
            experience_level
        )

        for activity in original_activities
    ]

    validation = (
        validate_experience_personalization(
            original_activities,
            personalized_activities
        )
    )

    if not validation["is_valid"]:

        raise RuntimeError(
            "Experience personalization validation failed."
        )

    base_minutes = sum(
        activity["estimated_minutes"]
        for activity in original_activities
    )

    personalized_minutes = sum(
        activity["estimated_minutes"]
        for activity in personalized_activities
    )

    duration_change = (
        personalized_minutes - base_minutes
    )

    duration_change_percentage = (

        round(
            duration_change / base_minutes * 100,
            2
        )

        if base_minutes
        else None
    )

    depth_distribution = Counter(

        activity["learning_depth"]

        for activity in personalized_activities
    )

    guidance_distribution = Counter(

        activity["guidance_level"]

        for activity in personalized_activities
    )

    duration_distribution = Counter(

        "increased"

        if activity["duration_change_minutes"] > 0

        else "decreased"

        if activity["duration_change_minutes"] < 0

        else "unchanged"

        for activity in personalized_activities
    )

    result = deepcopy(activity_profile)

    result["status"] = "experience_personalized"

    result["experience_personalization"] = {

        "experience_level": experience_level,

        "configuration": deepcopy(
            EXPERIENCE_CONFIGURATION[experience_level]
        ),

        "base_total_estimated_minutes": base_minutes,

        "personalized_total_estimated_minutes": (
            personalized_minutes
        ),

        "total_duration_change_minutes": (
            duration_change
        ),

        "duration_change_percentage": (
            duration_change_percentage
        ),

        "learning_depth_distribution": dict(
            depth_distribution
        ),

        "guidance_level_distribution": dict(
            guidance_distribution
        ),

        "duration_adjustment_distribution": dict(
            duration_distribution
        )
    }

    result["summary"].update({

        "base_total_estimated_minutes": base_minutes,

        "base_total_estimated_hours": round(
            base_minutes / 60, 2
        ),

        "total_estimated_minutes": (
            personalized_minutes
        ),

        "total_estimated_hours": round(
            personalized_minutes / 60, 2
        ),

        "total_duration_change_minutes": (
            duration_change
        ),

        "total_experience_personalized_activities": len(
            personalized_activities
        )
    })

    result["activities"] = personalized_activities

    result["validation"] = {

        **validation,

        "activity_generation_validation": deepcopy(
            activity_profile["validation"]
        )
    }

    result["warnings"] = list(dict.fromkeys(

        result.get("warnings", [])

        + [
            "Experience-adjusted durations are heuristic "
            "estimates and are not yet scheduled."
        ]
    ))

    # Remove the outdated limitation from Step 14.7.1.

    result["limitations"] = [

        limitation

        for limitation in result.get("limitations", [])

        if limitation != (
            "Experience and learning preferences "
            "have not been applied yet."
        )
    ]

    result["limitations"].extend([

        "Experience personalization uses the declared "
        "experience level rather than measured proficiency.",

        "Overall developer experience does not establish "
        "familiarity with individual technologies.",

        "Learning preferences have not been applied yet.",

        "Duration estimates have not been calibrated "
        "against actual learning performance."
    ])

    result["limitations"] = list(dict.fromkeys(
        result["limitations"]
    ))

    return result
