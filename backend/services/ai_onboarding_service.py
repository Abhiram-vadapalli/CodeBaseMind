
import json
import re
import logging

from datetime import datetime, timezone
from time import perf_counter
from copy import deepcopy

from backend.config import GROQ_MODEL

from backend.schemas.developer_profile import (
    DeveloperProfile
)

from backend.services.technology_detection_service import (
    validate_repository_id,
    get_repository_path,
    get_repository_technology_profile
)

from backend.services.architecture_analysis_service import (
    get_repository_architecture_profile
)

from backend.services.important_file_service import (
    get_repository_important_file_profile
)

from backend.services.skill_gap_service import (
    analyze_repository_skill_gaps
)

from backend.services.personalized_learning_path_service import (
    generate_personalized_learning_path
)

from backend.services.onboarding_memory_service import (
    generate_onboarding_memory
)

from backend.generation.onboarding_prompt import (
    build_onboarding_prompt
)

from backend.services.llm_service import (
    generate_llm_response
)


logger = logging.getLogger(__name__)


# ==========================================
# Configuration
# ==========================================

MAX_COMPLETION_TOKENS = 2500

REQUIRED_REPORT_HEADINGS = [

    "1. Executive Summary",

    "2. Repository Overview",

    "3. Technology Stack",

    "4. Architecture Explanation",

    "5. Developer Skill Assessment",

    "6. Important Files and Reading Order",

    "7. Personalized Learning Roadmap",

    "8. Historical Context",

    "9. Limitations and Next Steps"
]


# ==========================================
# Validate Service Inputs
# ==========================================

def validate_onboarding_inputs(
    repository_id: str,
    developer_profile: DeveloperProfile,
    refresh_profiles: bool,
    memory_top_k: int
) -> None:

    validate_repository_id(repository_id)

    get_repository_path(repository_id)

    if not isinstance(
        developer_profile,
        DeveloperProfile
    ):

        raise ValueError(
            "A valid DeveloperProfile is required."
        )

    if type(refresh_profiles) is not bool:

        raise ValueError(
            "refresh_profiles must be a boolean."
        )

    if (
        type(memory_top_k) is not int
        or not 1 <= memory_top_k <= 10
    ):

        raise ValueError(
            "memory_top_k must be between 1 and 10."
        )


# ==========================================
# Execute Pipeline Stage
# ==========================================

def execute_onboarding_stage(
    stage_name: str,
    function,
    execution_log: list,
    *args,
    **kwargs
):

    start_time = perf_counter()

    try:

        result = function(
            *args,
            **kwargs
        )

        execution_log.append({

            "stage": stage_name,

            "status": "completed",

            "execution_time_ms": round(
                (perf_counter() - start_time) * 1000,
                2
            )
        })

        return result

    except Exception as error:

        execution_log.append({

            "stage": stage_name,

            "status": "failed",

            "error_type": type(error).__name__,

            "execution_time_ms": round(
                (perf_counter() - start_time) * 1000,
                2
            )
        })

        logger.exception(
            "Onboarding stage failed: %s",
            stage_name
        )

        raise


# ==========================================
# Retrieve Repository Analysis Profiles
# ==========================================

def retrieve_onboarding_profiles(
    repository_id: str
) -> dict:

    return {

        "technology_profile":
            get_repository_technology_profile(
                repository_id
            ),

        "architecture_profile":
            get_repository_architecture_profile(
                repository_id
            ),

        "important_file_profile":
            get_repository_important_file_profile(
                repository_id
            )
    }


# ==========================================
# Normalize Report Heading
# ==========================================

def normalize_report_heading(
    heading: str
) -> str:

    heading = heading.strip()

    heading = re.sub(
        r"^#{1,6}\s*",
        "",
        heading
    )

    heading = heading.replace("**", "")

    heading = heading.rstrip("#").strip()

    heading = re.sub(
        r"\s+",
        " ",
        heading
    )

    return heading.casefold()


# ==========================================
# Validate Generated Report Structure
# ==========================================

