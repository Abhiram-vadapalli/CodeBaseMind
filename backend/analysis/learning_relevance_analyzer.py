
import re

from copy import deepcopy
from collections import Counter


# ==========================================
# Relevance Configuration
# ==========================================

EVIDENCE_WEIGHTS = {
    "technology": 0.40,
    "file_path": 0.35,
    "activity_content": 0.25
}

RELEVANCE_WEIGHTS = {
    "learning_objectives": 0.40,
    "assigned_task": 0.60
}

STOP_WORDS = {
    "a", "an", "the", "is", "are", "am",
    "to", "of", "in", "on", "at", "for",
    "and", "or", "with", "by", "from",
    "this", "that", "these", "those",
    "be", "been", "being", "it", "its",
    "my", "our", "your", "their",
    "i", "we", "you", "they",
    "how", "what", "which", "where",
    "can", "could", "should", "would",
    "want", "need", "learn", "learning",
    "understand", "understanding",
    "study", "review", "explore",
    "improve", "existing", "using",
    "use", "repository", "project",
    "activity", "task"
}


# ==========================================
# Keyword Normalization
# ==========================================

KEYWORD_ALIASES = {
    "visualisation": "visualization",
    "visualizations": "visualization",
    "visualisations": "visualization",
    "notebooks": "notebook",
    "datasets": "dataset",
    "files": "file",
    "functions": "function",
    "classes": "class",
    "components": "component",
    "dependencies": "dependency",
    "apis": "api",
    "routes": "route",
    "models": "model",
    "databases": "database",
    "ipynb": "notebook",
    "python3": "python",
    "pd": "pandas",
    "np": "numpy",
    "plt": "matplotlib",
    "sns": "seaborn"
}


def extract_relevance_keywords(
    text: str
) -> list[str]:

    if not text:
        return []

    # Separate CamelCase names.

    text = re.sub(
        r"([a-z0-9])([A-Z])",
        r"\1 \2",
        text
    )

    tokens = re.findall(
        r"[a-z0-9]+(?:\+\+|#)?",
        text.casefold()
    )

    normalized_tokens = []

    for token in tokens:

        token = KEYWORD_ALIASES.get(
            token,
            token
        )

        if token in STOP_WORDS:
            continue

        if len(token) < 2:
            continue

        if token.isdigit():
            continue

        normalized_tokens.append(token)

    return sorted(set(normalized_tokens))


# ==========================================
# Extract Activity Evidence
# ==========================================

def extract_activity_evidence(
    activity: dict
) -> dict:

    technology_text = " ".join(
        activity.get("technologies", [])
    )

    file_path_text = " ".join(
        activity.get("source_files", [])
    )

    # Use original objectives where available.
    # Generic personalization instructions should
    # not artificially increase relevance.

    original_objectives = activity.get(
        "original_learning_objectives",
        activity.get("learning_objectives", [])
    )

    content_text = " ".join([
        activity.get("title", ""),
        activity.get("description", ""),
        *original_objectives
    ])

    return {
        "technology": extract_relevance_keywords(
            technology_text
        ),

        "file_path": extract_relevance_keywords(
            file_path_text
        ),

        "activity_content": extract_relevance_keywords(
            content_text
        )
    }


# ==========================================
# Calculate Keyword Coverage
# ==========================================

def calculate_keyword_coverage(
    query_keywords: list[str],
    evidence_keywords: list[str]
) -> dict:

    query_set = set(query_keywords)

    evidence_set = set(evidence_keywords)

    matched_keywords = sorted(
        query_set.intersection(evidence_set)
    )

    coverage = (

        len(matched_keywords) / len(query_set)

        if query_set

        else 0.0
    )

    return {
        "matched_keywords": matched_keywords,

        "total_matched_keywords": len(
            matched_keywords
        ),

        "coverage_percentage": round(
            coverage * 100,
            2
        )
    }


# ==========================================
# Calculate Activity Relevance
# ==========================================

