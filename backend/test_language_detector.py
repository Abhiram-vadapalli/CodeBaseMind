
import json

from pathlib import Path
from tempfile import TemporaryDirectory

from backend.analysis.language_detector import (
    analyze_language_distribution
)


def test_language_detector():

    print("=" * 60)
    print("PROGRAMMING LANGUAGE DETECTION TEST")
    print("=" * 60)

    with TemporaryDirectory() as directory:

        repository_path = Path(directory)

        sample_files = {
            "main.py": "print('Hello')",
            "utils.py": "def add(a, b): return a + b",
            "app.js": "console.log('Hello');",
            "component.tsx": "export default App;",
            "database.sql": "SELECT * FROM users;",
            "README.md": "# Sample Repository",
            "dataset.csv": "id,name\n1,Sample"
        }

        for filename, content in sample_files.items():

            file_path = repository_path / filename

            file_path.write_text(
                content,
                encoding="utf-8"
            )

        notebook = {
            "cells": [],
            "metadata": {
                "language_info": {
                    "name": "python"
                },
                "kernelspec": {
                    "language": "python",
                    "name": "python3"
                }
            },
            "nbformat": 4,
            "nbformat_minor": 5
        }

        notebook_path = (
            repository_path / "analysis.ipynb"
        )

        notebook_path.write_text(
            json.dumps(notebook),
            encoding="utf-8"
        )

        file_paths = list(sample_files.keys())

        file_paths.append("analysis.ipynb")

        result = analyze_language_distribution(
            repository_path=repository_path,
            file_paths=file_paths
        )

        print(json.dumps(result, indent=4))

        assert result["total_files_analyzed"] == 8

        assert result["total_recognized_files"] == 6

        assert result["total_unrecognized_files"] == 2

        assert result["total_languages"] == 4

        assert result["primary_language"] == "Python"

        python_language = next(
            item
            for item in result["language_distribution"]
            if item["language"] == "Python"
        )

        assert python_language["file_count"] == 3

        assert python_language["percentage"] == 50.0

        notebook_result = next(
            item
            for item in result["detected_files"]
            if item["file_path"] == "analysis.ipynb"
        )

        assert notebook_result["language"] == "Python"

        assert notebook_result["detection_method"] == (
            "notebook_metadata"
        )

        print("\n[PASS] File extension detection")
        print("[PASS] Notebook language detection")
        print("[PASS] Language distribution")
        print("[PASS] Primary language identification")
        print("[PASS] Unrecognized file handling")

        print("\n" + "=" * 60)
        print("ALL LANGUAGE DETECTION TESTS PASSED")
        print("=" * 60)


if __name__ == "__main__":

    test_language_detector()
