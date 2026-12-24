
import json

from pathlib import Path
from copy import deepcopy

from backend.config import STORAGE_DIR

from backend.services.ai_onboarding_service import (
    generate_ai_onboarding_report,
    validate_onboarding_report,
    REQUIRED_REPORT_HEADINGS
)

from backend.test_personalized_learning_path_service import (
    create_developer_profile,
    REPOSITORY_ID
)


# ==========================================
# Basic Report Validator Test
# ==========================================

def test_report_validator():

    sample_report = "\n\n".join(

        f"## {heading}\nSample section content."

        for heading in REQUIRED_REPORT_HEADINGS
    )

    validation = validate_onboarding_report(
        sample_report
    )

    assert validation["is_valid"]

    assert validation["detected_sections"] == 9

    incomplete_report = (
        "## 1. Executive Summary\n"
        "Sample summary."
    )

    invalid = validate_onboarding_report(
        incomplete_report
    )

    assert not invalid["is_valid"]

    assert len(invalid["missing_sections"]) == 8

    print("[PASS] Report structure validator")


# ==========================================
# AI Onboarding Service Test
# ==========================================

def test_ai_onboarding_service():

    developer = create_developer_profile()

    original_profile = deepcopy(

        developer.model_dump(mode="json")
    )

    print("\nGenerating AI onboarding report...")

    result = generate_ai_onboarding_report(

        repository_id=REPOSITORY_ID,

        developer_profile=developer,

        refresh_profiles=False,

        memory_top_k=3
    )

    assert result["repository_id"] == REPOSITORY_ID

    print("[PASS] Repository identity")

    assert result["report"].strip()

    print("[PASS] Groq AI report generation")

    assert result["llm_configuration"][
        "llm_used"
    ]

    print("[PASS] LLM configuration")

    assert result["validation"][
        "learning_path_valid"
    ]

    print("[PASS] Personalized learning path")

    assert result["validation"][
        "memory_context_valid"
    ]

    print("[PASS] Repository memory integration")

    assert result["validation"][
        "prompt_valid"
    ]

    print("[PASS] Structured prompt generation")

    # Validate structured schedule.

    schedule = result["learning_schedule"]

    assert len(schedule["days"]) == (
        developer.available_days
    )

    assert all(

        day["scheduled_minutes"]
        <= developer.hours_per_day * 60

        for day in schedule["days"]
    )

    print("[PASS] Learning schedule preservation")

    # Verify original developer profile.

    assert developer.model_dump(
        mode="json"
    ) == original_profile

    print("[PASS] Developer profile preservation")

    assert result["pipeline_execution"][
        "completed_stages"
    ] == 8

    assert result["pipeline_execution"][
        "failed_stages"
    ] == 0

    print("[PASS] All pipeline stages executed")

    json.dumps(result, allow_nan=False)

    print("[PASS] JSON serialization")

    # --------------------------------------
    # Export AI Report
    # --------------------------------------

    output_directory = (

        Path(STORAGE_DIR)

        / "onboarding_reports"
    )

    output_directory.mkdir(

        parents=True,

        exist_ok=True
    )

    json_file = (

        output_directory

        / f"{REPOSITORY_ID}_onboarding.json"
    )

    markdown_file = (

        output_directory

        / f"{REPOSITORY_ID}_onboarding.md"
    )

    json_file.write_text(

        json.dumps(

            result,

            indent=2,

            ensure_ascii=False,

            allow_nan=False
        ),

        encoding="utf-8"
    )

    markdown_file.write_text(

        result["report"],

        encoding="utf-8"
    )

    print("[PASS] Onboarding reports exported")

    # --------------------------------------
    # Display Summary
    # --------------------------------------

    print("\nAI ONBOARDING SUMMARY")

    print(
        "Repository:",
        result["repository_id"]
    )

    print(
        "Status:",
        result["status"]
    )

    print(
        "Model:",
        result["llm_configuration"]["model"]
    )

    print(
        "Prompt characters:",
        result["prompt_metadata"][
            "prompt_characters"
        ]
    )

    print(
        "Report words:",
        result["report_validation"][
            "word_count"
        ]
    )

    print(
        "Detected report sections:",
        result["report_validation"][
            "detected_sections"
        ]
    )

    print(
        "Historical sources:",
        len(result["sources"])
    )

    print(
        "Execution time:",
        result["pipeline_execution"][
            "total_execution_seconds"
        ],
        "seconds"
    )

    print("\nPIPELINE EXECUTION")

    for stage in result[
        "pipeline_execution"
    ]["stages"]:

        print(

            stage["stage"],

            "|",

            stage["status"],

            "|",

            stage["execution_time_ms"],

            "ms"
        )

    print("\nREPORT VALIDATION")

    print(

        json.dumps(

            result["report_validation"],

            indent=2
        )
    )

    print("\nCITATION VALIDATION")

    print(

        json.dumps(

            result["citation_validation"],

            indent=2
        )
    )

    print("\nGENERATED AI ONBOARDING REPORT")

    print(result["report"])

    print("\nWARNINGS")

    for warning in result["warnings"]:

        print("-", warning)

    print("\nEXPORTED FILES")

    print("JSON:", json_file)

    print("Markdown:", markdown_file)

    # Check AI output after saving it,
    # so incomplete reports can be inspected.

    assert result["report_validation"]["is_valid"], (

        "AI report structure requires review: "

        + str(result["report_validation"])
    )

    print("[PASS] AI report structure validation")

    assert result["citation_validation"]["is_valid"], (

        "Historical citations require review: "

        + str(result["citation_validation"])
    )

    print("[PASS] Historical citation validation")

    assert result["status"] == (
        "onboarding_report_generated"
    )

    return result


if __name__ == "__main__":

    print("=" * 60)

    print("AI ONBOARDING SERVICE TEST")

    print("=" * 60)

    test_report_validator()

    test_ai_onboarding_service()

    print("\n" + "=" * 60)

    print("ALL AI ONBOARDING SERVICE TESTS PASSED")

    print("=" * 60)
