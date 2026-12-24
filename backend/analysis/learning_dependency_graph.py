
from collections import Counter

import networkx as nx


# ==========================================
# Supported Dependency Relationships
# ==========================================

SUPPORTED_RELATIONSHIPS = {
    "imports",
    "calls"
}


# ==========================================
# Build Learning Dependency Graph
# ==========================================

def build_learning_dependency_graph(
    architecture_profile: dict,
    important_file_profile: dict
) -> nx.DiGraph:

    architecture_id = architecture_profile.get(
        "repository_id"
    )

    important_file_id = important_file_profile.get(
        "repository_id"
    )

    if architecture_id != important_file_id:

        raise ValueError(
            "Architecture and important file "
            "profiles belong to different repositories."
        )

    graph = nx.DiGraph()

    recommendations = important_file_profile.get(
        "recommendations", []
    )

    # ======================================
    # Add Recommended Files as Graph Nodes
    # ======================================

    for file in recommendations:

        file_path = file["file_path"]

        graph.add_node(
            file_path,

            file_name=file["file_name"],

            category=file["category"],

            layer_id=file["layer_id"],

            priority=file["priority"],

            priority_level=file["priority_level"],

            importance_score=file["importance_score"],

            recommendation_order=file[
                "recommendation_order"
            ],

            estimated_review_minutes=file[
                "estimated_review_minutes"
            ],

            learning_objectives=list(
                file.get("learning_objectives", [])
            )
        )

    # ======================================
    # Retrieve Architecture Relationships
    # ======================================

    relationship_profile = architecture_profile.get(
        "component_relationships", {}
    )

    relationships = relationship_profile.get(
        "module_relationships", []
    )

    skipped_relationships = 0

    internal_relationships = 0

    # ======================================
    # Reverse Dependency Direction
    # ======================================

    for relationship in relationships:

        source_file = relationship.get(
            "source_file"
        )

        target_file = relationship.get(
            "target_file"
        )

        relationship_types = set(
            relationship.get(
                "relationship_types", []
            )
        ).intersection(
            SUPPORTED_RELATIONSHIPS
        )

        if not relationship_types:

            skipped_relationships += 1

            continue

        if (
            source_file not in graph
            or target_file not in graph
        ):

            skipped_relationships += 1

            continue

        if source_file == target_file:

            internal_relationships += 1

            continue

        # Original:
        # source_file depends on target_file.
        #
        # Learning direction:
        # target_file should be learned
        # before source_file.

        prerequisite = target_file

        dependent = source_file

        evidence_count = relationship.get(
            "evidence_count", 1
        )

        # Merge repeated relationships.

        if graph.has_edge(
            prerequisite,
            dependent
        ):

            existing = graph[
                prerequisite
            ][dependent]

            existing["relationship_types"] = sorted(
                set(
                    existing["relationship_types"]
                ).union(
                    relationship_types
                )
            )

            existing["evidence_count"] += (
                evidence_count
            )

        else:

            graph.add_edge(
                prerequisite,
                dependent,

                relationship_types=sorted(
                    relationship_types
                ),

                evidence_count=evidence_count,

                relationship="learn_before"
            )

    # ======================================
    # Store Graph Metadata
    # ======================================

    graph.graph["repository_id"] = architecture_id

    graph.graph["dependency_graph_available"] = (
        relationship_profile.get(
            "summary", {}
        ).get(
            "dependency_graph_available",
            False
        )
    )

    graph.graph["skipped_relationships"] = (
        skipped_relationships
    )

    graph.graph["internal_relationships_excluded"] = (
        internal_relationships
    )

    graph.graph["source_relationship_count"] = len(
        relationships
    )

    graph.graph["architecture_generated_at"] = (
        architecture_profile.get("generated_at")
    )

    graph.graph["important_file_architecture_generated_at"] = (
        important_file_profile.get(
            "architecture_profile_generated_at"
        )
    )

    return graph


# ==========================================
# Classify Learning Node Types
# ==========================================

def classify_learning_node(
    graph: nx.DiGraph,
    file_path: str
) -> str:

    prerequisites = graph.in_degree(
        file_path
    )

    dependents = graph.out_degree(
        file_path
    )

    if prerequisites == 0 and dependents == 0:

        return "independent"

    if prerequisites == 0 and dependents > 0:

        return "foundational"

    if prerequisites > 0 and dependents == 0:

        return "dependent"

    return "intermediate"


# ==========================================
# Analyze Individual Learning Nodes
# ==========================================

def analyze_learning_nodes(
    graph: nx.DiGraph
) -> list[dict]:

    nodes = []

    for file_path, attributes in graph.nodes(
        data=True
    ):

        prerequisites = sorted(
            graph.predecessors(file_path)
        )

        dependents = sorted(
            graph.successors(file_path)
        )

        node_type = classify_learning_node(
            graph,
            file_path
        )

        nodes.append({

            "file_path": file_path,

            **attributes,

            "learning_node_type": node_type,

            "total_prerequisites": len(
                prerequisites
            ),

            "total_dependents": len(
                dependents
            ),

            "prerequisites": prerequisites,

            "dependent_files": dependents
        })

    nodes.sort(
        key=lambda node: (
            node["priority_level"],
            -node["importance_score"],
            node["file_path"]
        )
    )

    return nodes


