
import json

from pathlib import Path
from tempfile import TemporaryDirectory

from backend.analysis.development_tool_detector import (
    analyze_repository_tools
)


def test_development_tool_detector():

    print("=" * 60)
    print("DEVELOPMENT TOOL DETECTION TEST")
    print("=" * 60)

    with TemporaryDirectory() as directory:

        repository_path = Path(directory)

        sample_files = {

            "Dockerfile": "FROM python:3.12",

            "Dockerfile.dev": "FROM python:3.12",

            "docker-compose.yml": "services: {}",

            ".github/workflows/ci.yml": "name: CI",

            ".github/workflows/deploy.yaml": (
                "name: Deployment"
            ),

            "Jenkinsfile": "pipeline {}",

            "infrastructure/main.tf": "",

            "frontend/vite.config.ts": "",

            "frontend/tailwind.config.js": "",

            "frontend/eslint.config.js": "",

            "pytest.ini": "[pytest]",

            ".prettierrc": "{}",

            "render.yaml": "services: []",

            "README.md": "# Sample Repository",

            "main.py": "print('Hello')",

            "docs/workflow.yml": "name: Example"
        }

        for filename, content in sample_files.items():

            file_path = repository_path / filename

            file_path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            file_path.write_text(
                content,
                encoding="utf-8"
            )

        result = analyze_repository_tools(
            repository_path=repository_path,
            file_paths=list(sample_files.keys())
        )

        print("\nDetected development tools:")

        for tool in result["tools"]:

            print(
                f"- {tool['name']} "
                f"({tool['category']}) "
                f"| Evidence: {tool['evidence_count']}"
            )

        print("\nCategory distribution:")

        print(json.dumps(
            result["category_distribution"],
            indent=4
        ))

        print("\nSummary:")

        for key in [
            "total_files_analyzed",
            "total_configuration_files",
            "total_tools_detected",
            "total_categories"
        ]:

            print(f"{key}: {result[key]}")

        assert result["total_files_analyzed"] == 16

        assert result[
            "total_configuration_files"
        ] == 13

        assert result["total_tools_detected"] == 11

        assert result["total_categories"] == 10

        assert result["skipped_files"] == []

        expected_tools = {
            "Docker",
            "Docker Compose",
            "GitHub Actions",
            "Jenkins",
            "Terraform",
            "Vite",
            "Tailwind CSS",
            "ESLint",
            "Pytest",
            "Prettier",
            "Render"
        }

        detected_names = {
            tool["name"]
            for tool in result["tools"]
        }

        assert detected_names == expected_tools

        docker = next(
            tool for tool in result["tools"]
            if tool["name"] == "Docker"
        )

        assert docker["evidence_count"] == 2

        github_actions = next(
            tool for tool in result["tools"]
            if tool["name"] == "GitHub Actions"
        )

        assert github_actions["evidence_count"] == 2

        assert "docs/workflow.yml" not in (
            result["configuration_files"]
        )

        print("\n[PASS] Exact filename detection")
        print("[PASS] Wildcard pattern detection")
        print("[PASS] Directory pattern detection")
        print("[PASS] Nested configuration detection")
        print("[PASS] Development tool deduplication")
        print("[PASS] Evidence tracking")
        print("[PASS] Unrelated file exclusion")
        print("[PASS] Category distribution")

        print("\n" + "=" * 60)
        print("ALL DEVELOPMENT TOOL DETECTION TESTS PASSED")
        print("=" * 60)


if __name__ == "__main__":

    test_development_tool_detector()