def calculate_activity_relevance(
    query_keywords: list[str],
    activity_evidence: dict
) -> dict:

    score_breakdown = {}

    all_matched_keywords = set()

    total_score = 0.0

    for evidence_type, weight in EVIDENCE_WEIGHTS.items():

        coverage = calculate_keyword_coverage(
            query_keywords,
            activity_evidence.get(evidence_type, [])
        )

        weighted_score = (
            coverage["coverage_percentage"] * weight
        )

        total_score += weighted_score

        all_matched_keywords.update(
            coverage["matched_keywords"]
        )

        score_breakdown[evidence_type] = {
            **coverage,

            "weight": weight,

            "weighted_score": round(
                weighted_score,
                2
            )
        }

    return {
        "relevance_score": round(
            min(100.0, total_score),
            2
        ),

        "query_keywords": query_keywords,

        "matched_keywords": sorted(
            all_matched_keywords
        ),

        "score_breakdown": score_breakdown
    }


# ==========================================
# Analyze Learning Objectives
# ==========================================

def analyze_objective_relevance(
    learning_objectives: list[str],
    activity_evidence: dict
) -> dict:

    objective_results = []

    for objective in learning_objectives:

        keywords = extract_relevance_keywords(
            objective
        )

        result = calculate_activity_relevance(
            keywords,
            activity_evidence
        )

        objective_results.append({
            "learning_objective": objective,
            **result
        })

    # Use the strongest matching objective.
    # An activity may support one objective without
    # supporting every developer objective.

    best_match = max(

        objective_results,

        key=lambda result: result["relevance_score"],

        default=None
    )

    return {
        "objective_relevance_score": (

            best_match["relevance_score"]

            if best_match

            else 0.0
        ),

        "best_matching_objective": (

            best_match["learning_objective"]

            if best_match
            and best_match["relevance_score"] > 0

            else None
        ),

        "objective_results": objective_results
    }


# ==========================================
# Analyze Assigned Task Relevance
# ==========================================

def analyze_assigned_task_relevance(
    assigned_task: str | None,
    activity_evidence: dict
) -> dict:

    if not assigned_task or not assigned_task.strip():

        return {
            "assigned_task_available": False,
            "assigned_task": None,
            "task_relevance_score": None,
            "matched_keywords": [],
            "score_breakdown": {}
        }

    keywords = extract_relevance_keywords(
        assigned_task
    )

    result = calculate_activity_relevance(
        keywords,
        activity_evidence
    )

    return {
        "assigned_task_available": True,

        "assigned_task": assigned_task,

        "task_relevance_score": result[
            "relevance_score"
        ],

        "query_keywords": keywords,

        "matched_keywords": result[
            "matched_keywords"
        ],

        "score_breakdown": result[
            "score_breakdown"
        ]
    }


# ==========================================
# Classify Relevance
# ==========================================

def classify_relevance(
    score: float
) -> str:

    if score >= 75:
        return "very_high"

    if score >= 50:
        return "high"

    if score >= 25:
        return "moderate"

    if score > 0:
        return "low"

    return "no_direct_match"


# ==========================================
# Generate Relevance Reasons
# ==========================================

def generate_relevance_reasons(
    objective_analysis: dict,
    task_analysis: dict
) -> list[str]:

    reasons = []

    best_objective = objective_analysis[
        "best_matching_objective"
    ]

    if best_objective:

        reasons.append(
            f"Matches learning objective: {best_objective}"
        )

    task_keywords = task_analysis.get(
        "matched_keywords", []
    )

    if task_keywords:

        reasons.append(
            "Matches assigned task keywords: "
            + ", ".join(task_keywords)
        )

    if not reasons:

        reasons.append(
            "No direct keyword match was identified. "
            "The activity may still be necessary "
            "for repository understanding or prerequisites."
        )

    return reasons


# ==========================================
# Analyze Individual Learning Activity
# ==========================================

