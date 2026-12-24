
from collections import Counter

from backend.schemas.developer_profile import (
    DeveloperProfile
)

from backend.analysis.technology_alias_normalizer import (
    normalize_technology
)

from backend.analysis.skill_gap_priority_classifier import (
    classify_priority,
    PRIORITY_LEVELS,
    PRIORITY_RECOMMENDATIONS
)


# ==========================================
# Scoring Configuration
# ==========================================

ROLE_SCORING_WEIGHTS = {
    "technology_relevance": 0.60,
    "layer_relevance": 0.40
}

PERSONALIZATION_WEIGHTS = {
    "repository_priority": 0.70,
    "role_relevance": 0.30
}

DEFAULT_TECHNOLOGY_RELEVANCE = 50

DEFAULT_LAYER_RELEVANCE = 50


# ==========================================
# Role Technology Registry
# ==========================================

ROLE_TECHNOLOGY_REGISTRY = {

    "backend_developer": {

        "Python": 100,
        "Java": 95,
        "JavaScript": 80,
        "TypeScript": 80,
        "FastAPI": 100,
        "Flask": 100,
        "Django": 100,
        "Express": 100,
        "Node.js": 95,
        "SQL": 100,
        "PostgreSQL": 100,
        "MySQL": 100,
        "SQLite": 90,
        "MongoDB": 95,
        "Redis": 90,
        "SQLAlchemy": 95,
        "Pydantic": 90,
        "Uvicorn": 85,
        "Git": 85,
        "Docker": 80,
        "Pytest": 80,
        "React": 35,
        "Pandas": 45,
        "ChromaDB": 75,
        "Groq": 70
    },

    "frontend_developer": {

        "JavaScript": 100,
        "TypeScript": 100,
        "HTML": 100,
        "CSS": 100,
        "React": 100,
        "Angular": 100,
        "Vue.js": 100,
        "Tailwind CSS": 95,
        "Vite": 95,
        "Node.js": 80,
        "Git": 85,
        "FastAPI": 55,
        "Express": 65,
        "Python": 40,
        "PostgreSQL": 35,
        "SQL": 35,
        "Pandas": 20,
        "ChromaDB": 25,
        "Groq": 40
    },

    "full_stack_developer": {

        "Python": 95,
        "JavaScript": 100,
        "TypeScript": 100,
        "HTML": 100,
        "CSS": 100,
        "React": 100,
        "Angular": 100,
        "Vue.js": 100,
        "Tailwind CSS": 90,
        "Vite": 90,
        "FastAPI": 100,
        "Django": 100,
        "Flask": 100,
        "Express": 100,
        "Node.js": 100,
        "SQL": 95,
        "PostgreSQL": 95,
        "MongoDB": 95,
        "SQLAlchemy": 90,
        "Git": 90,
        "Docker": 85,
        "ChromaDB": 65,
        "Groq": 65
    },

    "ai_ml_engineer": {

        "Python": 100,
        "NumPy": 95,
        "Pandas": 95,
        "Scikit-learn": 100,
        "TensorFlow": 100,
        "PyTorch": 100,
        "Keras": 95,
        "SciPy": 85,
        "XGBoost": 90,
        "Groq": 100,
        "OpenAI API": 100,
        "Sentence Transformers": 100,
        "ChromaDB": 100,
        "FAISS": 100,
        "BM25": 95,
        "LangChain": 100,
        "LlamaIndex": 100,
        "FastAPI": 90,
        "NetworkX": 85,
        "Tree-sitter": 80,
        "Python AST": 80,
        "SQL": 75,
        "PostgreSQL": 65,
        "Docker": 80,
        "Git": 85,
        "Jupyter Notebook": 85,
        "Matplotlib": 75,
        "Seaborn": 75,
        "React": 25
    },

    "data_scientist": {

        "Python": 100,
        "Pandas": 100,
        "NumPy": 100,
        "Scikit-learn": 100,
        "SciPy": 100,
        "Matplotlib": 95,
        "Seaborn": 95,
        "TensorFlow": 90,
        "PyTorch": 90,
        "Keras": 90,
        "XGBoost": 95,
        "Jupyter Notebook": 100,
        "SQL": 90,
        "PostgreSQL": 80,
        "Power BI": 75,
        "Microsoft Excel": 75,
        "FastAPI": 65,
        "Git": 80,
        "React": 20
    },

    "data_analyst": {

        "Python": 95,
        "Pandas": 100,
        "NumPy": 95,
        "SQL": 100,
        "PostgreSQL": 95,
        "MySQL": 95,
        "SQLite": 90,
        "Matplotlib": 100,
        "Seaborn": 100,
        "Power BI": 100,
        "Microsoft Excel": 100,
        "Tableau": 100,
        "Jupyter Notebook": 95,
        "Scikit-learn": 70,
        "SciPy": 80,
        "Git": 70,
        "FastAPI": 45,
        "React": 20
    },

    "devops_engineer": {

        "Docker": 100,
        "Kubernetes": 100,
        "Git": 100,
        "GitHub": 100,
        "Python": 90,
        "Node.js": 75,
        "PostgreSQL": 80,
        "Redis": 80,
        "Uvicorn": 85,
        "FastAPI": 75,
        "Pytest": 75,
        "SQL": 70,
        "React": 30
    },

    "qa_engineer": {

        "Pytest": 100,
        "Python": 95,
        "JavaScript": 90,
        "TypeScript": 90,
        "FastAPI": 85,
        "Pydantic": 85,
        "SQL": 90,
        "PostgreSQL": 80,
        "Git": 85,
        "Docker": 80,
        "React": 75,
        "Pandas": 60,
        "NumPy": 50
    },

    "general_developer": {}
}


