
from pathlib import PurePosixPath
from collections import Counter


# ==========================================
# Application Layer Registry
# ==========================================

LAYER_REGISTRY = {

    "presentation": {
        "name": "Presentation Layer",
        "responsibility": (
            "User interfaces, pages and "
            "visual components."
        ),
        "directories": {
            "frontend", "client", "components",
            "pages", "views", "templates",
            "layouts", "ui"
        }
    },

    "api": {
        "name": "API Layer",
        "responsibility": (
            "Request handling, routing "
            "and API endpoints."
        ),
        "directories": {
            "api", "routes", "routers",
            "controllers", "endpoints"
        }
    },

    "service": {
        "name": "Service Layer",
        "responsibility": (
            "Business logic and application "
            "workflow orchestration."
        ),
        "directories": {
            "services", "service", "business",
            "use_cases", "usecases"
        }
    },

    "database": {
        "name": "Database Layer",
        "responsibility": (
            "Database connectivity, persistence "
            "and data access."
        ),
        "directories": {
            "database", "db", "repositories",
            "repository", "dao", "migrations"
        }
    },

    "model": {
        "name": "Domain Model Layer",
        "responsibility": (
            "Application entities and "
            "domain model definitions."
        ),
        "directories": {
            "models", "entities", "domain"
        }
    },

    "ingestion": {
        "name": "Ingestion Layer",
        "responsibility": (
            "Loading, parsing and preparing "
            "input data or repository files."
        ),
        "directories": {
            "ingestion", "loaders", "parsers",
            "preprocessing", "etl"
        }
    },

    "retrieval": {
        "name": "Retrieval Layer",
        "responsibility": (
            "Search, embeddings and "
            "information retrieval."
        ),
        "directories": {
            "retrieval", "retrievers",
            "search", "embeddings"
        }
    },

    "generation": {
        "name": "Generation Layer",
        "responsibility": (
            "Language model integration "
            "and generated responses."
        ),
        "directories": {
            "generation", "prompts", "llm",
            "generators"
        }
    },

    "analysis": {
        "name": "Analysis Layer",
        "responsibility": (
            "Code analysis, dependency analysis "
            "and analytical processing."
        ),
        "directories": {
            "analysis", "analyzers", "analytics"
        }
    },

    "validation": {
        "name": "Validation Layer",
        "responsibility": (
            "Input schemas, data contracts "
            "and validation rules."
        ),
        "directories": {
            "schemas", "validators",
            "validation", "dto"
        }
    },

    "testing": {
        "name": "Testing Layer",
        "responsibility": (
            "Unit, integration and "
            "application validation tests."
        ),
        "directories": {
            "tests", "test", "__tests__"
        }
    },

    "configuration": {
        "name": "Configuration Layer",
        "responsibility": (
            "Application settings and "
            "dependency configuration."
        ),
        "directories": {
            "config", "configuration", "settings"
        }
    },

    "infrastructure": {
        "name": "Infrastructure Layer",
        "responsibility": (
            "Deployment, containerization "
            "and CI/CD configuration."
        ),
        "directories": {
            "infrastructure", "terraform",
            "deployment", "deploy", "k8s"
        }
    },

    "data": {
        "name": "Data Layer",
        "responsibility": (
            "Datasets and stored data artifacts."
        ),
        "directories": {
            "data", "datasets", "storage"
        }
    },

    "notebook": {
        "name": "Notebook Layer",
        "responsibility": (
            "Interactive experimentation "
            "and exploratory analysis."
        ),
        "directories": {
            "notebooks", "experiments"
        }
    },

    "documentation": {
        "name": "Documentation Layer",
        "responsibility": (
            "Project documentation and "
            "developer guidance."
        ),
        "directories": {
            "docs", "documentation"
        }
    },

    "utility": {
        "name": "Utility Layer",
        "responsibility": (
            "Reusable helper functions "
            "and shared utilities."
        ),
        "directories": {
            "utils", "utilities",
            "helpers", "common", "shared"
        }
    },

    "machine_learning": {
        "name": "Machine Learning Layer",
        "responsibility": (
            "Model training, prediction "
            "and machine learning artifacts."
        ),
        "directories": {
            "training", "inference",
            "machine_learning", "ml"
        }
    }
}