def analyze_learning_activity_relevance(
    activity: dict,
    learning_objectives: list[str],
    assigned_task: str | None = None
) -> dict:

    evidence = extract_activity_evidence(
        activity
    )

    objective_analysis = analyze_objective_relevance(
        learning_objectives,
        evidence
    )

    task_analysis = analyze_assigned_task_relevance(
        assigned_task,
        evidence
    )

    objective_score = objective_analysis[
        "objective_relevance_score"
    ]

    task_score = task_analysis[
        "task_relevance_score"
    ]

    if task_score is not None:

        combined_score = (

            objective_score
            * RELEVANCE_WEIGHTS["learning_objectives"]

            + task_score
            * RELEVANCE_WEIGHTS["assigned_task"]
        )

        scoring_mode = "objectives_and_task"

    else:

        combined_score = objective_score

        scoring_mode = "objectives_only"

    combined_score = round(
        combined_score,
        2
    )

    return {
        **deepcopy(activity),

        "objective_relevance_score": objective_score,

        "task_relevance_score": task_score,

        "combined_relevance_score": combined_score,

        "relevance_level": classify_relevance(
            combined_score
        ),

        "relevance_scoring_mode": scoring_mode,

        "relevance_reasons": generate_relevance_reasons(
            objective_analysis,
            task_analysis
        ),

        "relevance_evidence": {
            "activity_keywords": evidence,

            "objective_analysis": objective_analysis,

            "task_analysis": task_analysis
        }
    }


# ==========================================
# Validate Input Profile
# ==========================================

def validate_relevance_input(
    activity_profile: dict
) -> None:

    if not activity_profile.get(
        "validation", {}
    ).get("is_valid", False):

        raise ValueError(
            "A valid learning activity profile is required."
        )

    if activity_profile.get("status") != (
        "preference_personalized"
    ):

        raise ValueError(
            "Expected a preference-personalized "
            "activity profile."
        )

    if not activity_profile.get("repository_id"):

        raise ValueError(
            "Repository ID is required."
        )

    developer = activity_profile.get(
        "developer_profile", {}
    )

    if not developer.get("learning_objectives"):

        raise ValueError(
            "Developer learning objectives are required."
        )


# ==========================================
# Validate Relevance Analysis
# ==========================================

def validate_relevance_analysis(
    original_activities: list[dict],
    analyzed_activities: list[dict]
) -> dict:

    original_ids = [
        activity["activity_id"]
        for activity in original_activities
    ]

    analyzed_ids = [
        activity["activity_id"]
        for activity in analyzed_activities
    ]

    activity_preservation_valid = (

        original_ids == analyzed_ids

        and len(original_ids) == len(set(original_ids))
    )

    metadata_preservation_valid = all(

        all(
            key in analyzed
            and analyzed[key] == value

            for key, value in original.items()
        )

        for original, analyzed in zip(
            original_activities,
            analyzed_activities
        )
    )

    score_range_valid = all(

        0 <= activity["objective_relevance_score"] <= 100

        and 0 <= activity["combined_relevance_score"] <= 100

        and (
            activity["task_relevance_score"] is None

            or 0 <= activity["task_relevance_score"] <= 100
        )

        for activity in analyzed_activities
    )

    relevance_classification_valid = all(

        activity["relevance_level"]
        == classify_relevance(
            activity["combined_relevance_score"]
        )

        for activity in analyzed_activities
    )

    checks = {
        "activity_preservation_valid": (
            activity_preservation_valid
        ),

        "metadata_preservation_valid": (
            metadata_preservation_valid
        ),

        "score_range_valid": score_range_valid,

        "relevance_classification_valid": (
            relevance_classification_valid
        )
    }

    return {
        "is_valid": all(checks.values()),
        **checks
    }


# ==========================================
# Unified Learning Relevance Analysis
# ==========================================

