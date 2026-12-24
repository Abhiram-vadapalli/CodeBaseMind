
from copy import deepcopy
from collections import Counter


# ==========================================
# Learning Preference Configuration
# ==========================================

LEARNING_PREFERENCE_CONFIGURATION = {

    "hands_on": {
        "learning_approach": "practice_first",
        "time_distribution": {
            "conceptual_learning": 20,
            "practical_exploration": 65,
            "reflection": 15
        }
    },

    "documentation": {
        "learning_approach": "documentation_first",
        "time_distribution": {
            "conceptual_learning": 65,
            "practical_exploration": 20,
            "reflection": 15
        }
    },

    "balanced": {
        "learning_approach": "theory_and_practice",
        "time_distribution": {
            "conceptual_learning": 40,
            "practical_exploration": 45,
            "reflection": 15
        }
    }
}


# ==========================================
# Activity-Specific Learning Instructions
# ==========================================

LEARNING_INSTRUCTIONS = {

    "repository_orientation": {

        "hands_on": [
            "Explore the repository directory structure.",
            "Locate important files and application components.",
            "Trace an existing repository workflow."
        ],

        "documentation": [
            "Read available repository documentation.",
            "Study the directory structure and architecture summary.",
            "Prepare notes describing major components."
        ],

        "balanced": [
            "Review available repository documentation.",
            "Explore important directories and files.",
            "Summarize the repository architecture."
        ]
    },

    "technology_learning": {

        "hands_on": [
            "Study essential technology fundamentals.",
            "Explore relevant repository implementation examples.",
            "Trace how the technology is used in the repository.",
            "Describe a small practice exercise without executing it."
        ],

        "documentation": [
            "Study available technology documentation.",
            "Review essential concepts and terminology.",
            "Read repository-specific implementation examples.",
            "Prepare structured learning notes."
        ],

        "balanced": [
            "Study essential technology concepts.",
            "Explore repository-specific examples.",
            "Connect theoretical concepts to implementation.",
            "Summarize the learned concepts."
        ]
    },

    "technology_review": {

        "hands_on": [
            "Locate repository usage of the technology.",
            "Trace existing implementation patterns.",
            "Identify differences from familiar implementations."
        ],

        "documentation": [
            "Review relevant technology concepts.",
            "Read associated repository files.",
            "Document repository-specific usage patterns."
        ],

        "balanced": [
            "Refresh relevant technology concepts.",
            "Explore existing implementation examples.",
            "Summarize repository-specific usage."
        ]
    },

    "file_review": {

        "hands_on": [
            "Inspect the associated repository file.",
            "Trace important implementation steps.",
            "Identify inputs, outputs and dependencies."
        ],

        "documentation": [
            "Read the file and available documentation.",
            "Study its responsibilities and implementation.",
            "Prepare a structured explanation of the file."
        ],

        "balanced": [
            "Review the purpose of the file.",
            "Explore its implementation and relationships.",
            "Summarize important findings."
        ]
    },

    "learning_group_review": {

        "hands_on": [
            "Explore the interconnected repository files.",
            "Trace relationships between components.",
            "Identify shared responsibilities and dependencies."
        ],

        "documentation": [
            "Study the responsibilities of each file.",
            "Document relationships between components.",
            "Summarize the dependency structure."
        ],

        "balanced": [
            "Review the purpose of each component.",
            "Trace interactions between associated files.",
            "Summarize their shared responsibilities."
        ]
    },

    "knowledge_review": {

        "hands_on": [
            "Revisit important implementation examples.",
            "Explain a repository workflow independently.",
            "Identify remaining practical learning needs."
        ],

        "documentation": [
            "Review learning notes.",
            "Summarize architecture and technology concepts.",
            "Document unresolved questions."
        ],

        "balanced": [
            "Review conceptual learning notes.",
            "Revisit important repository examples.",
            "Identify remaining knowledge gaps."
        ]
    }
}


# ==========================================
# Validate Input Activity Profile
# ==========================================

def validate_preference_input(
    activity_profile: dict
) -> str:

    if not activity_profile.get(
        "validation", {}
    ).get("is_valid", False):

        raise ValueError(
            "A valid activity profile is required."
        )

    if activity_profile.get("status") != (
        "experience_personalized"
    ):

        raise ValueError(
            "Expected an experience-personalized "
            "activity profile."
        )

    if not activity_profile.get("repository_id"):

        raise ValueError(
            "Repository ID is required."
        )

    preference = activity_profile.get(
        "developer_profile", {}
    ).get("learning_preference")

    if preference not in (
        LEARNING_PREFERENCE_CONFIGURATION
    ):

        raise ValueError(
            f"Unsupported learning preference: {preference}"
        )

    return preference