# ==========================================
# Role Application Layer Registry
# ==========================================

ROLE_LAYER_REGISTRY = {

    "backend_developer": {
        "api": 100,
        "service": 100,
        "database": 100,
        "model": 95,
        "validation": 90,
        "configuration": 85,
        "utility": 80,
        "testing": 80,
        "ingestion": 80,
        "retrieval": 75,
        "generation": 75,
        "presentation": 35
    },

    "frontend_developer": {
        "presentation": 100,
        "api": 75,
        "validation": 80,
        "configuration": 80,
        "testing": 85,
        "utility": 75,
        "service": 50,
        "database": 30,
        "retrieval": 25,
        "generation": 35
    },

    "full_stack_developer": {
        "presentation": 100,
        "api": 100,
        "service": 100,
        "database": 95,
        "model": 95,
        "validation": 90,
        "configuration": 90,
        "testing": 85,
        "utility": 85,
        "infrastructure": 80
    },

    "ai_ml_engineer": {
        "machine_learning": 100,
        "retrieval": 100,
        "generation": 100,
        "ingestion": 95,
        "analysis": 95,
        "data": 90,
        "notebook": 90,
        "model": 95,
        "api": 85,
        "service": 90,
        "database": 75,
        "testing": 80,
        "presentation": 30
    },

    "data_scientist": {
        "machine_learning": 100,
        "analysis": 100,
        "notebook": 100,
        "data": 100,
        "ingestion": 95,
        "model": 90,
        "database": 85,
        "validation": 90,
        "generation": 75,
        "retrieval": 75,
        "presentation": 40
    },

    "data_analyst": {
        "analysis": 100,
        "data": 100,
        "notebook": 100,
        "database": 95,
        "ingestion": 95,
        "validation": 90,
        "presentation": 75,
        "machine_learning": 65,
        "service": 45,
        "api": 45,
        "generation": 40
    },

    "devops_engineer": {
        "infrastructure": 100,
        "configuration": 100,
        "testing": 90,
        "service": 85,
        "api": 80,
        "database": 80,
        "utility": 85,
        "documentation": 75,
        "presentation": 35
    },

    "qa_engineer": {
        "testing": 100,
        "validation": 100,
        "api": 95,
        "service": 90,
        "presentation": 90,
        "database": 85,
        "model": 80,
        "configuration": 80,
        "documentation": 80
    },

    "general_developer": {}
}


# ==========================================
# Normalize Role Technology Registry
# ==========================================

def build_normalized_role_registry() -> dict:

    registry = {}

    for role, technologies in (
        ROLE_TECHNOLOGY_REGISTRY.items()
    ):

        registry[role] = {}

        for technology, score in technologies.items():

            normalized = normalize_technology(
                technology
            )

            key = normalized["normalized_key"]

            registry[role][key] = score

    return registry


NORMALIZED_ROLE_REGISTRY = (
    build_normalized_role_registry()
)


# ==========================================
# Calculate Technology Role Relevance
# ==========================================

def calculate_technology_role_relevance(
    technology: dict,
    target_role: str
) -> dict:

    role_registry = NORMALIZED_ROLE_REGISTRY[
        target_role
    ]

    technology_key = technology["normalized_key"]

    explicitly_mapped = (
        technology_key in role_registry
    )

    score = role_registry.get(
        technology_key,
        DEFAULT_TECHNOLOGY_RELEVANCE
    )

    return {
        "score": score,

        "explicitly_mapped": explicitly_mapped,

        "scoring_method": (
            "role_technology_registry"
            if explicitly_mapped
            else "neutral_default"
        )
    }