# ==========================================
# File Category Mapping
# ==========================================

CATEGORY_LAYER_MAPPING = {
    "test": "testing",
    "notebook": "notebook",
    "data": "data",
    "documentation": "documentation",
    "infrastructure": "infrastructure",
    "dependency": "configuration",
    "configuration": "configuration",
    "asset": "presentation",
    "model_artifact": "machine_learning"
}


# ==========================================
# Filename-Based Layer Rules
# ==========================================

FILENAME_LAYER_RULES = {

    "configuration": {
        "config.py",
        "settings.py",
        "config.js",
        "config.ts",
        "settings.json"
    },

    "database": {
        "database.py",
        "db.py",
        "connection.py",
        "db_connection.py"
    },

    "model": {
        "models.py",
        "entities.py"
    },

    "validation": {
        "schemas.py",
        "validators.py"
    },

    "api": {
        "routes.py",
        "routers.py",
        "endpoints.py",
        "controllers.py"
    },

    "presentation": {
        "app.jsx",
        "app.tsx",
        "index.html"
    }
}


# ==========================================
# Detect Layer For Individual File
# ==========================================

def detect_file_layer(
    file_record: dict
) -> dict | None:

    file_path = file_record["file_path"]

    category = file_record["category"]

    path = PurePosixPath(file_path)

    filename = path.name.casefold()

    directories = [
        part.casefold()
        for part in path.parts[:-1]
    ]

    # Rule 1:
    # Explicit file category takes priority.

    if category in CATEGORY_LAYER_MAPPING:

        return {
            "layer_id": CATEGORY_LAYER_MAPPING[
                category
            ],
            "detection_method": "file_category",
            "matched_value": category
        }

    # Rule 2:
    # Recognize specific filenames.

    for layer_id, filenames in (
        FILENAME_LAYER_RULES.items()
    ):

        if filename in filenames:

            return {
                "layer_id": layer_id,
                "detection_method": "filename",
                "matched_value": filename
            }

    # Rule 3:
    # Search directories from nearest
    # parent toward repository root.

    for directory in reversed(directories):

        for layer_id, definition in (
            LAYER_REGISTRY.items()
        ):

            if directory in definition["directories"]:

                return {
                    "layer_id": layer_id,
                    "detection_method": (
                        "directory_name"
                    ),
                    "matched_value": directory
                }

    # Rule 4:
    # Recognize common source filename patterns.

    if category == "source_code":

        suffix_rules = {
            "_service.py": "service",
            "_routes.py": "api",
            "_router.py": "api",
            "_controller.py": "api",
            "_repository.py": "database",
            "_schema.py": "validation",
            "_validator.py": "validation",
            "_analyzer.py": "analysis",
            "_loader.py": "ingestion",
            "_parser.py": "ingestion",
            "_retriever.py": "retrieval"
        }

        for suffix, layer_id in (
            suffix_rules.items()
        ):

            if filename.endswith(suffix):

                return {
                    "layer_id": layer_id,
                    "detection_method": (
                        "filename_pattern"
                    ),
                    "matched_value": suffix
                }

    return None


# ==========================================
# Map Technologies To Source Files
# ==========================================

def build_file_technology_mapping(
    technology_profile: dict
) -> dict:

    file_technologies = {}

    for technology in technology_profile.get(
        "technologies", []
    ):

        name = technology["name"]

        for evidence in technology.get(
            "evidence", []
        ):

            source_file = evidence.get(
                "source_file"
            )

            if not source_file:
                continue

            file_technologies.setdefault(
                source_file,
                set()
            ).add(name)

    return file_technologies


# ==========================================
# Create Application Layer Record
# ==========================================

