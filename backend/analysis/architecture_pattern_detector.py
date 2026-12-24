
from pathlib import PurePosixPath


# ==========================================
# Architecture Technology Groups
# ==========================================

BACKEND_FRAMEWORKS = {
    "fastapi",
    "django",
    "flask",
    "express",
    "nestjs",
    "spring boot"
}

FRONTEND_FRAMEWORKS = {
    "react",
    "next.js",
    "angular",
    "vue.js",
    "nuxt",
    "svelte"
}

DATA_ANALYTICS_TOOLS = {
    "pandas",
    "numpy",
    "polars",
    "scipy"
}

VISUALIZATION_TOOLS = {
    "matplotlib",
    "seaborn",
    "plotly",
    "bokeh"
}

ML_FRAMEWORKS = {
    "scikit-learn",
    "tensorflow",
    "pytorch",
    "keras",
    "xgboost",
    "lightgbm",
    "catboost"
}

LLM_TOOLS = {
    "groq",
    "openai sdk",
    "anthropic sdk",
    "langchain",
    "llamaindex",
    "hugging face transformers",
    "ollama"
}

VECTOR_SEARCH_TOOLS = {
    "chromadb",
    "faiss",
    "pinecone",
    "qdrant",
    "weaviate",
    "elasticsearch"
}

CLI_TOOLS = {
    "argparse",
    "click",
    "typer"
}


# ==========================================
# Architecture Descriptions
# ==========================================

ARCHITECTURE_DESCRIPTIONS = {
    "Layered Architecture": (
        "The repository appears to separate "
        "application responsibilities into layers."
    ),

    "MVC Architecture": (
        "The repository contains structures "
        "associated with Model-View-Controller."
    ),

    "Full-Stack Application": (
        "The repository contains frontend "
        "and backend application technologies."
    ),

    "REST API Backend": (
        "The repository contains API framework "
        "and routing-related evidence."
    ),

    "Microservices-style": (
        "Multiple service directories contain "
        "independent configuration evidence."
    ),

    "Notebook-Based Project": (
        "Jupyter notebooks form a significant "
        "part of the repository."
    ),

    "Data Science Project": (
        "The repository contains data analysis "
        "and dataset-related evidence."
    ),

    "Machine Learning Project": (
        "The repository contains machine learning "
        "technologies and analytical components."
    ),

    "RAG Application": (
        "The repository contains language model, "
        "retrieval and vector search components."
    ),

    "Frontend Application": (
        "The repository contains frontend "
        "frameworks and interface components."
    ),

    "CLI Application": (
        "The repository contains command-line "
        "application evidence."
    )
}


# ==========================================
# Extract Repository Signals
# ==========================================

def extract_repository_signals(
    structure_profile: dict,
    technology_profile: dict
) -> dict:

    files = structure_profile.get("files", [])

    directory_paths = {
        item["directory_path"].casefold()
        for item in structure_profile.get(
            "directory_statistics", []
        )
    }

    directory_names = {
        PurePosixPath(path).name
        for path in directory_paths
    }

    file_names = {
        item["file_name"].casefold()
        for item in files
    }

    technologies = {
        item["name"].casefold()
        for item in technology_profile.get(
            "technologies", []
        )
    }

    category_counts = structure_profile.get(
        "file_category_distribution", {}
    )

    return {
        "files": files,
        "file_names": file_names,
        "directory_paths": directory_paths,
        "directory_names": directory_names,
        "technologies": technologies,
        "category_counts": category_counts
    }


# ==========================================
# Create Evidence Record
# ==========================================

def create_evidence(
    evidence_type: str,
    values: list[str],
    weight: int,
    description: str
) -> dict:

    return {
        "evidence_type": evidence_type,
        "values": sorted(set(values)),
        "weight": weight,
        "description": description
    }


# ==========================================
# Create Architecture Pattern
# ==========================================

def create_pattern(
    name: str,
    evidence: list[dict],
    maximum_score: int
) -> dict:

    score = sum(
        item["weight"]
        for item in evidence
    )

    normalized_score = round(
        min(score / maximum_score, 1) * 100,
        2
    )

    if normalized_score >= 80:

        evidence_strength = "strong"

    elif normalized_score >= 60:

        evidence_strength = "moderate"

    else:

        evidence_strength = "limited"

    return {
        "name": name,
        "description": (
            ARCHITECTURE_DESCRIPTIONS[name]
        ),
        "score": score,
        "maximum_score": maximum_score,
        "match_score": normalized_score,
        "evidence_strength": evidence_strength,
        "evidence_count": len(evidence),
        "evidence": evidence
    }


