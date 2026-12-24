
import json

from pathlib import Path
from tempfile import TemporaryDirectory

from backend.analysis.dependency_file_analyzer import (
    analyze_repository_dependencies
)


def test_dependency_file_analyzer():

    print("=" * 60)
    print("DEPENDENCY FILE ANALYSIS TEST")
    print("=" * 60)

    with TemporaryDirectory() as directory:

        repository_path = Path(directory)

        sample_files = {

            "requirements.txt": """
fastapi==0.115.0
uvicorn>=0.30.0
chromadb
sentence-transformers
groq
psycopg[binary]>=3.2.0
custom-unknown-library==1.0.0
# This is a comment
""",

            "package.json": json.dumps({
                "dependencies": {
                    "react": "^19.0.0",
                    "axios": "^1.7.0",
                    "tailwindcss": "^4.0.0"
                },
                "devDependencies": {
                    "vite": "^6.0.0"
                }
            }),

            "pyproject.toml": """
[project]
name = "sample-project"
version = "1.0.0"

dependencies = [
    "pandas>=2.0",
    "numpy",
    "scikit-learn"
]

[project.optional-dependencies]
test = ["pytest"]
""",

            "Pipfile": """
[packages]
flask = "*"

[dev-packages]
pytest = "*"
""",

            "environment.yml": """
name: sample-environment

dependencies:
  - python=3.12
  - pandas=2.2
  - matplotlib
  - pip
  - pip:
      - networkx
      - seaborn
""",

            "README.md": "# Sample Repository"
        }

        for filename, content in sample_files.items():

            file_path = repository_path / filename

            file_path.write_text(
                content.strip(),
                encoding="utf-8"
            )

        result = analyze_repository_dependencies(
            repository_path=repository_path,
            file_paths=list(sample_files.keys())
        )

        print("\nAnalyzed dependency files:")

        for filename in result["analyzed_files"]:

            print("-", filename)

        print("\nDetected technologies:")

        for technology in result["unique_technologies"]:

            print("-", technology)

        print("\nSummary:")

        for key in [
            "total_dependency_files",
            "total_dependencies",
            "total_recognized_dependencies",
            "total_unrecognized_dependencies",
            "total_unique_technologies"
        ]:

            print(f"{key}: {result[key]}")

        assert result["total_dependency_files"] == 5

        assert result["total_dependencies"] == 21

        assert (
            result["total_recognized_dependencies"]
            == 20
        )

        assert (
            result["total_unrecognized_dependencies"]
            == 1
        )

        assert result["total_unique_technologies"] == 18

        assert result["failed_files"] == []

        expected_technologies = {
            "FastAPI",
            "React",
            "Pandas",
            "Flask",
            "NetworkX",
            "ChromaDB",
            "Groq",
            "Vite",
            "Scikit-learn",
            "PostgreSQL Driver (Psycopg)"
        }

        assert expected_technologies.issubset(
            set(result["unique_technologies"])
        )

        psycopg = next(
            item
            for item in result["dependencies"]
            if item["package_name"] == "psycopg"
        )

        assert psycopg["version"] == ">=3.2.0"

        assert psycopg["recognized"] is True

        vite = next(
            item
            for item in result["dependencies"]
            if item["package_name"] == "vite"
        )

        assert vite["dependency_type"] == (
            "development"
        )

        unknown = next(
            item
            for item in result["dependencies"]
            if not item["recognized"]
        )

        assert unknown["package_name"] == (
            "custom-unknown-library"
        )

        print("\n[PASS] requirements.txt parsing")
        print("[PASS] package.json parsing")
        print("[PASS] pyproject.toml parsing")
        print("[PASS] Pipfile parsing")
        print("[PASS] Conda environment parsing")
        print("[PASS] Version extraction")
        print("[PASS] Development dependency detection")
        print("[PASS] Technology deduplication")
        print("[PASS] Unknown package handling")

        print("\n" + "=" * 60)
        print("ALL DEPENDENCY FILE ANALYSIS TESTS PASSED")
        print("=" * 60)


if __name__ == "__main__":

    test_dependency_file_analyzer()