def create_layer_record(
    layer_id: str
) -> dict:

    definition = LAYER_REGISTRY[layer_id]

    return {
        "layer_id": layer_id,
        "name": definition["name"],
        "responsibility": (
            definition["responsibility"]
        ),
        "files": [],
        "directories": set(),
        "technologies": set(),
        "detection_methods": Counter()
    }


# ==========================================
# Identify Application Layers
# ==========================================

def identify_application_layers(
    structure_profile: dict,
    technology_profile: dict
) -> dict:

    files = structure_profile.get("files", [])

    file_technologies = (
        build_file_technology_mapping(
            technology_profile
        )
    )

    layers = {}

    unclassified_files = []

    file_layer_mapping = {}

    for file_record in files:

        file_path = file_record["file_path"]

        detection = detect_file_layer(
            file_record
        )

        if detection is None:

            unclassified_files.append({
                "file_path": file_path,
                "category": file_record["category"]
            })

            continue

        layer_id = detection["layer_id"]

        if layer_id not in layers:

            layers[layer_id] = (
                create_layer_record(layer_id)
            )

        layer = layers[layer_id]

        technologies = sorted(
            file_technologies.get(
                file_path,
                set()
            )
        )

        layer["files"].append({
            "file_path": file_path,
            "category": file_record["category"],
            "detection_method": (
                detection["detection_method"]
            ),
            "matched_value": (
                detection["matched_value"]
            ),
            "technologies": technologies
        })

        directory = file_record.get(
            "directory", ""
        )

        if directory:

            layer["directories"].add(
                directory
            )

        layer["technologies"].update(
            technologies
        )

        layer["detection_methods"][
            detection["detection_method"]
        ] += 1

        file_layer_mapping[file_path] = layer_id

    # ======================================
    # Finalize Layer Records
    # ======================================

    result_layers = []

    for layer in layers.values():

        result_layers.append({
            "layer_id": layer["layer_id"],

            "name": layer["name"],

            "responsibility": (
                layer["responsibility"]
            ),

            "total_files": len(
                layer["files"]
            ),

            "total_directories": len(
                layer["directories"]
            ),

            "total_technologies": len(
                layer["technologies"]
            ),

            "directories": sorted(
                layer["directories"]
            ),

            "technologies": sorted(
                layer["technologies"]
            ),

            "detection_methods": dict(
                sorted(
                    layer["detection_methods"].items()
                )
            ),

            "files": sorted(
                layer["files"],
                key=lambda item: item["file_path"]
            )
        })

    result_layers.sort(
        key=lambda item: (
            -item["total_files"],
            item["name"]
        )
    )

    total_files = len(files)

    classified_files = len(file_layer_mapping)

    classification_coverage = (
        round(
            classified_files / total_files * 100,
            2
        )
        if total_files
        else 0.0
    )

    warnings = []

    if not result_layers:

        warnings.append(
            "No supported application layers "
            "could be identified."
        )

    if unclassified_files:

        warnings.append(
            "Some files could not be assigned "
            "to an application layer."
        )

    if technology_profile.get("status") == "partial":

        warnings.append(
            "Technology analysis is incomplete."
        )

    return {
        "summary": {
            "total_files_analyzed": total_files,

            "total_layers_detected": len(
                result_layers
            ),

            "total_classified_files": (
                classified_files
            ),

            "total_unclassified_files": len(
                unclassified_files
            ),

            "classification_coverage": (
                classification_coverage
            )
        },

        "layer_distribution": {
            layer["name"]: layer["total_files"]
            for layer in result_layers
        },

        "application_layers": result_layers,

        "file_layer_mapping": file_layer_mapping,

        "unclassified_files": unclassified_files,

        "warnings": warnings,

        "limitations": [
            "Layer assignments are inferred "
            "from static repository evidence.",

            "Each file receives at most one "
            "primary layer assignment.",

            "Layer responsibilities are "
            "generic descriptions.",

            "Technology associations do not "
            "prove runtime usage.",

            "Layer relationships are not "
            "verified by this detector."
        ]
    }