# ==========================================
# Match Technology Groups
# ==========================================

def match_technologies(
    signals: dict,
    technology_group: set[str]
) -> list[str]:

    return sorted(
        signals["technologies"]
        .intersection(technology_group)
    )


# ==========================================
# Match Directory Groups
# ==========================================

def match_directories(
    signals: dict,
    directory_group: set[str]
) -> list[str]:

    return sorted(
        signals["directory_names"]
        .intersection(directory_group)
    )


# ==========================================
# Layered Architecture
# ==========================================

def detect_layered_architecture(
    signals: dict
) -> dict | None:

    layer_groups = {
        "API Layer": {
            "api", "routes", "routers", "controllers"
        },

        "Service Layer": {
            "services", "service", "business"
        },

        "Data Access Layer": {
            "database", "repositories",
            "repository", "dao"
        },

        "Model Layer": {
            "models", "entities", "schemas"
        }
    }

    evidence = []

    for layer, directories in layer_groups.items():

        matched = match_directories(
            signals,
            directories
        )

        if matched:

            evidence.append(
                create_evidence(
                    "directory",
                    matched,
                    25,
                    f"Evidence of {layer}"
                )
            )

    if len(evidence) < 3:

        return None

    return create_pattern(
        "Layered Architecture",
        evidence,
        100
    )


# ==========================================
# MVC Architecture
# ==========================================

def detect_mvc_architecture(
    signals: dict
) -> dict | None:

    groups = {
        "Model": {"models", "model"},
        "View": {"views", "view", "templates"},
        "Controller": {"controllers", "controller"}
    }

    evidence = []

    for component, directories in groups.items():

        matched = match_directories(
            signals,
            directories
        )

        if matched:

            evidence.append(
                create_evidence(
                    "directory",
                    matched,
                    1,
                    f"Evidence of {component}"
                )
            )

    if len(evidence) != 3:

        return None

    return create_pattern(
        "MVC Architecture",
        evidence,
        3
    )


# ==========================================
# Full-Stack Application
# ==========================================

def detect_full_stack_application(
    signals: dict
) -> dict | None:

    frontend = match_technologies(
        signals,
        FRONTEND_FRAMEWORKS
    )

    backend = match_technologies(
        signals,
        BACKEND_FRAMEWORKS
    )

    if not frontend or not backend:

        return None

    evidence = [
        create_evidence(
            "technology",
            frontend,
            40,
            "Frontend framework detected"
        ),

        create_evidence(
            "technology",
            backend,
            40,
            "Backend framework detected"
        )
    ]

    directories = match_directories(
        signals,
        {"frontend", "backend", "client", "server"}
    )

    if directories:

        evidence.append(
            create_evidence(
                "directory",
                directories,
                20,
                "Application separation evidence"
            )
        )

    return create_pattern(
        "Full-Stack Application",
        evidence,
        100
    )


# ==========================================
# REST API Backend
# ==========================================

def detect_api_backend(
    signals: dict
) -> dict | None:

    frameworks = match_technologies(
        signals,
        BACKEND_FRAMEWORKS
    )

    directories = match_directories(
        signals,
        {"api", "routes", "routers", "endpoints"}
    )

    route_files = [
        item["file_path"]
        for item in signals["files"]
        if item["category"] == "source_code"
        and (
            "route" in item["file_name"].casefold()
            or "endpoint" in item["file_name"].casefold()
        )
    ]

    if not frameworks:

        return None

    if not directories and not route_files:

        return None

    evidence = [
        create_evidence(
            "technology",
            frameworks,
            40,
            "Backend framework detected"
        )
    ]

    if directories:

        evidence.append(
            create_evidence(
                "directory",
                directories,
                30,
                "API directory evidence"
            )
        )

    if route_files:

        evidence.append(
            create_evidence(
                "file",
                route_files,
                30,
                "Route-related source files"
            )
        )

    return create_pattern(
        "REST API Backend",
        evidence,
        100
    )


# ==========================================
# Microservices-Style Architecture
# ==========================================