def validate_onboarding_report(
    report: str
) -> dict:

    if not isinstance(report, str):

        raise ValueError(
            "Generated report must be a string."
        )

    expected_headings = [

        normalize_report_heading(heading)

        for heading in REQUIRED_REPORT_HEADINGS
    ]

    sections = []

    current_section = None

    for line in report.splitlines():

        normalized = normalize_report_heading(
            line
        )

        if normalized in expected_headings:

            current_section = {

                "heading": normalized,

                "content": []
            }

            sections.append(current_section)

        elif current_section is not None:

            current_section["content"].append(line)

    detected_headings = [

        section["heading"]

        for section in sections
    ]

    missing_headings = [

        heading

        for heading in REQUIRED_REPORT_HEADINGS

        if normalize_report_heading(heading)
        not in detected_headings
    ]

    empty_sections = [

        section["heading"]

        for section in sections

        if not "\n".join(
            section["content"]
        ).strip()
    ]

    duplicate_headings = (

        len(detected_headings)
        != len(set(detected_headings))
    )

    section_order_valid = (
        detected_headings == expected_headings
    )

    word_count = len(report.split())

    is_valid = (

        bool(report.strip())

        and not missing_headings

        and not empty_sections

        and not duplicate_headings

        and section_order_valid
    )

    return {

        "is_valid": is_valid,

        "report_not_empty": bool(report.strip()),

        "expected_sections": len(
            REQUIRED_REPORT_HEADINGS
        ),

        "detected_sections": len(sections),

        "missing_sections": missing_headings,

        "empty_sections": empty_sections,

        "duplicate_headings_detected":
            duplicate_headings,

        "section_order_valid": section_order_valid,

        "word_count": word_count,

        "within_requested_word_limit":
            word_count <= 1000,

        "validation_type":
            "Structural validation only"
    }


# ==========================================
# Validate Historical Citations
# ==========================================

def validate_historical_citations(
    report: str,
    sources: list[dict]
) -> dict:

    allowed_commits = {

        str(source["source_id"]).casefold()

        for source in sources

        if source["source_type"] == "git_commit"
    }

    allowed_decisions = {

        str(source["source_id"])

        for source in sources

        if source["source_type"]
        == "development_decision"
    }

    commit_citations = list(dict.fromkeys(

        re.findall(

            r"\[Commit:\s*([^\]\r\n]+)\]",

            report,

            flags=re.IGNORECASE
        )
    ))

    decision_citations = list(dict.fromkeys(

        re.findall(

            r"\[Decision:\s*([^\]\r\n]+)\]",

            report,

            flags=re.IGNORECASE
        )
    ))

    invalid_commits = [

        citation

        for citation in commit_citations

        if citation.strip().casefold()
        not in allowed_commits
    ]

    invalid_decisions = [

        citation

        for citation in decision_citations

        if citation.strip()
        not in allowed_decisions
    ]

    return {

        "is_valid": (
            not invalid_commits
            and not invalid_decisions
        ),

        "total_commit_citations":
            len(commit_citations),

        "total_decision_citations":
            len(decision_citations),

        "invalid_commit_citations":
            invalid_commits,

        "invalid_decision_citations":
            invalid_decisions,

        "historical_citations_present": bool(
            commit_citations or decision_citations
        ),

        "validation_type":
            "Historical citation identifier validation"
    }


# ==========================================
# Generate Execution Summary
# ==========================================

def build_onboarding_execution_summary(
    execution_log: list,
    start_time: float
) -> dict:

    return {

        "total_stages": len(execution_log),

        "completed_stages": sum(

            stage["status"] == "completed"

            for stage in execution_log
        ),

        "failed_stages": sum(

            stage["status"] == "failed"

            for stage in execution_log
        ),

        "total_execution_seconds": round(

            perf_counter() - start_time,

            3
        ),

        "stages": execution_log
    }


# ==========================================
# Unified AI Onboarding Service
# ==========================================

