
import json

from pathlib import Path

import requests

from backend.config import STORAGE_DIR

from backend.test_personalized_learning_path_service import (
    create_developer_profile,
    REPOSITORY_ID
)


BASE_URL = "http://127.0.0.1:8000"

ONBOARDING_URL = (
    f"{BASE_URL}/repositories/"
    f"{REPOSITORY_ID}/onboarding"
)

REQUEST_TIMEOUT = 120


# ==========================================
# Test 1: API Registration
# ==========================================

def test_endpoint_registration():

    response = requests.get(
        f"{BASE_URL}/openapi.json",
        timeout=REQUEST_TIMEOUT
    )

    assert response.status_code == 200

    paths = response.json()["paths"]

    expected_endpoints = {

        "technologies": ["get", "post"],

        "architecture": ["get", "post"],

        "important-files": ["get", "post"],

        "learning-order": ["get", "post"],

        "skill-gaps": ["post"],

        "learning-path": ["post"],

        "report": ["post"]
    }

    total_endpoints = 0

    for endpoint, methods in expected_endpoints.items():

        path = (
            "/repositories/{repository_id}"
            f"/onboarding/{endpoint}"
        )

        assert path in paths, (
            f"Missing endpoint: {path}"
        )

        for method in methods:

            assert method in paths[path], (
                f"Missing method: {method} {path}"
            )

            total_endpoints += 1

    assert total_endpoints == 11

    print("[PASS] All 11 onboarding APIs registered")


# ==========================================
# Test 2: Repository Profile Retrieval
# ==========================================

def test_repository_profiles():

    profiles = {}

    endpoints = [

        "technologies",

        "architecture",

        "important-files",

        "learning-order"
    ]

    for endpoint in endpoints:

        response = requests.get(

            f"{ONBOARDING_URL}/{endpoint}",

            timeout=REQUEST_TIMEOUT
        )

        assert response.status_code == 200, (
            response.text
        )

        profile = response.json()

        assert profile["repository_id"] == (
            REPOSITORY_ID
        )

        profiles[endpoint] = profile

        print(
            f"[PASS] Retrieved {endpoint} profile"
        )

    return profiles


# ==========================================
# Test 3: Profile Consistency
# ==========================================

def test_profile_consistency(profiles):

    technology = profiles["technologies"]

    architecture = profiles["architecture"]

    important_files = profiles["important-files"]

    learning_order = profiles["learning-order"]

    assert architecture[
        "technology_profile_generated_at"
    ] == technology["generated_at"]

    assert important_files[
        "architecture_profile_generated_at"
    ] == architecture["generated_at"]

    assert learning_order[
        "architecture_profile_generated_at"
    ] == architecture["generated_at"]

    assert learning_order[
        "important_file_profile_generated_at"
    ] == important_files["generated_at"]

    print("[PASS] Repository profile consistency")


# ==========================================
# Test 4: Personalized Learning Path
# ==========================================

def test_learning_path():

    developer = create_developer_profile()

    payload = {

        "developer_profile":
            developer.model_dump(mode="json"),

        "refresh_profiles": False,

        "max_stage_minutes": 120
    }

    response = requests.post(

        f"{ONBOARDING_URL}/learning-path",

        json=payload,

        timeout=REQUEST_TIMEOUT
    )

    assert response.status_code == 200, (
        response.text
    )

    result = response.json()

    assert result["repository_id"] == (
        REPOSITORY_ID
    )

    assert result["status"] == (
        "learning_path_validated"
    )

    assert result["validation"]["is_valid"]

    print("[PASS] Personalized learning path API")

    return result, developer


# ==========================================
# Test 5: Learning Budget Validation
# ==========================================

def test_learning_budget(result, developer):

    schedule = result["daily_schedule"]

    days = schedule["days"]

    assert len(days) == developer.available_days

    daily_limit = developer.hours_per_day * 60

    total_limit = (
        developer.available_days * daily_limit
    )

    total_scheduled_minutes = 0

    for day in days:

        scheduled_minutes = day["scheduled_minutes"]

        assert 0 <= scheduled_minutes <= daily_limit

        session_minutes = sum(

            session["scheduled_minutes"]

            for session in day["sessions"]
        )

        assert scheduled_minutes == session_minutes

        total_scheduled_minutes += scheduled_minutes

    assert total_scheduled_minutes <= total_limit

    allocation = result["budget_allocation"]

    allocated_ids = set(
        allocation["allocated_activity_ids"]
    )

    deferred_ids = set(
        allocation["deferred_activity_ids"]
    )

    assert not allocated_ids.intersection(
        deferred_ids
    )

    scheduled_ids = {

        session["activity_id"]

        for day in days

        for session in day["sessions"]
    }

    assert scheduled_ids == allocated_ids

    print("[PASS] Daily learning budget validation")

    print("[PASS] Allocated and deferred activities")

    print(
        "Total scheduled minutes:",
        total_scheduled_minutes
    )

    print(
        "Total available minutes:",
        total_limit
    )


