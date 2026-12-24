
from collections import Counter

from backend.schemas.developer_profile import (
    DeveloperProfile
)

from backend.analysis.technology_alias_normalizer import (
    normalize_technology,
    normalize_technology_list
)


# ==========================================
# Normalize Repository Technologies
# ==========================================

def normalize_repository_technologies(
    technology_profile: dict
) -> list[dict]:

    normalized = {}

    for technology in technology_profile.get(
        "technologies", []
    ):

        result = normalize_technology(
            technology["name"]
        )

        key = result["normalized_key"]

        category = technology.get(
            "category", "Unknown"
        )

        if key not in normalized:

            normalized[key] = {
                "technology_name": result[
                    "canonical_name"
                ],
                "normalized_key": key,
                "recognized_alias": result[
                    "recognized"
                ],
                "original_names": [],
                "categories": set(),
                "source_files": set(),
                "source_types": set(),
                "evidence_count": 0
            }

        record = normalized[key]

        if technology["name"] not in record[
            "original_names"
        ]:

            record["original_names"].append(
                technology["name"]
            )

        record["categories"].add(category)

        record["categories"].update(
            technology.get("categories", [])
        )

        record["source_files"].update(
            technology.get("source_files", [])
        )

        record["source_types"].update(
            technology.get("source_types", [])
        )

        record["evidence_count"] += (
            technology.get("evidence_count", 0)
        )

    results = []

    for record in normalized.values():

        results.append({

            **record,

            "categories": sorted(
                record["categories"]
            ),

            "source_files": sorted(
                record["source_files"]
            ),

            "source_types": sorted(
                record["source_types"]
            ),

            "source_file_count": len(
                record["source_files"]
            )
        })

    return sorted(
        results,
        key=lambda item: item[
            "technology_name"
        ].casefold()
    )


# ==========================================
# Normalize Developer Skills
# ==========================================

def normalize_developer_skills(
    developer_profile: DeveloperProfile
) -> dict:

    known = normalize_technology_list(
        developer_profile.known_technologies
    )

    unfamiliar = normalize_technology_list(
        developer_profile.unfamiliar_technologies
    )

    known_keys = set(
        known["normalized_keys"]
    )

    unfamiliar_keys = set(
        unfamiliar["normalized_keys"]
    )

    conflicts = known_keys & unfamiliar_keys

    conflict_details = []

    for technology in known["technologies"]:

        if technology["normalized_key"] in conflicts:

            conflict_details.append({

                "technology_name": technology[
                    "canonical_name"
                ],

                "normalized_key": technology[
                    "normalized_key"
                ],

                "known_declarations": technology[
                    "original_names"
                ],

                "unfamiliar_declarations": next(

                    item["original_names"]

                    for item in unfamiliar[
                        "technologies"
                    ]

                    if item["normalized_key"]
                    == technology["normalized_key"]
                )
            })

    return {

        "known": known,

        "unfamiliar": unfamiliar,

        "conflicts": conflict_details,

        "total_conflicts": len(
            conflict_details
        )
    }


# ==========================================
# Classify Technology Match
# ==========================================

def classify_technology_match(
    technology_key: str,
    known_keys: set,
    unfamiliar_keys: set
) -> str:

    if (
        technology_key in known_keys
        and technology_key in unfamiliar_keys
    ):

        return "conflict"

    if technology_key in known_keys:

        return "matched"

    if technology_key in unfamiliar_keys:

        return "explicit_gap"

    return "unreported"


# ==========================================
# Generate Match Explanation
# ==========================================

def generate_match_explanation(
    match_status: str
) -> str:

    explanations = {

        "matched": (
            "The developer reports knowing "
            "this repository technology."
        ),

        "explicit_gap": (
            "The developer explicitly reports "
            "being unfamiliar with this technology."
        ),

        "unreported": (
            "The developer has not reported "
            "their familiarity with this technology."
        ),

        "conflict": (
            "The technology appears in both "
            "known and unfamiliar skill declarations."
        )
    }

    return explanations[match_status]