# ==========================================
# Allocate Whole-Minute Learning Time
# ==========================================

def allocate_learning_minutes(
    total_minutes: int,
    percentages: dict[str, int]
) -> dict[str, int]:

    if type(total_minutes) is not int or total_minutes <= 0:

        raise ValueError(
            "Total duration must be a positive integer."
        )

    if not percentages or any(
        type(value) is not int or value < 0
        for value in percentages.values()
    ):

        raise ValueError(
            "Percentages must be non-negative integers."
        )

    if sum(percentages.values()) != 100:

        raise ValueError(
            "Time distribution must total 100 percent."
        )

    # Allocate whole minutes first.

    allocation = {
        category: total_minutes * percentage // 100

        for category, percentage in percentages.items()
    }

    remaining_minutes = (
        total_minutes - sum(allocation.values())
    )

    # Distribute remaining minutes using
    # the largest remainder method.

    ranked_categories = sorted(

        percentages,

        key=lambda category: (
            -(total_minutes * percentages[category] % 100),
            category
        )
    )

    for category in ranked_categories[:remaining_minutes]:

        allocation[category] += 1

    return allocation


# ==========================================
# Generate Learning Instructions
# ==========================================

def generate_preference_instructions(
    activity_type: str,
    preference: str
) -> list[str]:

    if activity_type == "skill_assessment":

        return [
            "Assess existing familiarity with the technology.",
            "Identify concepts that can be explained confidently.",
            "Record topics requiring further assessment.",
            "Do not assume that an unreported skill is unfamiliar."
        ]

    if activity_type == "skill_clarification":

        return [
            "Review conflicting technology declarations.",
            "Clarify the developer's current familiarity.",
            "Update the skill declaration before assigning learning."
        ]

    if activity_type not in LEARNING_INSTRUCTIONS:

        raise ValueError(
            f"Unsupported activity type: {activity_type}"
        )

    return list(
        LEARNING_INSTRUCTIONS[activity_type][preference]
    )


# ==========================================
# Generate Activity Time Distribution
# ==========================================

def generate_activity_time_distribution(
    activity: dict,
    preference: str
) -> dict:

    activity_type = activity["activity_type"]

    total_minutes = activity["estimated_minutes"]

    if activity_type == "skill_assessment":

        percentages = {
            "assessment": 80,
            "reflection": 20
        }

    elif activity_type == "skill_clarification":

        percentages = {
            "clarification": 100
        }

    else:

        percentages = deepcopy(
            LEARNING_PREFERENCE_CONFIGURATION[
                preference
            ]["time_distribution"]
        )

    allocated_minutes = allocate_learning_minutes(
        total_minutes,
        percentages
    )

    return {
        "total_minutes": total_minutes,
        "percentage_distribution": percentages,
        "minute_distribution": allocated_minutes
    }


# ==========================================
# Personalize Individual Activity
# ==========================================

def personalize_activity_by_preference(
    activity: dict,
    preference: str
) -> dict:

    if preference not in LEARNING_PREFERENCE_CONFIGURATION:

        raise ValueError(
            f"Unsupported learning preference: {preference}"
        )

    activity_type = activity["activity_type"]

    learning_approach = (
        LEARNING_PREFERENCE_CONFIGURATION[
            preference
        ]["learning_approach"]
    )

    preference_applied = True

    if activity_type == "skill_assessment":

        learning_approach = "assessment_first"

        preference_applied = False

    elif activity_type == "skill_clarification":

        learning_approach = "clarification_first"

        preference_applied = False

    instructions = generate_preference_instructions(
        activity_type,
        preference
    )

    time_distribution = (
        generate_activity_time_distribution(
            activity,
            preference
        )
    )

    return {

        **deepcopy(activity),

        "learning_preference": preference,

        "learning_approach": learning_approach,

        "preference_applied": preference_applied,

        "learning_instructions": instructions,

        "learning_time_distribution": time_distribution,

        "execution_policy": (
            "Read-only repository exploration. "
            "Do not execute untrusted repository code."
        )
    }


# ==========================================
# Validate Preference Personalization
# ==========================================