# ==========================================
# Test 6: Previously Generated AI Report
# ==========================================

def test_saved_ai_report():

    report_path = (

        Path(STORAGE_DIR)

        / "onboarding_reports"

        / f"{REPOSITORY_ID}_onboarding.json"
    )

    assert report_path.is_file(), (
        "Previous AI onboarding report not found. "
        "Run backend.test_ai_onboarding_service first."
    )

    result = json.loads(

        report_path.read_text(
            encoding="utf-8"
        )
    )

    assert result["repository_id"] == (
        REPOSITORY_ID
    )

    assert result["status"] == (
        "onboarding_report_generated"
    )

    assert result["report"].strip()

    assert result["report_validation"]["is_valid"]

    assert result["report_validation"][
        "detected_sections"
    ] == 9

    assert result["citation_validation"]["is_valid"]

    assert result["validation"]["learning_path_valid"]

    assert result["validation"]["memory_context_valid"]

    assert result["validation"]["prompt_valid"]

    assert result["llm_configuration"]["provider"] == (
        "Groq"
    )

    print("[PASS] Saved AI onboarding report")

    print("[PASS] Report structure and citation validation")

    print("[PASS] Repository memory integration")

    return result


# ==========================================
# Test 7: Invalid Developer Profile
# ==========================================

def test_invalid_developer_profile():

    developer = create_developer_profile()

    profile = developer.model_dump(
        mode="json"
    )

    profile["available_days"] = 0

    response = requests.post(

        f"{ONBOARDING_URL}/learning-path",

        json={

            "developer_profile": profile,

            "refresh_profiles": False
        },

        timeout=REQUEST_TIMEOUT
    )

    assert response.status_code == 422

    print("[PASS] Invalid developer profile rejected")


# ==========================================
# Test 8: Invalid Repository ID
# ==========================================

def test_invalid_repository_id():

    response = requests.get(

        f"{BASE_URL}/repositories/"
        "invalid_repo/onboarding/technologies",

        timeout=REQUEST_TIMEOUT
    )

    assert response.status_code == 400

    print("[PASS] Invalid repository ID rejected")


# ==========================================
# Test 9: JSON Compatibility
# ==========================================

def test_json_compatibility(*results):

    for result in results:

        serialized = json.dumps(

            result,

            ensure_ascii=False,

            allow_nan=False
        )

        restored = json.loads(serialized)

        assert restored == result

    print("[PASS] JSON response compatibility")


# ==========================================
# Final Integration Test
# ==========================================

def run_onboarding_integration_tests():

    test_endpoint_registration()

    profiles = test_repository_profiles()

    test_profile_consistency(profiles)

    learning_path, developer = test_learning_path()

    test_learning_budget(
        learning_path,
        developer
    )

    report = test_saved_ai_report()

    test_invalid_developer_profile()

    test_invalid_repository_id()

    test_json_compatibility(
        profiles,
        learning_path,
        report
    )

    print("\nFINAL ONBOARDING SUMMARY")

    print("Repository:", REPOSITORY_ID)

    print(
        "Learning path status:",
        learning_path["status"]
    )

    print(
        "AI report status:",
        report["status"]
    )

    print(
        "AI report sections:",
        report["report_validation"][
            "detected_sections"
        ]
    )

    print(
        "Git memory available:",
        report["git_memory_available"]
    )

    print(
        "Snapshot verified:",
        report["snapshot_verified"]
    )

    print(
        "Additional Groq API calls: 0"
    )


if __name__ == "__main__":

    print("=" * 60)

    print("FINAL ONBOARDING INTEGRATION TEST")

    print("=" * 60)

    run_onboarding_integration_tests()

    print("\n" + "=" * 60)

    print("ALL ONBOARDING INTEGRATION TESTS PASSED")

    print("PHASE 14 CORE IMPLEMENTATION COMPLETED")

    print("=" * 60)
