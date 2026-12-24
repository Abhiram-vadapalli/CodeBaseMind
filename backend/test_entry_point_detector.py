
import json

from pathlib import Path
from tempfile import TemporaryDirectory

from backend.analysis.repository_structure_analyzer import (
    analyze_repository_structure
)

from backend.analysis.entry_point_detector import (
    detect_repository_entry_points
)


def test_entry_point_detector():

    print("=" * 60)
    print("APPLICATION ENTRY POINT DETECTION TEST")
    print("=" * 60)

    sample_files = {

        "backend/main.py": (
            "from fastapi import FastAPI\n"
            "app = FastAPI()\n"
            "\n"
            'if __name__ == "__main__":\n'
            '    print("Starting application")\n'
        ),

        "backend/services/user_service.py": (
            "def get_user():\n"
            "    return {}\n"
        ),

        "backend/cli.py": (
            "import argparse\n"
            "\n"
            'if __name__ == "__main__":\n'
            "    pass\n"
        ),

        "frontend/src/main.jsx": (
            "import React from 'react';\n"
            "import ReactDOM from 'react-dom/client';\n"
        ),

        "frontend/package.json": json.dumps({
            "name": "sample-frontend",
            "scripts": {
                "dev": "vite",
                "build": "vite build",
                "preview": "vite preview"
            }
        }),

        "notebooks/analysis.ipynb": json.dumps({
            "cells": [],
            "metadata": {},
            "nbformat": 4,
            "nbformat_minor": 5
        }),

        "README.md": (
            "# Sample Application\n"
            "Developer documentation."
        ),

        "tests/test_main.py": (
            'if __name__ == "__main__":\n'
            "    pass\n"
        ),

        "backend/utils/helper.py": (
            "def helper():\n"
            "    return True\n"
        )
    }

    with TemporaryDirectory() as directory:

        repository_path = Path(directory)

        # Create temporary repository files.

        for relative_path, content in (
            sample_files.items()
        ):

            file_path = (
                repository_path / relative_path
            )

            file_path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            file_path.write_text(
                content,
                encoding="utf-8"
            )

        structure_profile = (
            analyze_repository_structure(
                list(sample_files.keys())
            )
        )

        result = detect_repository_entry_points(
            repository_path,
            structure_profile
        )

        print("\nSUMMARY")

        for key, value in result["summary"].items():

            print(f"{key}: {value}")

        print("\nDETECTED ENTRY POINTS")

        for entry in result["entry_points"]:

            print(
                f"{entry['file_path']} | "
                f"{entry['entry_type']} | "
                f"Score: {entry['score']}"
            )

        print("\nRECOMMENDED READING POINTS")

        for entry in result["reading_points"]:

            print(
                f"{entry['file_path']} | "
                f"{entry['entry_type']}"
            )

        print("\nPRIMARY ENTRY POINT")

        print(json.dumps(
            result["primary_entry_point"],
            indent=4
        ))

        # ==================================
        # Basic Validation
        # ==================================

        assert result[
            "summary"
        ]["total_files_considered"] == 9

        assert result[
            "summary"
        ]["total_entry_points"] == 7

        assert result[
            "summary"
        ]["total_entry_point_files"] == 4

        assert result[
            "summary"
        ]["total_reading_points"] == 2

        assert result[
            "summary"
        ]["total_content_files_analyzed"] == 5

        assert result["failed_files"] == []

        entries = {
            (
                entry["file_path"],
                entry["entry_type"]
            )
            for entry in result["entry_points"]
        }

        assert (
            "backend/main.py",
            "fastapi_application"
        ) in entries

        assert (
            "backend/main.py",
            "python_main_guard"
        ) in entries

        assert (
            "backend/cli.py",
            "cli_application"
        ) in entries

        assert (
            "frontend/src/main.jsx",
            "frontend_application"
        ) in entries

        assert (
            "frontend/package.json",
            "package_startup_scripts"
        ) in entries

        assert result[
            "primary_entry_point"
        ]["entry_type"] == "fastapi_application"

        assert result[
            "recommended_reading_point"
        ]["file_path"] == "README.md"

        assert not any(
            entry["file_path"].startswith("tests/")
            for entry in result["entry_points"]
        )

        package_entry = next(
            entry
            for entry in result["entry_points"]
            if entry["entry_type"]
            == "package_startup_scripts"
        )

        assert package_entry[
            "evidence"
        ][0]["details"]["script_names"] == [
            "dev",
            "preview"
        ]

        print("\n[PASS] Python entry point detection")
        print("[PASS] FastAPI initialization detection")
        print("[PASS] Python main guard detection")
        print("[PASS] CLI entry point detection")
        print("[PASS] Frontend entry point detection")
        print("[PASS] Package startup script detection")
        print("[PASS] Notebook reading point detection")
        print("[PASS] README prioritization")
        print("[PASS] Test file exclusion")
        print("[PASS] Entry point ranking")

    print("\n" + "=" * 60)

    print("ALL ENTRY POINT DETECTION TESTS PASSED")

    print("=" * 60)


if __name__ == "__main__":

    test_entry_point_detector()
