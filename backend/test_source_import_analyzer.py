
import json

from pathlib import Path
from tempfile import TemporaryDirectory

from backend.analysis.source_import_analyzer import (
    analyze_repository_imports
)


def test_source_import_analyzer():

    print("=" * 60)
    print("SOURCE CODE IMPORT ANALYSIS TEST")
    print("=" * 60)

    with TemporaryDirectory() as directory:

        repository_path = Path(directory)

        sample_files = {

            "main.py": """
import os
import pandas as pd
import numpy as np
from fastapi import FastAPI
from sklearn.model_selection import train_test_split
from .utils import helper
import custom_library

# import tensorflow
message = "import torch"
""",

            "app.js": """
import React from "react";
import axios from "axios";
const express = require("express");
import helper from "./helper.js";

// import Vue from "vue";
""",

            "component.tsx": """
import React from "react";
import { Button } from "@mui/material";
import { configureStore } from "@reduxjs/toolkit";
""",

            "README.md": "# Sample Repository"
        }

        for filename, content in sample_files.items():

            file_path = repository_path / filename

            file_path.write_text(
                content.strip(),
                encoding="utf-8"
            )

        notebook = {
            "cells": [
                {
                    "cell_type": "markdown",
                    "source": [
                        "# Data Analysis\n",
                        "import tensorflow"
                    ]
                },
                {
                    "cell_type": "code",
                    "source": [
                        "import pandas as pd\n",
                        "import seaborn as sns\n",
                        "import matplotlib.pyplot as plt"
                    ]
                },
                {
                    "cell_type": "code",
                    "source": [
                        "%matplotlib inline\n",
                        "import numpy as np"
                    ]
                }
            ],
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

        result = analyze_repository_imports(
            repository_path=repository_path,
            file_paths=file_paths
        )

        print("\nAnalyzed source files:")

        for filename in result["analyzed_files"]:

            print("-", filename)

        print("\nDetected technologies:")

        for technology in result["unique_technologies"]:

            print("-", technology)

        print("\nUnknown packages:")

        for package in result["unknown_packages"]:

            print("-", package)

        print("\nSummary:")

        for key in [
            "total_source_files_analyzed",
            "total_imports",
            "total_recognized_imports",
            "total_standard_library_imports",
            "total_unknown_imports",
            "total_unique_technologies"
        ]:

            print(f"{key}: {result[key]}")

        assert result[
            "total_source_files_analyzed"
        ] == 4

        assert result["total_imports"] == 16

        assert result[
            "total_recognized_imports"
        ] == 14

        assert result[
            "total_standard_library_imports"
        ] == 1

        assert result[
            "total_unknown_imports"
        ] == 1

        assert result[
            "total_unique_technologies"
        ] == 11

        assert result["failed_files"] == []

        expected_technologies = {
            "Pandas",
            "NumPy",
            "FastAPI",
            "Scikit-learn",
            "React",
            "Axios",
            "Express",
            "Material UI",
            "Redux",
            "Seaborn",
            "Matplotlib"
        }

        assert set(
            result["unique_technologies"]
        ) == expected_technologies

        assert "TensorFlow" not in (
            result["unique_technologies"]
        )

        assert "PyTorch" not in (
            result["unique_technologies"]
        )

        assert "Vue.js" not in (
            result["unique_technologies"]
        )

        assert result["unknown_packages"] == [
            "custom_library"
        ]

        notebook_imports = [
            item
            for item in result["imports"]
            if item["source_file"] == "analysis.ipynb"
        ]

        assert len(notebook_imports) == 4

        assert all(
            item["notebook_cell"] is not None
            for item in notebook_imports
        )

        print("\n[PASS] Python AST import extraction")
        print("[PASS] JavaScript import extraction")
        print("[PASS] TypeScript import extraction")
        print("[PASS] Notebook import extraction")
        print("[PASS] Scoped package detection")
        print("[PASS] Standard library identification")
        print("[PASS] Relative import exclusion")
        print("[PASS] Comment and string exclusion")
        print("[PASS] Technology deduplication")
        print("[PASS] Unknown package handling")

        print("\n" + "=" * 60)
        print("ALL SOURCE IMPORT ANALYSIS TESTS PASSED")
        print("=" * 60)


if __name__ == "__main__":

    test_source_import_analyzer()