def analyze_learning_activity_relevances(
    activity_profile: dict
) -> dict:

    validate_relevance_input(
        activity_profile
    )

    developer = activity_profile[
        "developer_profile"
    ]

    learning_objectives = developer[
        "learning_objectives"
    ]

    assigned_task = developer.get(
        "assigned_task"
    )

    original_activities = activity_profile[
        "activities"
    ]

    analyzed_activities = [

        analyze_learning_activity_relevance(
            activity,
            learning_objectives,
            assigned_task
        )

        for activity in original_activities
    ]

    validation = validate_relevance_analysis(
        original_activities,
        analyzed_activities
    )

    if not validation["is_valid"]:

        raise RuntimeError(
            "Learning relevance analysis failed."
        )

    relevance_distribution = Counter(

        activity["relevance_level"]

        for activity in analyzed_activities
    )

    # Create a separate relevance ranking.
    # Do not change the original activity order.

    ranked_activities = sorted(

        analyzed_activities,

        key=lambda activity: (
            -activity["combined_relevance_score"],
            activity["generation_order"]
        )
    )

    relevance_ranking = [

        {
            "relevance_rank": position,

            "activity_id": activity["activity_id"],

            "title": activity["title"],

            "combined_relevance_score": activity[
                "combined_relevance_score"
            ],

            "relevance_level": activity[
                "relevance_level"
            ]
        }

        for position, activity in enumerate(
            ranked_activities,
            start=1
        )
    ]

    total_activities = len(analyzed_activities)

    average_relevance = (

        round(
            sum(
                activity["combined_relevance_score"]

                for activity in analyzed_activities
            ) / total_activities,
            2
        )

        if total_activities

        else None
    )

    result = deepcopy(activity_profile)

    result["status"] = "relevance_analyzed"

    result["activities"] = analyzed_activities

    result["relevance_analysis"] = {

        "learning_objectives": learning_objectives,

        "assigned_task": assigned_task,

        "assigned_task_available": bool(
            assigned_task and assigned_task.strip()
        ),

        "evidence_weights": deepcopy(
            EVIDENCE_WEIGHTS
        ),

        "relevance_weights": deepcopy(
            RELEVANCE_WEIGHTS
        ),

        "average_relevance_score": average_relevance,

        "relevance_distribution": dict(
            relevance_distribution
        ),

        "relevance_ranking": relevance_ranking,

        "highest_relevance_activity": (

            relevance_ranking[0]

            if relevance_ranking
            and relevance_ranking[0][
                "combined_relevance_score"
            ] > 0

            else None
        )
    }

    result["summary"].update({

        "total_relevance_analyzed_activities": (
            total_activities
        ),

        "total_very_high_relevance_activities": (
            relevance_distribution.get("very_high", 0)
        ),

        "total_high_relevance_activities": (
            relevance_distribution.get("high", 0)
        ),

        "total_moderate_relevance_activities": (
            relevance_distribution.get("moderate", 0)
        ),

        "total_low_relevance_activities": (
            relevance_distribution.get("low", 0)
        ),

        "total_no_direct_match_activities": (
            relevance_distribution.get(
                "no_direct_match", 0
            )
        ),

        "average_relevance_score": average_relevance
    })

    result["validation"] = {
        **validation,

        "preference_personalization_validation": deepcopy(
            activity_profile["validation"]
        )
    }

    result["limitations"] = [

        limitation

        for limitation in result.get("limitations", [])

        if limitation != (
            "Learning objectives and assigned task relevance "
            "have not been evaluated yet."
        )
    ]

    result["limitations"].extend([

        "Relevance scores use lexical keyword matching "
        "rather than semantic understanding.",

        "Relevance scores are heuristic estimates, "
        "not confidence probabilities.",

        "A missing keyword match does not establish "
        "that an activity is unnecessary.",

        "Relevance ranking is not the final learning order.",

        "Activity priorities and durations have not "
        "been modified by relevance analysis."
    ])

    result["limitations"] = list(dict.fromkeys(
        result["limitations"]
    ))

    return result