# ==========================================
# Calculate Application Layer Relevance
# ==========================================

def calculate_layer_role_relevance(
    technology: dict,
    target_role: str
) -> dict:

    role_layers = ROLE_LAYER_REGISTRY[
        target_role
    ]

    associated_layers = sorted(set(
        technology.get("associated_layers", [])
    ))

    if not associated_layers:

        return {
            "score": DEFAULT_LAYER_RELEVANCE,
            "associated_layers": [],
            "layer_scores": {},
            "highest_relevance_layer": None,
            "scoring_method": "neutral_default"
        }

    layer_scores = {
        layer: role_layers.get(
            layer,
            DEFAULT_LAYER_RELEVANCE
        )
        for layer in associated_layers
    }

    highest_layer = max(
        layer_scores,
        key=layer_scores.get
    )

    return {
        "score": layer_scores[highest_layer],

        "associated_layers": associated_layers,

        "layer_scores": layer_scores,

        "highest_relevance_layer": highest_layer,

        "scoring_method": (
            "highest_associated_layer_relevance"
        )
    }


# ==========================================
# Classify Role Relevance
# ==========================================

def classify_role_relevance(
    score: float
) -> str:

    if not 0 <= score <= 100:

        raise ValueError(
            "Role relevance must be between 0 and 100."
        )

    if score >= 80:
        return "high"

    if score >= 50:
        return "moderate"

    return "low"


# ==========================================
# Generate Role Relevance Reasons
# ==========================================

def generate_role_relevance_reasons(
    technology_result: dict,
    layer_result: dict,
    target_role: str
) -> list[str]:

    role_name = target_role.replace(
        "_", " "
    ).title()

    reasons = []

    if technology_result["explicitly_mapped"]:

        reasons.append(
            f"Technology relevance for {role_name}: "
            f"{technology_result['score']}/100."
        )

    else:

        reasons.append(
            "Technology has no explicit role mapping. "
            "A neutral relevance score was applied."
        )

    highest_layer = layer_result[
        "highest_relevance_layer"
    ]

    if highest_layer:

        reasons.append(
            f"Highest associated layer relevance: "
            f"{highest_layer} "
            f"({layer_result['score']}/100)."
        )

    else:

        reasons.append(
            "No associated application layers were "
            "available. Neutral layer relevance applied."
        )

    return reasons


# ==========================================
# Analyze Individual Technology
# ==========================================

def analyze_technology_role_relevance(
    technology: dict,
    target_role: str
) -> dict:

    if target_role not in ROLE_LAYER_REGISTRY:

        raise ValueError(
            f"Unsupported developer role: {target_role}"
        )

    base_score = technology["priority_score"]

    if not 0 <= base_score <= 100:

        raise ValueError(
            "Invalid repository priority score."
        )

    technology_result = (
        calculate_technology_role_relevance(
            technology,
            target_role
        )
    )

    layer_result = (
        calculate_layer_role_relevance(
            technology,
            target_role
        )
    )

    role_score = round(

        technology_result["score"]
        * ROLE_SCORING_WEIGHTS[
            "technology_relevance"
        ]

        + layer_result["score"]
        * ROLE_SCORING_WEIGHTS[
            "layer_relevance"
        ],

        2
    )

    # General developers retain the original
    # repository priority without adjustment.

    if target_role == "general_developer":

        personalized_score = base_score

        adjustment_applied = False

    else:

        personalized_score = round(

            base_score
            * PERSONALIZATION_WEIGHTS[
                "repository_priority"
            ]

            + role_score
            * PERSONALIZATION_WEIGHTS[
                "role_relevance"
            ],

            2
        )

        adjustment_applied = True

    personalized_priority = classify_priority(
        personalized_score
    )

    score_change = round(
        personalized_score - base_score,
        2
    )

    original_priority_level = PRIORITY_LEVELS[
        technology["priority"]
    ]

    personalized_priority_level = PRIORITY_LEVELS[
        personalized_priority
    ]

    if personalized_priority_level < original_priority_level:

        priority_change = "increased"

    elif personalized_priority_level > original_priority_level:

        priority_change = "decreased"

    else:

        priority_change = "unchanged"

    recommended_action = technology[
        "recommended_action"
    ]

    # Preserve developer familiarity decisions.

    if recommended_action == "learn":

        learning_recommendation = (
            PRIORITY_RECOMMENDATIONS[
                personalized_priority
            ]
        )

    else:

        learning_recommendation = technology[
            "learning_recommendation"
        ]

    reasons = generate_role_relevance_reasons(
        technology_result,
        layer_result,
        target_role
    )

    if not adjustment_applied:

        reasons.append(
            "General developer role preserves "
            "the original repository priority."
        )

    return {

        **technology,

        "target_role": target_role,

        "repository_priority_score": base_score,

        "repository_priority": technology[
            "priority"
        ],

        "technology_role_relevance": (
            technology_result
        ),

        "layer_role_relevance": layer_result,

        "role_relevance_score": role_score,

        "role_relevance_level": (
            classify_role_relevance(role_score)
        ),

        "personalized_priority_score": (
            personalized_score
        ),

        "personalized_priority": (
            personalized_priority
        ),

        "personalized_priority_level": (
            personalized_priority_level
        ),

        "priority_score_change": score_change,

        "priority_change": priority_change,

        "role_adjustment_applied": (
            adjustment_applied
        ),

        "personalized_learning_recommendation": (
            learning_recommendation
        ),

        "role_relevance_reasons": reasons
    }