def detect_microservices_style(
    signals: dict
) -> dict | None:

    service_directories = set()

    service_manifests = {
        "dockerfile",
        "package.json",
        "requirements.txt",
        "pyproject.toml",
        "pom.xml",
        "go.mod"
    }

    for item in signals["files"]:

        path = PurePosixPath(
            item["file_path"]
        )

        parts = path.parts

        if path.name.casefold() not in (
            service_manifests
        ):

            continue

        for index, part in enumerate(parts[:-1]):

            if part.casefold() not in {
                "services",
                "microservices"
            }:

                continue

            if len(parts) == index + 3:

                service_directories.add(
                    "/".join(parts[:index + 2])
                )

    if len(service_directories) < 2:

        return None

    evidence = [
        create_evidence(
            "directory",
            list(service_directories),
            70,
            "Multiple independently configured "
            "service directories"
        )
    ]

    if "docker compose" in signals["technologies"]:

        evidence.append(
            create_evidence(
                "technology",
                ["Docker Compose"],
                30,
                "Container orchestration evidence"
            )
        )

    return create_pattern(
        "Microservices-style",
        evidence,
        100
    )


# ==========================================
# Notebook-Based Project
# ==========================================

def detect_notebook_project(
    signals: dict
) -> dict | None:

    notebooks = [
        item["file_path"]
        for item in signals["files"]
        if item["category"] == "notebook"
    ]

    if not notebooks:

        return None

    source_count = signals["category_counts"].get(
        "source_code", 0
    )

    evidence = [
        create_evidence(
            "file",
            notebooks,
            60,
            "Jupyter notebooks detected"
        )
    ]

    if len(notebooks) >= source_count:

        evidence.append(
            create_evidence(
                "structure",
                ["Notebook-oriented organization"],
                40,
                "Notebook count is at least "
                "the source code file count"
            )
        )

    return create_pattern(
        "Notebook-Based Project",
        evidence,
        100
    )


# ==========================================
# Data Science Project
# ==========================================

def detect_data_science_project(
    signals: dict
) -> dict | None:

    analytics = match_technologies(
        signals,
        DATA_ANALYTICS_TOOLS
    )

    visualization = match_technologies(
        signals,
        VISUALIZATION_TOOLS
    )

    datasets = [
        item["file_path"]
        for item in signals["files"]
        if item["category"] == "data"
    ]

    notebooks = [
        item["file_path"]
        for item in signals["files"]
        if item["category"] == "notebook"
    ]

    if not analytics:

        return None

    if not datasets and not notebooks:

        return None

    evidence = [
        create_evidence(
            "technology",
            analytics,
            35,
            "Data analytics libraries detected"
        )
    ]

    if visualization:

        evidence.append(
            create_evidence(
                "technology",
                visualization,
                20,
                "Visualization libraries detected"
            )
        )

    if datasets:

        evidence.append(
            create_evidence(
                "file",
                datasets,
                25,
                "Dataset files detected"
            )
        )

    if notebooks:

        evidence.append(
            create_evidence(
                "file",
                notebooks,
                20,
                "Analytical notebooks detected"
            )
        )

    return create_pattern(
        "Data Science Project",
        evidence,
        100
    )


# ==========================================
# Machine Learning Project
# ==========================================

def detect_machine_learning_project(
    signals: dict
) -> dict | None:

    frameworks = match_technologies(
        signals,
        ML_FRAMEWORKS
    )

    if not frameworks:

        return None

    model_files = [
        item["file_path"]
        for item in signals["files"]
        if item["category"] == "model_artifact"
    ]

    training_files = [
        item["file_path"]
        for item in signals["files"]
        if item["category"] == "source_code"
        and any(
            keyword in item["file_name"].casefold()
            for keyword in {
                "train", "predict", "inference"
            }
        )
    ]

    evidence = [
        create_evidence(
            "technology",
            frameworks,
            40,
            "Machine learning frameworks detected"
        )
    ]

    if model_files:

        evidence.append(
            create_evidence(
                "file",
                model_files,
                30,
                "Model artifact filenames detected"
            )
        )

    if training_files:

        evidence.append(
            create_evidence(
                "file",
                training_files,
                30,
                "Training or inference modules detected"
            )
        )

    return create_pattern(
        "Machine Learning Project",
        evidence,
        100
    )


# ==========================================
# RAG Application
# ==========================================

