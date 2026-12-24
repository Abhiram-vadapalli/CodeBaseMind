
import json

from pathlib import Path

from backend.config import STORAGE_DIR

from backend.services.technology_detection_service import (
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
    build_onboarding_prompt,
    MAX_PROMPT_CHARACTERS
)

from backend.test_personalized_learning_path_service import (
    create_developer_profile,
    REPOSITORY_ID
)


def test_onboarding_prompt():

    developer = create_developer_profile()

    # Generate the personalized learning path.

    learning_path = generate_personalized_learning_path(

        repository_id=REPOSITORY_ID,

        developer_profile=developer,

        refresh_profiles=False
    )

    assert learning_path["validation"]["is_valid"]

    print("[PASS] Personalized learning path")

    # Retrieve compatible repository profiles.

    technology_profile = (
        get_repository_technology_profile(
            REPOSITORY_ID
        )
    )

    architecture_profile = (
        get_repository_architecture_profile(
            REPOSITORY_ID
        )
    )

    important_file_profile = (
        get_repository_important_file_profile(
            REPOSITORY_ID
        )
    )

    skill_gap_profile = analyze_repository_skill_gaps(

        repository_id=REPOSITORY_ID,

        developer_profile=developer,

        refresh_profiles=False
    )

    print("[PASS] Repository analysis profiles")

    # Generate historical context.

    memory_profile = generate_onboarding_memory(

        repository_id=REPOSITORY_ID,

        learning_path=learning_path
    )

    assert memory_profile["validation"]["is_valid"]

    print("[PASS] Onboarding memory context")

    # Generate the final prompt.

    result = build_onboarding_prompt(

        technology_profile=technology_profile,

        architecture_profile=architecture_profile,

        important_file_profile=important_file_profile,

        skill_gap_profile=skill_gap_profile,

        learning_path=learning_path,

        memory_profile=memory_profile
    )

    assert result["validation"]["is_valid"]

    assert result["status"] == "prompt_generated"

    print("[PASS] Structured onboarding prompt")

    assert result["repository_id"] == REPOSITORY_ID

    print("[PASS] Repository identity validation")

    assert result["total_context_sections"] == 8

    print("[PASS] All context sections included")

    assert result["prompt_characters"] == len(
        result["prompt"]
    )

    assert result["prompt_characters"] <= (
        MAX_PROMPT_CHARACTERS
    )

    print("[PASS] Prompt budget validation")

    # Verify output instructions.

    required_headings = [

        "## 1. Executive Summary",

        "## 2. Repository Overview",

        "## 3. Technology Stack",

        "## 4. Architecture Explanation",

        "## 5. Developer Skill Assessment",

        "## 6. Important Files and Reading Order",

        "## 7. Personalized Learning Roadmap",

        "## 8. Historical Context",

        "## 9. Limitations and Next Steps"
    ]

    for heading in required_headings:

        assert heading in result["prompt"]

    print("[PASS] Report format instructions")

    json.dumps(result, allow_nan=False)

    print("[PASS] JSON serialization")

    # Save the generated prompt for inspection.

    output_directory = (

        Path(STORAGE_DIR)

        / "onboarding_prompt_tests"
    )

    output_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    output_file = (

        output_directory

        / f"{REPOSITORY_ID}_prompt.txt"
    )

    output_file.write_text(

        result["prompt"],

        encoding="utf-8"
    )

    print("[PASS] Prompt exported")

    print("\nONBOARDING PROMPT SUMMARY")

    print(
        "Repository:",
        result["repository_id"]
    )

    print(
        "Prompt characters:",
        result["prompt_characters"]
    )

    print(
        "Maximum characters:",
        result["maximum_prompt_characters"]
    )

    print(
        "Context sections:",
        result["total_context_sections"]
    )

    print(
        "Context truncated:",
        result["context_truncated"]
    )

    print(
        "Truncated sections:",
        result["truncated_sections"]
    )

    print("\nCONTEXT STATISTICS")

    for name, statistics in result[
        "context_statistics"
    ].items():

        print(

            name,

            "| Original:",

            statistics["original_characters"],

            "| Included:",

            statistics["included_characters"],

            "| Truncated:",

            statistics["truncated"]
        )

    print("\nSaved prompt:", output_file)

    return result


if __name__ == "__main__":

    print("=" * 60)

    print("ONBOARDING PROMPT TEST")

    print("=" * 60)

    test_onboarding_prompt()

    print("\n" + "=" * 60)

    print("ALL ONBOARDING PROMPT TESTS PASSED")

    print("=" * 60)