def generate_ai_onboarding_report(
    repository_id: str,
    developer_profile: DeveloperProfile,
    refresh_profiles: bool = False,
    memory_top_k: int = 3
) -> dict:

    start_time = perf_counter()

    execution_log = []

    validate_onboarding_inputs(

        repository_id,

        developer_profile,

        refresh_profiles,

        memory_top_k
    )

    # --------------------------------------
    # Stage 1: Personalized Learning Path
    # --------------------------------------

    learning_path = execute_onboarding_stage(

        "personalized_learning_path",

        generate_personalized_learning_path,

        execution_log,

        repository_id=repository_id,

        developer_profile=developer_profile,

        refresh_profiles=refresh_profiles
    )

    # --------------------------------------
    # Stage 2: Repository Analysis Profiles
    # --------------------------------------

    profiles = execute_onboarding_stage(

        "repository_analysis_profiles",

        retrieve_onboarding_profiles,

        execution_log,

        repository_id
    )

    # --------------------------------------
    # Stage 3: Skill Gap Analysis
    # --------------------------------------

    skill_gap_profile = execute_onboarding_stage(

        "developer_skill_gap_analysis",

        analyze_repository_skill_gaps,

        execution_log,

        repository_id=repository_id,

        developer_profile=developer_profile,

        refresh_profiles=False
    )

    # --------------------------------------
    # Stage 4: Repository Memory
    # --------------------------------------

    memory_profile = execute_onboarding_stage(

        "repository_memory_integration",

        generate_onboarding_memory,

        execution_log,

        repository_id=repository_id,

        learning_path=learning_path,

        top_k=memory_top_k
    )

    # --------------------------------------
    # Stage 5: Structured Prompt
    # --------------------------------------

    prompt_result = execute_onboarding_stage(

        "onboarding_prompt_generation",

        build_onboarding_prompt,

        execution_log,

        technology_profile=profiles[
            "technology_profile"
        ],

        architecture_profile=profiles[
            "architecture_profile"
        ],

        important_file_profile=profiles[
            "important_file_profile"
        ],

        skill_gap_profile=skill_gap_profile,

        learning_path=learning_path,

        memory_profile=memory_profile
    )

    # --------------------------------------
    # Stage 6: Groq LLM Report Generation
    # --------------------------------------

    report = execute_onboarding_stage(

        "ai_report_generation",

        generate_llm_response,

        execution_log,

        prompt=prompt_result["prompt"],

        max_tokens=MAX_COMPLETION_TOKENS
    )

    if not report or not report.strip():

        raise RuntimeError(
            "Groq returned an empty onboarding report."
        )

    report = report.strip()

    # --------------------------------------
    # Stage 7: Report Structure Validation
    # --------------------------------------

    report_validation = execute_onboarding_stage(

        "report_structure_validation",

        validate_onboarding_report,

        execution_log,

        report
    )

    # --------------------------------------
    # Stage 8: Historical Citation Validation
    # --------------------------------------

    citation_validation = execute_onboarding_stage(

        "historical_citation_validation",

        validate_historical_citations,

        execution_log,

        report,

        prompt_result["sources"]
    )

    # --------------------------------------
    # Collect Warnings
    # --------------------------------------

    warnings = []

    for profile in [

        profiles["technology_profile"],

        profiles["architecture_profile"],

        profiles["important_file_profile"],

        skill_gap_profile,

        learning_path,

        memory_profile
    ]:

        warnings.extend(
            profile.get("warnings", [])
        )

    if prompt_result["context_truncated"]:

        warnings.append(

            "Some onboarding evidence was omitted "
            "to fit the prompt context budget."
        )

    if not report_validation["is_valid"]:

        warnings.append(

            "The AI report did not satisfy the "
            "required section structure. "
            "Use the structured learning path "
            "as the authoritative result."
        )

    if not report_validation[
        "within_requested_word_limit"
    ]:

        warnings.append(
            "The AI report exceeded the requested "
            "1000-word limit."
        )

    if not citation_validation["is_valid"]:

        warnings.append(

            "The AI report contains historical "
            "citation identifiers not present "
            "in the supplied source list."
        )

    if (
        prompt_result["sources"]
        and not citation_validation[
            "historical_citations_present"
        ]
    ):

        warnings.append(

            "Historical evidence was supplied, "
            "but the report contains no recognized "
            "historical citations."
        )

    if memory_profile["snapshot_verified"] is not True:

        warnings.append(

            "Historical repository evidence has "
            "not been verified against the "
            "currently imported snapshot."
        )

    report_valid = (

        report_validation["is_valid"]

        and citation_validation["is_valid"]
    )

    status = (

        "onboarding_report_generated"

        if report_valid

        else "onboarding_report_requires_review"
    )

    # --------------------------------------
    # Build Final Response
    # --------------------------------------

    result = {

        "repository_id": repository_id,

        "profile_version": "1.0",

        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "status": status,

        "report_type":
            "AI Personalized Developer Onboarding",

        "llm_configuration": {

            "provider": "Groq",

            "model": GROQ_MODEL,

            "max_completion_tokens":
                MAX_COMPLETION_TOKENS,

            "llm_used": True
        },

        "developer_profile": deepcopy(
            learning_path["developer_profile"]
        ),

        "repository_summary": {

            "technology_summary": profiles[
                "technology_profile"
            ].get("summary", {}),

            "architecture_summary": profiles[
                "architecture_profile"
            ].get("summary", {}),

            "important_file_summary": profiles[
                "important_file_profile"
            ].get("summary", {})
        },

        "technology_stack": profiles[
            "technology_profile"
        ].get("technology_stack", {}),

        "architecture_patterns": profiles[
            "architecture_profile"
        ].get("architecture_patterns", {}),

        "important_files": profiles[
            "important_file_profile"
        ].get("recommendations", []),

        "skill_gap_summary":
            skill_gap_profile["summary"],

        "skill_gap_recommendations":
            skill_gap_profile[
                "learning_recommendations"
            ],

        "learning_path_summary":
            learning_path["summary"],

        "learning_schedule":
            learning_path["daily_schedule"],

        "deferred_activities":
            learning_path["budget_allocation"][
                "deferred_activities"
            ],

        "memory_summary":
            memory_profile["summary"],

        "git_memory_available":
            memory_profile["git_memory_available"],

        "decision_memory_available":
            memory_profile["decision_memory_available"],

        "snapshot_verified":
            memory_profile["snapshot_verified"],

        "activity_memory_mapping":
            memory_profile["activity_memory_mapping"],

        "sources":
            prompt_result["sources"],

        "prompt_metadata": {

            "prompt_version":
                prompt_result["prompt_version"],

            "prompt_characters":
                prompt_result["prompt_characters"],

            "total_context_sections":
                prompt_result["total_context_sections"],

            "context_truncated":
                prompt_result["context_truncated"],

            "truncated_sections":
                prompt_result["truncated_sections"]
        },

        "report": report,

        "report_validation": report_validation,

        "citation_validation": citation_validation,

        "validation": {

            "is_valid": report_valid,

            "learning_path_valid":
                learning_path["validation"]["is_valid"],

            "memory_context_valid":
                memory_profile["validation"]["is_valid"],

            "prompt_valid":
                prompt_result["validation"]["is_valid"],

            "report_structure_valid":
                report_validation["is_valid"],

            "historical_citations_valid":
                citation_validation["is_valid"]
        },

        "pipeline_execution":
            build_onboarding_execution_summary(
                execution_log,
                start_time
            ),

        "warnings": list(dict.fromkeys(warnings)),

        "limitations": [

            "AI-generated explanations may contain "
            "inaccuracies.",

            "Report validation checks structure "
            "rather than complete factual correctness.",

            "Historical citation validation checks "
            "identifiers, not whether cited claims "
            "are supported by those records.",

            "The deterministic learning schedule "
            "is the authoritative learning plan.",

            "Architecture and dependency detection "
            "are based on static repository evidence.",

            "No uploaded repository code was executed "
            "or modified.",

            "Practical task recommendation is "
            "excluded from the current release."
        ]
    }

    json.dumps(result, allow_nan=False)

    return result