def validate_preference_personalization(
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

        and len(original_ids) == len(set(original_ids))
    )

    # All existing activity fields must be preserved.

    metadata_preservation_valid = all(

        all(
            key in personalized
            and personalized[key] == value

            for key, value in original.items()
        )

        for original, personalized in zip(
            original_activities,
            personalized_activities
        )
    )

    time_distribution_valid = all(

        sum(
            activity["learning_time_distribution"][
                "minute_distribution"
            ].values()
        ) == activity["estimated_minutes"]

        and sum(
            activity["learning_time_distribution"][
                "percentage_distribution"
            ].values()
        ) == 100

        and all(
            type(minutes) is int and minutes >= 0

            for minutes in activity[
                "learning_time_distribution"
            ]["minute_distribution"].values()
        )

        for activity in personalized_activities
    )

    instruction_valid = all(

        bool(activity["learning_instructions"])

        for activity in personalized_activities
    )

    special_activity_valid = all(

        (
            activity["learning_approach"]
            == "assessment_first"

            and not activity["preference_applied"]
        )

        if activity["activity_type"] == "skill_assessment"

        else (
            activity["learning_approach"]
            == "clarification_first"

            and not activity["preference_applied"]
        )

        if activity["activity_type"] == "skill_clarification"

        else activity["preference_applied"]

        for activity in personalized_activities
    )

    checks = {
        "activity_preservation_valid": (
            activity_preservation_valid
        ),

        "metadata_preservation_valid": (
            metadata_preservation_valid
        ),

        "time_distribution_valid": (
            time_distribution_valid
        ),

        "instruction_valid": instruction_valid,

        "special_activity_valid": special_activity_valid
    }

    return {
        "is_valid": all(checks.values()),
        **checks
    }


# ==========================================
# Unified Learning Preference Personalization
# ==========================================

def personalize_learning_activities_by_preference(
    activity_profile: dict
) -> dict:

    preference = validate_preference_input(
        activity_profile
    )

    original_activities = activity_profile["activities"]

    personalized_activities = [

        personalize_activity_by_preference(
            activity,
            preference
        )

        for activity in original_activities
    ]

    validation = validate_preference_personalization(
        original_activities,
        personalized_activities
    )

    if not validation["is_valid"]:

        raise RuntimeError(
            "Learning preference personalization failed."
        )

    approach_distribution = Counter(

        activity["learning_approach"]

        for activity in personalized_activities
    )

    total_time_distribution = Counter()

    for activity in personalized_activities:

        total_time_distribution.update(
            activity["learning_time_distribution"][
                "minute_distribution"
            ]
        )

    total_minutes = sum(
        activity["estimated_minutes"]
        for activity in personalized_activities
    )

    if sum(total_time_distribution.values()) != total_minutes:

        raise RuntimeError(
            "Total learning time distribution is inconsistent."
        )

    total_personalized = sum(
        activity["preference_applied"]
        for activity in personalized_activities
    )

    result = deepcopy(activity_profile)

    result["status"] = "preference_personalized"

    result["activities"] = personalized_activities

    result["preference_personalization"] = {

        "learning_preference": preference,

        "configuration": deepcopy(
            LEARNING_PREFERENCE_CONFIGURATION[preference]
        ),

        "total_activities": len(personalized_activities),

        "total_preference_personalized_activities": (
            total_personalized
        ),

        "total_special_purpose_activities": (
            len(personalized_activities) - total_personalized
        ),

        "learning_approach_distribution": dict(
            approach_distribution
        ),

        "total_learning_time_distribution": dict(
            total_time_distribution
        ),

        "total_estimated_minutes": total_minutes,

        "duration_changed": False
    }

    result["summary"].update({

        "total_preference_personalized_activities": (
            total_personalized
        ),

        "total_estimated_minutes": total_minutes,

        "total_estimated_hours": round(
            total_minutes / 60, 2
        )
    })

    result["validation"] = {

        **validation,

        "experience_personalization_validation": deepcopy(
            activity_profile["validation"]
        )
    }

    result["limitations"] = [

        limitation

        for limitation in result.get("limitations", [])

        if limitation != (
            "Learning preferences have not been applied yet."
        )
    ]

    result["limitations"].extend([

        "Learning preference distributions are heuristic "
        "and have not been calibrated.",

        "Learning instructions are generated from predefined "
        "activity templates.",

        "Practical exploration is read-only and does not "
        "execute repository code.",

        "Learning objectives and assigned task relevance "
        "have not been evaluated yet.",

        "Activity dependencies and daily scheduling "
        "have not been applied yet."
    ])

    result["limitations"] = list(dict.fromkeys(
        result["limitations"]
    ))

    return result
