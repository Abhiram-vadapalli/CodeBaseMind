
from collections import Counter

import networkx as nx


SUPPORTED_RELATIONSHIPS = {
    "imports",
    "calls"
}


# ==========================================
# Resolve Graph Node To Repository File
# ==========================================

def resolve_node_file(
    node_id: str,
    known_files: set[str]
) -> str | None:

    if not isinstance(node_id, str):
        return None

    normalized = node_id.replace("\\", "/")

    # Direct file node

    if normalized in known_files:
        return normalized

    # Function or class node
    # Example: backend/main.py::start_app

    if "::" in normalized:

        file_path = normalized.split("::", 1)[0]

        if file_path in known_files:
            return file_path

    return None


# ==========================================
# Build Module-Level Dependency Graph
# ==========================================

def build_module_graph(
    structure_profile: dict,
    dependency_profile: dict
) -> tuple:

    supported_categories = {
        "source_code",
        "notebook"
    }

    known_files = {
        record["file_path"]
        for record in structure_profile.get(
            "files", []
        )
        if record["category"]
        in supported_categories
    }

    graph = nx.DiGraph()

    graph.add_nodes_from(
        sorted(known_files)
    )

    skipped_relationships = 0

    internal_relationships = 0

    for edge in dependency_profile.get(
        "edges", []
    ):

        relationship = edge.get(
            "relationship",
            edge.get("type", "")
        )

        if relationship not in (
            SUPPORTED_RELATIONSHIPS
        ):

            skipped_relationships += 1
            continue

        source = resolve_node_file(
            edge.get("source"),
            known_files
        )

        target = resolve_node_file(
            edge.get("target"),
            known_files
        )

        if source is None or target is None:

            skipped_relationships += 1
            continue

        # Ignore relationships within
        # the same source file.

        if source == target:

            internal_relationships += 1
            continue

        if graph.has_edge(source, target):

            graph[source][target][
                "relationship_types"
            ].add(relationship)

            graph[source][target][
                "evidence_count"
            ] += 1

        else:

            graph.add_edge(
                source,
                target,
                relationship_types={
                    relationship
                },
                evidence_count=1
            )

    return (
        graph,
        skipped_relationships,
        internal_relationships
    )


# ==========================================
# Analyze Individual Module Dependencies
# ==========================================

def analyze_module_dependencies(
    graph: nx.DiGraph,
    file_layer_mapping: dict
) -> list[dict]:

    modules = []

    for file_path in graph.nodes:

        incoming = sorted(
            graph.predecessors(file_path)
        )

        outgoing = sorted(
            graph.successors(file_path)
        )

        incoming_count = len(incoming)

        outgoing_count = len(outgoing)

        connectivity_score = (
            incoming_count + outgoing_count
        )

        if incoming_count == 0 and outgoing_count == 0:

            module_type = "isolated"

        elif incoming_count > 0 and outgoing_count == 0:

            module_type = "foundational_candidate"

        elif incoming_count == 0 and outgoing_count > 0:

            module_type = "consumer_candidate"

        else:

            module_type = "interconnected"

        modules.append({
            "file_path": file_path,

            "layer_id": file_layer_mapping.get(
                file_path,
                "unclassified"
            ),

            "incoming_dependency_count": (
                incoming_count
            ),

            "outgoing_dependency_count": (
                outgoing_count
            ),

            "connectivity_score": (
                connectivity_score
            ),

            "module_type": module_type,

            "dependent_modules": incoming,

            "dependencies": outgoing
        })

    return sorted(
        modules,
        key=lambda item: (
            -item["connectivity_score"],
            -item["incoming_dependency_count"],
            item["file_path"]
        )
    )


# ==========================================
# Analyze Application Layer Relationships
# ==========================================

def analyze_layer_relationships(
    graph: nx.DiGraph,
    file_layer_mapping: dict
) -> list[dict]:

    relationships = {}

    for source, target, attributes in graph.edges(
        data=True
    ):

        source_layer = file_layer_mapping.get(
            source,
            "unclassified"
        )

        target_layer = file_layer_mapping.get(
            target,
            "unclassified"
        )

        # Only cross-layer relationships

        if source_layer == target_layer:
            continue

        key = (
            source_layer,
            target_layer
        )

        if key not in relationships:

            relationships[key] = {
                "source_layer": source_layer,
                "target_layer": target_layer,
                "module_relationship_count": 0,
                "evidence_count": 0,
                "relationship_types": set(),
                "supporting_modules": []
            }

        record = relationships[key]

        record["module_relationship_count"] += 1

        record["evidence_count"] += (
            attributes["evidence_count"]
        )

        record["relationship_types"].update(
            attributes["relationship_types"]
        )

        record["supporting_modules"].append({
            "source_file": source,
            "target_file": target
        })

    results = []

    for record in relationships.values():

        record["relationship_types"] = sorted(
            record["relationship_types"]
        )

        record["supporting_modules"].sort(
            key=lambda item: (
                item["source_file"],
                item["target_file"]
            )
        )

        results.append(record)

    return sorted(
        results,
        key=lambda item: (
            -item["module_relationship_count"],
            item["source_layer"],
            item["target_layer"]
        )
    )