# ==========================================
# Match Repository Technologies
# ==========================================

def match_repository_technologies(
    repository_technologies: list[dict],
    developer_skills: dict
) -> list[dict]:

    known_keys = set(
        developer_skills["known"][
            "normalized_keys"
        ]
    )

    unfamiliar_keys = set(
        developer_skills["unfamiliar"][
            "normalized_keys"
        ]
    )

    matches = []

    for technology in repository_technologies:

        key = technology["normalized_key"]

        status = classify_technology_match(
            key,
            known_keys,
            unfamiliar_keys
        )

        matches.append({

            **technology,

            "match_status": status,

            "requires_learning": (
                status == "explicit_gap"
            ),

            "requires_assessment": (
                status in {
                    "unreported",
                    "conflict"
                }
            ),

            "match_explanation": (
                generate_match_explanation(
                    status
                )
            )
        })

    return matches


# ==========================================
# Identify Additional Developer Skills
# ==========================================

def identify_additional_skills(
    repository_technologies: list[dict],
    developer_skills: dict
) -> list[dict]:

    repository_keys = {

        technology["normalized_key"]

        for technology in repository_technologies
    }

    conflict_keys = {

        conflict["normalized_key"]

        for conflict in developer_skills[
            "conflicts"
        ]
    }

    additional_skills = []

    for technology in developer_skills[
        "known"
    ]["technologies"]:

        key = technology["normalized_key"]

        if (
            key not in repository_keys
            and key not in conflict_keys
        ):

            additional_skills.append({

                **technology,

                "match_status": "additional_skill",

                "match_explanation": (
                    "Reported developer skill "
                    "not detected in the repository."
                )
            })

    return additional_skills


# ==========================================
# Calculate Category-Level Skill Coverage
# ==========================================

def calculate_category_skill_coverage(
    matches: list[dict]
) -> list[dict]:

    category_matches = {}

    for technology in matches:

        for category in technology["categories"]:

            category_matches.setdefault(
                category, []
            ).append(technology)

    results = []

    for category, technologies in (
        category_matches.items()
    ):

        counts = Counter(

            technology["match_status"]

            for technology in technologies
        )

        total = len(technologies)

        matched = counts.get("matched", 0)

        results.append({

            "category": category,

            "total_technologies": total,

            "matched_skills": matched,

            "explicit_gaps": counts.get(
                "explicit_gap", 0
            ),

            "unreported_skills": counts.get(
                "unreported", 0
            ),

            "conflicting_skills": counts.get(
                "conflict", 0
            ),

            "skill_coverage_percentage": round(
                matched / total * 100,
                2
            )
        })

    return sorted(
        results,
        key=lambda item: item["category"]
    )


# ==========================================
# Unified Developer Skill Matching
# ==========================================