def detect_rag_application(
    signals: dict
) -> dict | None:

    llm_tools = match_technologies(
        signals,
        LLM_TOOLS
    )

    vector_tools = match_technologies(
        signals,
        VECTOR_SEARCH_TOOLS
    )

    retrieval_directories = match_directories(
        signals,
        {"retrieval", "rag", "retrievers"}
    )

    retrieval_files = [
        item["file_path"]
        for item in signals["files"]
        if item["category"] == "source_code"
        and any(
            keyword in item["file_name"].casefold()
            for keyword in {
                "rag_service",
                "hybrid_search",
                "vector_store",
                "retriever"
            }
        )
    ]

    if not llm_tools or not vector_tools:

        return None

    if not retrieval_directories and not retrieval_files:

        return None

    evidence = [
        create_evidence(
            "technology",
            llm_tools,
            30,
            "Language model technologies detected"
        ),

        create_evidence(
            "technology",
            vector_tools,
            30,
            "Vector search technologies detected"
        )
    ]

    if retrieval_directories:

        evidence.append(
            create_evidence(
                "directory",
                retrieval_directories,
                20,
                "Retrieval component directories"
            )
        )

    if retrieval_files:

        evidence.append(
            create_evidence(
                "file",
                retrieval_files,
                20,
                "Retrieval-related source modules"
            )
        )

    return create_pattern(
        "RAG Application",
        evidence,
        100
    )


# ==========================================
# Frontend Application
# ==========================================

def detect_frontend_application(
    signals: dict
) -> dict | None:

    frameworks = match_technologies(
        signals,
        FRONTEND_FRAMEWORKS
    )

    if not frameworks:

        return None

    directories = match_directories(
        signals,
        {
            "components",
            "pages",
            "views",
            "layouts"
        }
    )

    evidence = [
        create_evidence(
            "technology",
            frameworks,
            60,
            "Frontend framework detected"
        )
    ]

    if directories:

        evidence.append(
            create_evidence(
                "directory",
                directories,
                40,
                "User interface component directories"
            )
        )

    return create_pattern(
        "Frontend Application",
        evidence,
        100
    )


# ==========================================
# CLI Application
# ==========================================

def detect_cli_application(
    signals: dict
) -> dict | None:

    cli_tools = match_technologies(
        signals,
        CLI_TOOLS
    )

    cli_files = [
        item["file_path"]
        for item in signals["files"]
        if item["file_name"].casefold() in {
            "cli.py",
            "cli.js",
            "cli.ts",
            "commands.py"
        }
    ]

    if not cli_files:

        return None

    evidence = [
        create_evidence(
            "file",
            cli_files,
            50,
            "CLI-related source filenames"
        )
    ]

    if cli_tools:

        evidence.append(
            create_evidence(
                "technology",
                cli_tools,
                50,
                "Command-line libraries detected"
            )
        )

    return create_pattern(
        "CLI Application",
        evidence,
        100
    )


# ==========================================
# Unified Architecture Pattern Detection
# ==========================================

def detect_architecture_patterns(
    structure_profile: dict,
    technology_profile: dict
) -> dict:

    signals = extract_repository_signals(
        structure_profile,
        technology_profile
    )

    detectors = [
        detect_layered_architecture,
        detect_mvc_architecture,
        detect_full_stack_application,
        detect_api_backend,
        detect_microservices_style,
        detect_notebook_project,
        detect_data_science_project,
        detect_machine_learning_project,
        detect_rag_application,
        detect_frontend_application,
        detect_cli_application
    ]

    patterns = []

    for detector in detectors:

        pattern = detector(signals)

        if pattern is not None:

            patterns.append(pattern)

    patterns.sort(
        key=lambda item: (
            -item["match_score"],
            -item["evidence_count"],
            item["name"]
        )
    )

    primary_pattern = (
        patterns[0]["name"]
        if patterns else None
    )

    warnings = []

    if not patterns:

        warnings.append(
            "Insufficient evidence to identify "
            "a supported architecture pattern."
        )

    if technology_profile.get("status") == "partial":

        warnings.append(
            "Technology profile contains "
            "incomplete analysis."
        )

    return {
        "primary_architecture": primary_pattern,

        "total_patterns_detected": len(patterns),

        "secondary_architectures": [
            pattern["name"]
            for pattern in patterns[1:]
        ],

        "architecture_patterns": patterns,

        "warnings": warnings,

        "limitations": [
            "Architecture patterns are inferred "
            "from static repository evidence.",

            "Match scores are rule-based indicators, "
            "not statistical probabilities.",

            "Multiple architecture patterns "
            "may coexist.",

            "Runtime architecture and deployment "
            "topology are not verified."
        ]
    }