# ==========================================
# Detect Circular Dependency Groups
# ==========================================

def detect_circular_dependencies(
    graph: nx.DiGraph
) -> list[dict]:

    circular_groups = []

    components = (
        nx.strongly_connected_components(
            graph
        )
    )

    for component in components:

        if len(component) <= 1:
            continue

        modules = sorted(component)

        circular_groups.append({
            "total_modules": len(modules),
            "modules": modules
        })

    circular_groups.sort(
        key=lambda item: (
            -item["total_modules"],
            item["modules"]
        )
    )

    return circular_groups


# ==========================================
# Serialize Module Relationships
# ==========================================

def serialize_module_relationships(
    graph: nx.DiGraph
) -> list[dict]:

    relationships = []

    for source, target, attributes in graph.edges(
        data=True
    ):

        relationships.append({
            "source_file": source,
            "target_file": target,

            "relationship_types": sorted(
                attributes["relationship_types"]
            ),

            "evidence_count": (
                attributes["evidence_count"]
            )
        })

    return sorted(
        relationships,
        key=lambda item: (
            item["source_file"],
            item["target_file"]
        )
    )


# ==========================================
# Unified Component Relationship Analysis
# ==========================================

def analyze_component_relationships(
    structure_profile: dict,
    layer_profile: dict,
    dependency_profile: dict | None = None
) -> dict:

    graph_available = (
        dependency_profile is not None
    )

    dependency_profile = (
        dependency_profile or {}
    )

    file_layer_mapping = layer_profile.get(
        "file_layer_mapping", {}
    )

    (
        graph,
        skipped_relationships,
        internal_relationships
    ) = build_module_graph(
        structure_profile,
        dependency_profile
    )

    modules = analyze_module_dependencies(
        graph,
        file_layer_mapping
    )

    layer_relationships = (
        analyze_layer_relationships(
            graph,
            file_layer_mapping
        )
    )

    circular_dependencies = (
        detect_circular_dependencies(
            graph
        )
    )

    module_relationships = (
        serialize_module_relationships(
            graph
        )
    )

    module_type_distribution = Counter(
        module["module_type"]
        for module in modules
    )

    connected_modules = [
        module
        for module in modules
        if module["connectivity_score"] > 0
    ]

    foundational_modules = sorted(
        [
            module
            for module in modules
            if module["module_type"]
            == "foundational_candidate"
        ],
        key=lambda item: (
            -item["incoming_dependency_count"],
            item["file_path"]
        )
    )

    isolated_modules = [
        module["file_path"]
        for module in modules
        if module["module_type"] == "isolated"
    ]

    warnings = []

    if not graph_available:

        warnings.append(
            "Repository dependency graph is unavailable."
        )

    if graph.number_of_edges() == 0:

        warnings.append(
            "No supported cross-file dependency "
            "relationships were detected."
        )

    if circular_dependencies:

        warnings.append(
            "Potential circular dependency "
            "groups were detected."
        )

    return {
        "summary": {
            "dependency_graph_available": (
                graph_available
            ),

            "total_modules": (
                graph.number_of_nodes()
            ),

            "total_module_relationships": (
                graph.number_of_edges()
            ),

            "total_layer_relationships": len(
                layer_relationships
            ),

            "total_connected_modules": len(
                connected_modules
            ),

            "total_isolated_modules": len(
                isolated_modules
            ),

            "total_foundational_candidates": len(
                foundational_modules
            ),

            "total_circular_dependency_groups": len(
                circular_dependencies
            ),

            "skipped_relationships": (
                skipped_relationships
            ),

            "internal_relationships_excluded": (
                internal_relationships
            )
        },

        "module_type_distribution": dict(
            sorted(
                module_type_distribution.items()
            )
        ),

        "modules": modules,

        "module_relationships": (
            module_relationships
        ),

        "layer_relationships": (
            layer_relationships
        ),

        "most_connected_modules": (
            connected_modules[:10]
        ),

        "foundational_modules": (
            foundational_modules
        ),

        "isolated_modules": isolated_modules,

        "circular_dependencies": (
            circular_dependencies
        ),

        "warnings": warnings,

        "limitations": [
            "Relationships depend on the available "
            "static dependency graph.",

            "Missing dependencies do not prove "
            "that a module is independent.",

            "Connectivity scores are structural "
            "metrics, not measures of importance.",

            "Foundational modules are candidates "
            "based on detected dependency direction.",

            "Circular dependency groups do not "
            "necessarily cause runtime failures.",

            "Runtime communication and dynamic "
            "dependencies are not verified."
        ]
    }