# ==========================================
# Unified Role-Based Relevance Analysis
# ==========================================

def analyze_role_based_skill_relevance(
    priority_profile: dict,
    developer_profile: DeveloperProfile
) -> dict:

    if not isinstance(
        developer_profile,
        DeveloperProfile
    ):

        raise TypeError(
            "A valid DeveloperProfile is required."
        )

    if not priority_profile.get(
        "validation", {}
    ).get("is_valid", False):

        raise ValueError(
            "A valid skill priority profile is required."
        )

    repository_id = priority_profile.get(
        "repository_id"
    )

    if not repository_id:

        raise ValueError(
            "Repository ID is required."
        )

    if priority_profile.get(
        "developer_name"
    ) != developer_profile.developer_name:

        raise ValueError(
            "Developer name does not match "
            "the skill priority profile."
        )

    target_role = developer_profile.target_role.value

    if target_role not in ROLE_TECHNOLOGY_REGISTRY:

        raise ValueError(
            f"Unsupported developer role: {target_role}"
        )

    # Step 1: Analyze repository technologies.

    analyzed_technologies = [

        analyze_technology_role_relevance(
            technology,
            target_role
        )

        for technology in priority_profile[
            "scored_technologies"
        ]
    ]

    # Step 2: Sort by personalized priority.

    analyzed_technologies.sort(

        key=lambda technology: (

            technology[
                "personalized_priority_level"
            ],

            -technology[
                "personalized_priority_score"
            ],

            -technology[
                "repository_priority_score"
            ],

            technology[
                "technology_name"
            ].casefold()
        )
    )

    for rank, technology in enumerate(
        analyzed_technologies,
        start=1
    ):

        technology[
            "personalized_priority_rank"
        ] = rank

    # Step 3: Preserve skill classifications.

    grouped_skills = {
        "explicit_gap": [],
        "unreported": [],
        "conflict": [],
        "matched": []
    }

    for technology in analyzed_technologies:

        grouped_skills[
            technology["match_status"]
        ].append(technology)

    confirmed_gaps = grouped_skills[
        "explicit_gap"
    ]

    assessment_required = grouped_skills[
        "unreported"
    ]

    conflicting_skills = grouped_skills[
        "conflict"
    ]

    matched_skills = grouped_skills[
        "matched"
    ]

    # Step 4: Group personalized skill gaps.

    grouped_gaps = {
        priority: []
        for priority in PRIORITY_LEVELS
    }

    for technology in confirmed_gaps:

        grouped_gaps[
            technology["personalized_priority"]
        ].append(technology)

    priority_counts = Counter(

        technology["personalized_priority"]

        for technology in confirmed_gaps
    )

    relevance_counts = Counter(

        technology["role_relevance_level"]

        for technology in analyzed_technologies
    )

    change_counts = Counter(

        technology["priority_change"]

        for technology in confirmed_gaps
    )

    # Step 5: Identify unmapped technologies.

    unmapped_technologies = [

        technology["technology_name"]

        for technology in analyzed_technologies

        if not technology[
            "technology_role_relevance"
        ]["explicitly_mapped"]
    ]

    # Step 6: Validate skill preservation.

    original_statuses = {

        technology["normalized_key"]:
        technology["match_status"]

        for technology in priority_profile[
            "scored_technologies"
        ]
    }

    personalized_statuses = {

        technology["normalized_key"]:
        technology["match_status"]

        for technology in analyzed_technologies
    }

    skill_preservation_valid = (

        original_statuses == personalized_statuses

        and len(original_statuses)
        == len(analyzed_technologies)

        and len(analyzed_technologies)
        == len(priority_profile["scored_technologies"])
    )

    original_actions = {

        technology["normalized_key"]:
        technology["recommended_action"]

        for technology in priority_profile[
            "scored_technologies"
        ]
    }

    personalized_actions = {

        technology["normalized_key"]:
        technology["recommended_action"]

        for technology in analyzed_technologies
    }

    action_preservation_valid = (
        original_actions == personalized_actions
    )

    score_range_valid = all(

        0 <= technology[
            "personalized_priority_score"
        ] <= 100

        and 0 <= technology[
            "role_relevance_score"
        ] <= 100

        for technology in analyzed_technologies
    )

    validation_passed = (

        skill_preservation_valid

        and action_preservation_valid

        and score_range_valid
    )

    if not validation_passed:

        raise RuntimeError(
            "Role-based relevance validation failed."
        )

    # Step 7: Collect warnings.

    warnings = list(
        priority_profile.get("warnings", [])
    )

    if (
        unmapped_technologies
        and target_role != "general_developer"
    ):

        warnings.append(
            "Some technologies have no explicit "
            "role mapping. Neutral technology "
            "relevance scores were applied."
        )

    if target_role == "general_developer":

        warnings.append(
            "General developer role selected. "
            "Original repository priorities "
            "were preserved."
        )

    # Step 8: Return final analysis.

    return {

        "repository_id": repository_id,

        "developer_name": (
            developer_profile.developer_name
        ),

        "target_role": target_role,

        "experience_level": (
            developer_profile.experience_level.value
        ),

        "summary": {

            "total_analyzed_technologies": len(
                analyzed_technologies
            ),

            "total_confirmed_skill_gaps": len(
                confirmed_gaps
            ),

            "total_assessment_required": len(
                assessment_required
            ),

            "total_conflicting_skills": len(
                conflicting_skills
            ),

            "total_matched_skills": len(
                matched_skills
            ),

            "total_critical_gaps": (
                priority_counts.get("critical", 0)
            ),

            "total_high_priority_gaps": (
                priority_counts.get("high", 0)
            ),

            "total_medium_priority_gaps": (
                priority_counts.get("medium", 0)
            ),

            "total_low_priority_gaps": (
                priority_counts.get("low", 0)
            ),

            "total_increased_priority_gaps": (
                change_counts.get("increased", 0)
            ),

            "total_decreased_priority_gaps": (
                change_counts.get("decreased", 0)
            ),

            "total_unchanged_priority_gaps": (
                change_counts.get("unchanged", 0)
            ),

            "total_unmapped_technologies": len(
                unmapped_technologies
            ),

            "highest_priority_skill_gap": (

                confirmed_gaps[0]["technology_name"]

                if confirmed_gaps

                else None
            ),

            "role_adjustment_applied": (
                target_role != "general_developer"
            )
        },

        "role_scoring_weights": dict(
            ROLE_SCORING_WEIGHTS
        ),

        "personalization_weights": dict(
            PERSONALIZATION_WEIGHTS
        ),

        "priority_distribution": {
            priority: priority_counts.get(
                priority, 0
            )
            for priority in PRIORITY_LEVELS
        },

        "role_relevance_distribution": {
            level: relevance_counts.get(level, 0)
            for level in ["high", "moderate", "low"]
        },

        "priority_change_distribution": {
            change: change_counts.get(change, 0)
            for change in [
                "increased",
                "decreased",
                "unchanged"
            ]
        },

        "prioritized_skill_gaps": confirmed_gaps,

        "grouped_skill_gaps": grouped_gaps,

        "assessment_required": assessment_required,

        "conflicting_skills": conflicting_skills,

        "matched_skills": matched_skills,

        "unmapped_technologies": (
            unmapped_technologies
        ),

        "analyzed_technologies": (
            analyzed_technologies
        ),

        "validation": {

            "is_valid": validation_passed,

            "skill_preservation_valid": (
                skill_preservation_valid
            ),

            "action_preservation_valid": (
                action_preservation_valid
            ),

            "score_range_valid": score_range_valid
        },

        "warnings": list(
            dict.fromkeys(warnings)
        ),

        "limitations": [

            "Role relevance mappings are "
            "manually defined heuristics.",

            "Scores do not measure actual "
            "developer proficiency.",

            "Unmapped technologies receive "
            "neutral relevance scores.",

            "Role relevance does not override "
            "developer familiarity declarations.",

            "Experience level, assigned tasks "
            "and learning time budgets are not "
            "applied to priority scores yet.",

            "Matching developer names does not "
            "establish developer identity or "
            "complete profile consistency."
        ]
    }