# ==========================================
# Serialize Learning Relationships
# ==========================================

def serialize_learning_relationships(
    graph: nx.DiGraph
) -> list[dict]:

    relationships = []

    for source, target, attributes in graph.edges(
        data=True
    ):

        relationships.append({

            "prerequisite_file": source,

            "dependent_file": target,

            "relationship": "learn_before",

            "relationship_types": attributes[
                "relationship_types"
            ],

            "evidence_count": attributes[
                "evidence_count"
            ]
        })

    relationships.sort(
        key=lambda item: (
            item["prerequisite_file"],
            item["dependent_file"]
        )
    )

    return relationships


# ==========================================
# Analyze Complete Learning Graph
# ==========================================

def analyze_learning_dependency_graph(
    graph: nx.DiGraph
) -> dict:

    nodes = analyze_learning_nodes(graph)

    relationships = (
        serialize_learning_relationships(graph)
    )

    node_type_counts = Counter(
        node["learning_node_type"]
        for node in nodes
    )

    node_type_distribution = {
        node_type: node_type_counts.get(
            node_type, 0
        )
        for node_type in [
            "foundational",
            "intermediate",
            "dependent",
            "independent"
        ]
    }

    foundational_files = [
        node["file_path"]
        for node in nodes
        if node["learning_node_type"]
        == "foundational"
    ]

    independent_files = [
        node["file_path"]
        for node in nodes
        if node["learning_node_type"]
        == "independent"
    ]

    starting_candidates = [
        node["file_path"]
        for node in nodes
        if node["total_prerequisites"] == 0
    ]

    is_acyclic = nx.is_directed_acyclic_graph(
        graph
    )

    dependency_graph_available = graph.graph.get(
        "dependency_graph_available",
        False
    )

    # ======================================
    # Generate Warnings
    # ======================================

    warnings = []

    if not dependency_graph_available:

        warnings.append(
            "Source dependency graph is unavailable. "
            "Learning prerequisites may be incomplete."
        )

    if graph.number_of_edges() == 0:

        warnings.append(
            "No cross-file learning prerequisites "
            "were detected."
        )

    if not is_acyclic:

        warnings.append(
            "Circular dependencies were detected. "
            "Cycle handling is required before "
            "topological sorting."
        )

    if graph.number_of_nodes() == 0:

        warnings.append(
            "No eligible files are available "
            "for learning graph construction."
        )

    architecture_timestamp = graph.graph.get(
        "architecture_generated_at"
    )

    important_file_timestamp = graph.graph.get(
        "important_file_architecture_generated_at"
    )

    if (
        not architecture_timestamp
        or not important_file_timestamp
        or architecture_timestamp
        != important_file_timestamp
    ):

        warnings.append(
            "Architecture profile consistency "
            "could not be verified."
        )

    if graph.graph.get(
        "skipped_relationships", 0
    ) > 0:

        warnings.append(
            "Some architecture relationships "
            "were excluded from the learning graph."
        )

    # ======================================
    # Return Learning Graph Profile
    # ======================================

    return {

        "repository_id": graph.graph.get(
            "repository_id"
        ),

        "summary": {

            "total_learning_files": (
                graph.number_of_nodes()
            ),

            "total_learning_relationships": (
                graph.number_of_edges()
            ),

            "total_foundational_files": len(
                foundational_files
            ),

            "total_independent_files": len(
                independent_files
            ),

            "total_starting_candidates": len(
                starting_candidates
            ),

            "is_directed_acyclic_graph": (
                is_acyclic
            ),

            "has_circular_dependencies": (
                not is_acyclic
            ),

            "dependency_graph_available": (
                dependency_graph_available
            ),

            "skipped_relationships": graph.graph.get(
                "skipped_relationships", 0
            ),

            "internal_relationships_excluded": (
                graph.graph.get(
                    "internal_relationships_excluded",
                    0
                )
            )
        },

        "node_type_distribution": (
            node_type_distribution
        ),

        "learning_nodes": nodes,

        "learning_relationships": relationships,

        "foundational_files": foundational_files,

        "independent_files": independent_files,

        "starting_candidates": starting_candidates,

        "warnings": warnings,

        "limitations": [

            "Learning prerequisites are inferred "
            "from static dependency evidence.",

            "Independent files have no detected "
            "relationships in the current graph.",

            "Missing dependency evidence does not "
            "prove that files are independent.",

            "Dependency relationships do not "
            "always represent conceptual prerequisites.",

            "Circular dependencies are detected "
            "but not resolved at this stage.",

            "Developer-specific learning priorities "
            "are not applied at this stage."
        ]
    }