def analyze_developer_skill_matches(
    technology_profile: dict,
    developer_profile: DeveloperProfile
) -> dict:

    if not isinstance(
        developer_profile,
        DeveloperProfile
    ):

        raise TypeError(
            "A valid DeveloperProfile is required."
        )

    repository_id = technology_profile.get(
        "repository_id"
    )

    if not repository_id:

        raise ValueError(
            "Repository technology profile "
            "must contain a repository ID."
        )

    if not isinstance(
        technology_profile.get("technologies"),
        list
    ):

        raise ValueError(
            "Invalid repository technology profile."
        )

    # Step 1: Normalize repository technologies.

    repository_technologies = (
        normalize_repository_technologies(
            technology_profile
        )
    )

    # Step 2: Normalize developer skills.

    developer_skills = normalize_developer_skills(
        developer_profile
    )

    # Step 3: Compare technologies.

    matches = match_repository_technologies(

        repository_technologies,

        developer_skills
    )

    # Step 4: Identify additional skills.

    additional_skills = identify_additional_skills(

        repository_technologies,

        developer_skills
    )

    # Step 5: Group matching results.

    grouped_matches = {

        "matched": [],

        "explicit_gap": [],

        "unreported": [],

        "conflict": []
    }

    for technology in matches:

        grouped_matches[
            technology["match_status"]
        ].append(technology)

    # Step 6: Calculate summary metrics.

    total_technologies = len(matches)

    matched_count = len(
        grouped_matches["matched"]
    )

    explicit_gap_count = len(
        grouped_matches["explicit_gap"]
    )

    unreported_count = len(
        grouped_matches["unreported"]
    )

    conflict_count = len(
        grouped_matches["conflict"]
    )

    skill_coverage = (

        round(
            matched_count / total_technologies * 100,
            2
        )

        if total_technologies

        else None
    )

    # Step 7: Category-level coverage.

    category_coverage = (
        calculate_category_skill_coverage(
            matches
        )
    )

    # Step 8: Generate warnings.

    warnings = list(
        technology_profile.get("warnings", [])
    )

    if developer_skills["total_conflicts"]:

        warnings.append(
            "Conflicting developer skill declarations "
            "were detected after alias normalization. "
            "These technologies require clarification."
        )

    if unreported_count:

        warnings.append(
            "Unreported technologies require "
            "assessment and should not automatically "
            "be treated as missing skills."
        )

    if not total_technologies:

        warnings.append(
            "No repository technologies were detected. "
            "Skill coverage cannot be calculated."
        )

    if technology_profile.get("status") != "completed":

        warnings.append(
            "Repository technology detection "
            "may be incomplete."
        )

    # Step 9: Validate skill accounting.

    accounting_valid = (

        matched_count

        + explicit_gap_count

        + unreported_count

        + conflict_count

        == total_technologies
    )

    if not accounting_valid:

        raise RuntimeError(
            "Developer skill matching accounting failed."
        )

    # Step 10: Return final matching profile.

    return {

        "repository_id": repository_id,

        "developer_name": (
            developer_profile.developer_name
        ),

        "experience_level": (
            developer_profile.experience_level.value
        ),

        "target_role": (
            developer_profile.target_role.value
        ),

        "summary": {

            "total_repository_technologies": (
                total_technologies
            ),

            "total_known_developer_skills": (
                developer_skills["known"][
                    "total_unique_technologies"
                ]
            ),

            "total_unfamiliar_developer_skills": (
                developer_skills["unfamiliar"][
                    "total_unique_technologies"
                ]
            ),

            "total_matched_skills": matched_count,

            "total_explicit_skill_gaps": (
                explicit_gap_count
            ),

            "total_unreported_skills": (
                unreported_count
            ),

            "total_conflicting_repository_skills": (
                conflict_count
            ),

            "total_developer_declaration_conflicts": (
                developer_skills["total_conflicts"]
            ),

            "total_additional_skills": len(
                additional_skills
            ),

            "total_potential_skill_gaps": (
                explicit_gap_count + unreported_count
            ),

            "skill_coverage_percentage": (
                skill_coverage
            )
        },

        "normalized_developer_skills": (
            developer_skills
        ),

        "matched_skills": grouped_matches[
            "matched"
        ],

        "explicit_skill_gaps": grouped_matches[
            "explicit_gap"
        ],

        "unreported_skills": grouped_matches[
            "unreported"
        ],

        "conflicting_skills": grouped_matches[
            "conflict"
        ],

        "additional_skills": additional_skills,

        "category_skill_coverage": category_coverage,

        "technology_matches": matches,

        "validation": {

            "is_valid": accounting_valid,

            "skill_accounting_valid": (
                accounting_valid
            ),

            "has_declaration_conflicts": bool(
                developer_skills["total_conflicts"]
            )
        },

        "warnings": list(
            dict.fromkeys(warnings)
        ),

        "limitations": [

            "Developer skills are self-reported.",

            "Skill coverage does not measure "
            "actual proficiency or readiness.",

            "Unreported skills are not confirmed gaps.",

            "Technology matching depends on "
            "the available alias registry.",

            "Technology categories may overlap.",

            "All detected technologies are equally "
            "weighted in the coverage calculation.",

            "Role relevance and learning priorities "
            "are not applied yet."
        ]
    }
