
import json
import re
import tomllib

from pathlib import Path

import yaml

from packaging.requirements import (
    Requirement,
    InvalidRequirement
)

from backend.analysis.technology_registry import (
    identify_technology,
    normalize_package_name
)


MAX_DEPENDENCY_FILE_SIZE = 2 * 1024 * 1024


# ==========================================
# Create Dependency Record
# ==========================================

def create_dependency_record(
    package_name: str,
    version: str | None,
    ecosystem: str,
    dependency_type: str
) -> dict:

    technology = identify_technology(package_name)

    return {
        "package_name": package_name,
        "normalized_name": normalize_package_name(
            package_name
        ),
        "version": version,
        "ecosystem": ecosystem,
        "dependency_type": dependency_type,
        "recognized": technology is not None,
        "technology_name": (
            technology["name"]
            if technology else None
        ),
        "category": (
            technology["category"]
            if technology else None
        )
    }


# ==========================================
# Parse Python Requirement
# ==========================================

def parse_python_requirement(
    requirement_text: str,
    dependency_type: str = "runtime"
) -> dict | None:

    requirement_text = requirement_text.strip()

    if not requirement_text:
        return None

    if requirement_text.startswith(("#", "-")):
        return None

    # Remove inline comments and pip hash options

    requirement_text = re.split(
        r"\s+#|\s+--hash=",
        requirement_text,
        maxsplit=1
    )[0].strip()

    try:

        requirement = Requirement(requirement_text)

    except InvalidRequirement:

        return None

    return create_dependency_record(
        package_name=requirement.name,
        version=str(requirement.specifier) or None,
        ecosystem="python",
        dependency_type=dependency_type
    )


# ==========================================
# Parse requirements.txt
# ==========================================

def parse_requirements(
    content: str,
    dependency_type: str = "runtime"
) -> list[dict]:

    dependencies = []

    # Join continued requirement lines

    content = re.sub(
        r"\\\r?\n",
        " ",
        content
    )

    for line in content.splitlines():

        dependency = parse_python_requirement(
            line,
            dependency_type
        )

        if dependency:

            dependencies.append(dependency)

    return dependencies


# ==========================================
# Parse package.json
# ==========================================

def parse_package_json(
    content: str
) -> list[dict]:

    data = json.loads(content)

    if not isinstance(data, dict):

        raise ValueError(
            "package.json must contain an object."
        )

    dependencies = []

    dependency_sections = {
        "dependencies": "runtime",
        "devDependencies": "development",
        "peerDependencies": "peer",
        "optionalDependencies": "optional"
    }

    for section, dependency_type in (
        dependency_sections.items()
    ):

        packages = data.get(section, {})

        if not isinstance(packages, dict):
            continue

        for package_name, version in packages.items():

            if not isinstance(version, str):
                continue

            # Do not retain URLs or possible credentials

            safe_version = (
                version
                if re.fullmatch(
                    r"[a-zA-Z0-9.*^~<>=|+\- ]{1,200}",
                    version
                )
                else None
            )

            dependencies.append(
                create_dependency_record(
                    package_name=package_name,
                    version=safe_version,
                    ecosystem="javascript",
                    dependency_type=dependency_type
                )
            )

    return dependencies


# ==========================================
# Parse TOML Package Mapping
# ==========================================

def parse_toml_package_mapping(
    packages: dict,
    dependency_type: str
) -> list[dict]:

    dependencies = []

    if not isinstance(packages, dict):
        return dependencies

    for package_name, specification in packages.items():

        if package_name.casefold() == "python":
            continue

        version = None

        if isinstance(specification, str):

            version = specification

        elif isinstance(specification, dict):

            version = specification.get("version")

        if not isinstance(version, str):

            version = None

        elif not re.fullmatch(
            r"[a-zA-Z0-9.*^~<>=!|+,\- ]{1,200}",
            version
        ):

            version = None

        dependencies.append(
            create_dependency_record(
                package_name=package_name,
                version=version,
                ecosystem="python",
                dependency_type=dependency_type
            )
        )

    return dependencies


# ==========================================
# Parse pyproject.toml
# ==========================================

def parse_pyproject(
    content: str
) -> list[dict]:

    data = tomllib.loads(content)

    dependencies = []

    project = data.get("project", {})

    # Standard Python project dependencies

    for requirement in project.get(
        "dependencies", []
    ):

        if not isinstance(requirement, str):
            continue

        dependency = parse_python_requirement(
            requirement
        )

        if dependency:

            dependencies.append(dependency)

    # Optional dependencies

    optional_groups = project.get(
        "optional-dependencies", {}
    )

    for group_name, requirements in (
        optional_groups.items()
    ):

        if not isinstance(requirements, list):
            continue

        for requirement in requirements:

            if not isinstance(requirement, str):
                continue

            dependency = parse_python_requirement(
                requirement,
                dependency_type="optional"
            )

            if dependency:

                dependencies.append(dependency)

    # Poetry dependencies

    poetry = data.get(
        "tool", {}
    ).get(
        "poetry", {}
    )

    dependencies.extend(
        parse_toml_package_mapping(
            poetry.get("dependencies", {}),
            "runtime"
        )
    )

    dependencies.extend(
        parse_toml_package_mapping(
            poetry.get("dev-dependencies", {}),
            "development"
        )
    )

    # Modern Poetry dependency groups

    groups = poetry.get("group", {})

    for group_name, group in groups.items():

        if not isinstance(group, dict):
            continue

        dependencies.extend(
            parse_toml_package_mapping(
                group.get("dependencies", {}),
                "development"
                if group_name == "dev"
                else "optional"
            )
        )

    return dependencies


# ==========================================
# Parse Pipfile
# ==========================================

def parse_pipfile(
    content: str
) -> list[dict]:

    data = tomllib.loads(content)

    dependencies = []

    dependencies.extend(
        parse_toml_package_mapping(
            data.get("packages", {}),
            "runtime"
        )
    )

    dependencies.extend(
        parse_toml_package_mapping(
            data.get("dev-packages", {}),
            "development"
        )
    )

    return dependencies


# ==========================================
# Parse Conda Environment
# ==========================================

def parse_conda_environment(
    content: str
) -> list[dict]:

    # BaseLoader avoids constructing arbitrary objects

    data = yaml.load(
        content,
        Loader=yaml.BaseLoader
    )

    if not isinstance(data, dict):
        return []

    dependencies = []

    entries = data.get("dependencies", [])

    if not isinstance(entries, list):
        return []

    for entry in entries:

        if isinstance(entry, str):

            # Remove optional Conda channel prefix

            entry = entry.split("::")[-1].strip()

            match = re.fullmatch(
                r"([a-zA-Z0-9_.-]+)"
                r"([=<>!~].*)?",
                entry
            )

            if not match:
                continue

            package_name = match.group(1)
            version = match.group(2)

            if package_name.casefold() in {
                "python", "pip"
            }:

                continue

            if version and not re.fullmatch(
                r"[a-zA-Z0-9.*<>=!~+,\- ]{1,200}",
                version
            ):

                version = None

            dependencies.append(
                create_dependency_record(
                    package_name=package_name,
                    version=version,
                    ecosystem="conda",
                    dependency_type="runtime"
                )
            )

        elif isinstance(entry, dict):

            pip_packages = entry.get("pip", [])

            if not isinstance(pip_packages, list):
                continue

            for requirement in pip_packages:

                if not isinstance(requirement, str):
                    continue

                dependency = parse_python_requirement(
                    requirement
                )

                if dependency:

                    dependencies.append(dependency)

    return dependencies


# ==========================================
# Identify Supported Dependency File
# ==========================================

def is_dependency_file(
    file_path: Path
) -> bool:

    filename = Path(file_path).name.lower()

    if filename in {
        "package.json",
        "pyproject.toml",
        "pipfile",
        "environment.yml",
        "environment.yaml"
    }:

        return True

    return bool(
        re.fullmatch(
            r"requirements(?:[-_.][a-z0-9_-]+)?\.txt",
            filename
        )
    )


# ==========================================
# Analyze Individual Dependency File
# ==========================================

def analyze_dependency_file(
    file_path: Path
) -> list[dict]:

    file_path = Path(file_path)

    if not is_dependency_file(file_path):
        return []

    if file_path.stat().st_size > (
        MAX_DEPENDENCY_FILE_SIZE
    ):

        raise ValueError(
            "Dependency file exceeds size limit."
        )

    content = file_path.read_text(
        encoding="utf-8-sig"
    )

    filename = file_path.name.lower()

    if filename == "package.json":

        return parse_package_json(content)

    if filename == "pyproject.toml":

        return parse_pyproject(content)

    if filename == "pipfile":

        return parse_pipfile(content)

    if filename in {
        "environment.yml",
        "environment.yaml"
    }:

        return parse_conda_environment(content)

    dependency_type = (
        "development"
        if "dev" in filename or "test" in filename
        else "runtime"
    )

    return parse_requirements(
        content,
        dependency_type
    )


# ==========================================
# Analyze Repository Dependencies
# ==========================================

def analyze_repository_dependencies(
    repository_path: Path,
    file_paths: list[str]
) -> dict:

    repository_path = Path(
        repository_path
    ).resolve()

    if not repository_path.is_dir():

        raise FileNotFoundError(
            "Repository directory not found."
        )

    dependencies = []
    analyzed_files = []
    failed_files = []

    seen = set()

    for relative_path in file_paths:

        if not is_dependency_file(
            Path(relative_path)
        ):

            continue

        try:

            candidate = (
                repository_path / relative_path
            )

            file_path = candidate.resolve()

            if not file_path.is_relative_to(
                repository_path
            ):

                continue

            if candidate.is_symlink():
                continue

            if not file_path.is_file():
                continue

            if file_path in seen:
                continue

            seen.add(file_path)

            source_file = file_path.relative_to(
                repository_path
            ).as_posix()

            records = analyze_dependency_file(
                file_path
            )

            for record in records:

                record["source_file"] = source_file

                dependencies.append(record)

            analyzed_files.append(source_file)

        except (
            OSError,
            ValueError,
            TypeError,
            AttributeError,
            RuntimeError,
            yaml.YAMLError
        ) as error:

            failed_files.append({
                "file_path": str(relative_path),
                "error_type": type(error).__name__
            })

    recognized = [
        item for item in dependencies
        if item["recognized"]
    ]

    unrecognized = [
        item for item in dependencies
        if not item["recognized"]
    ]

    unique_technologies = sorted({
        item["technology_name"]
        for item in recognized
    })

    return {
        "total_dependency_files": len(
            analyzed_files
        ),
        "total_dependencies": len(dependencies),
        "total_recognized_dependencies": len(
            recognized
        ),
        "total_unrecognized_dependencies": len(
            unrecognized
        ),
        "total_unique_technologies": len(
            unique_technologies
        ),
        "unique_technologies": unique_technologies,
        "analyzed_files": analyzed_files,
        "failed_files": failed_files,
        "dependencies": dependencies
    }
