
import networkx as nx


# ==========================================
# Detect Strongly Connected Components
# ==========================================

def detect_strongly_connected_components(
    graph: nx.DiGraph
) -> list[list[str]]:

    components = [
        sorted(component)
        for component in
        nx.strongly_connected_components(graph)
    ]

    # Deterministic component ordering.

    components.sort(
        key=lambda component: tuple(component)
    )

    return components


# ==========================================
# Detect Circular Dependency Groups
# ==========================================

def detect_circular_dependency_groups(
    graph: nx.DiGraph
) -> list[dict]:

    components = (
        detect_strongly_connected_components(
            graph
        )
    )

    circular_groups = []

    for members in components:

        is_circular = (
            len(members) > 1
            or (
                len(members) == 1
                and graph.has_edge(
                    members[0],
                    members[0]
                )
            )
        )

        if not is_circular:
            continue

        member_set = set(members)

        internal_relationships = []

        for source in members:

            for target in graph.successors(source):

                if target not in member_set:
                    continue

                attributes = graph[source][target]

                internal_relationships.append({

                    "prerequisite_file": source,

                    "dependent_file": target,

                    "relationship_types": list(
                        attributes.get(
                            "relationship_types", []
                        )
                    ),

                    "evidence_count": attributes.get(
                        "evidence_count", 1
                    )
                })

        internal_relationships.sort(
            key=lambda item: (
                item["prerequisite_file"],
                item["dependent_file"]
            )
        )

        circular_groups.append({

            "members": members,

            "total_files": len(members),

            "total_internal_relationships": len(
                internal_relationships
            ),

            "internal_relationships": (
                internal_relationships
            ),

            "recommendation": (
                "Study these files together because "
                "their detected dependencies form "
                "a circular relationship."
            )
        })

    return circular_groups


# ==========================================
# Build Learning Group Metadata
# ==========================================

def build_learning_group_metadata(
    graph: nx.DiGraph,
    members: list[str]
) -> dict:

    ordered_members = sorted(
        members,
        key=lambda file_path: (
            graph.nodes[file_path].get(
                "priority_level", 4
            ),
            -graph.nodes[file_path].get(
                "importance_score", 0
            ),
            file_path
        )
    )

    files = [

        {
            "file_path": file_path,

            **dict(graph.nodes[file_path])
        }

        for file_path in ordered_members
    ]

    priority_level = min(
        (
            file.get("priority_level", 4)
            for file in files
        ),
        default=4
    )

    priority_mapping = {
        1: "essential",
        2: "recommended",
        3: "supporting",
        4: "optional"
    }

    importance_score = max(
        (
            file.get("importance_score", 0)
            for file in files
        ),
        default=0
    )

    average_importance_score = (
        round(
            sum(
                file.get("importance_score", 0)
                for file in files
            ) / len(files),
            2
        )
        if files
        else 0.0
    )

    estimated_review_minutes = sum(
        file.get("estimated_review_minutes", 0)
        for file in files
    )

    is_circular = (
        len(members) > 1
        or (
            len(members) == 1
            and graph.has_edge(
                members[0],
                members[0]
            )
        )
    )

    return {

        "group_type": (
            "circular_dependency_group"
            if is_circular
            else "single_file_group"
        ),

        "is_circular": is_circular,

        "members": ordered_members,

        "total_files": len(members),

        "priority": priority_mapping.get(
            priority_level, "optional"
        ),

        "priority_level": priority_level,

        "importance_score": importance_score,

        "average_importance_score": (
            average_importance_score
        ),

        "estimated_review_minutes": (
            estimated_review_minutes
        ),

        "files": files
    }


# ==========================================
# Condense Learning Dependency Graph
# ==========================================

def condense_learning_dependency_graph(
    graph: nx.DiGraph
) -> nx.DiGraph:

    components = (
        detect_strongly_connected_components(
            graph
        )
    )

    # NetworkX contracts each SCC
    # into a single graph node.

    condensed = nx.condensation(
        graph,
        scc=components
    )

    learning_graph = nx.DiGraph()

    component_mapping = {}

    file_to_group_mapping = {}

    # ======================================
    # Create Learning Groups
    # ======================================

    for component_id, attributes in sorted(
        condensed.nodes(data=True),
        key=lambda item: item[0]
    ):

        group_id = (
            f"group_{component_id + 1:04d}"
        )

        members = sorted(
            attributes["members"]
        )

        metadata = build_learning_group_metadata(
            graph,
            members
        )

        learning_graph.add_node(
            group_id,
            **metadata
        )

        component_mapping[
            component_id
        ] = group_id

        for file_path in members:

            file_to_group_mapping[
                file_path
            ] = group_id

    # ======================================
    # Preserve Cross-Group Relationships
    # ======================================

    internal_relationships_excluded = 0

    for source, target, attributes in graph.edges(
        data=True
    ):

        source_group = file_to_group_mapping[
            source
        ]

        target_group = file_to_group_mapping[
            target
        ]

        if source_group == target_group:

            internal_relationships_excluded += 1

            continue

        relationship_types = set(
            attributes.get(
                "relationship_types", []
            )
        )

        evidence_count = attributes.get(
            "evidence_count", 1
        )

        supporting_relationship = {

            "prerequisite_file": source,

            "dependent_file": target,

            "relationship_types": sorted(
                relationship_types
            ),

            "evidence_count": evidence_count
        }

        if learning_graph.has_edge(
            source_group,
            target_group
        ):

            existing = learning_graph[
                source_group
            ][target_group]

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

            existing[
                "supporting_relationships"
            ].append(
                supporting_relationship
            )

        else:

            learning_graph.add_edge(
                source_group,
                target_group,

                relationship="learn_before",

                relationship_types=sorted(
                    relationship_types
                ),

                evidence_count=evidence_count,

                supporting_relationships=[
                    supporting_relationship
                ]
            )

    # ======================================
    # Preserve Internal Cycle Evidence
    # ======================================

    circular_groups = (
        detect_circular_dependency_groups(
            graph
        )
    )

    for circular_group in circular_groups:

        group_id = file_to_group_mapping[
            circular_group["members"][0]
        ]

        learning_graph.nodes[group_id][
            "internal_relationships"
        ] = circular_group[
            "internal_relationships"
        ]

        learning_graph.nodes[group_id][
            "cycle_recommendation"
        ] = circular_group[
            "recommendation"
        ]

    # ======================================
    # Store Graph Metadata
    # ======================================

    learning_graph.graph.update(
        graph.graph
    )

    learning_graph.graph[
        "file_to_group_mapping"
    ] = file_to_group_mapping

    learning_graph.graph[
        "original_total_files"
    ] = graph.number_of_nodes()

    learning_graph.graph[
        "original_total_relationships"
    ] = graph.number_of_edges()

    learning_graph.graph[
        "internal_relationships_grouped"
    ] = internal_relationships_excluded

    learning_graph.graph[
        "total_circular_groups"
    ] = len(circular_groups)

    # Verify condensation produced a DAG.

    if not nx.is_directed_acyclic_graph(
        learning_graph
    ):

        raise RuntimeError(
            "Learning graph condensation failed "
            "to produce an acyclic graph."
        )

    return learning_graph


# ==========================================
# Analyze Condensed Learning Graph
# ==========================================

def analyze_condensed_learning_graph(
    graph: nx.DiGraph
) -> dict:

    groups = []

    for group_id, attributes in graph.nodes(
        data=True
    ):

        prerequisites = sorted(
            graph.predecessors(group_id)
        )

        dependents = sorted(
            graph.successors(group_id)
        )

        groups.append({

            "group_id": group_id,

            **dict(attributes),

            "total_prerequisite_groups": len(
                prerequisites
            ),

            "total_dependent_groups": len(
                dependents
            ),

            "prerequisite_groups": prerequisites,

            "dependent_groups": dependents
        })

    groups.sort(
        key=lambda group: (
            group["priority_level"],
            -group["importance_score"],
            group["group_id"]
        )
    )

    relationships = []

    for source, target, attributes in graph.edges(
        data=True
    ):

        relationships.append({

            "prerequisite_group": source,

            "dependent_group": target,

            **dict(attributes)
        })

    relationships.sort(
        key=lambda item: (
            item["prerequisite_group"],
            item["dependent_group"]
        )
    )

    circular_groups = [
        group
        for group in groups
        if group["is_circular"]
    ]

    single_file_groups = [
        group
        for group in groups
        if not group["is_circular"]
    ]

    starting_groups = [
        group["group_id"]
        for group in groups
        if group["total_prerequisite_groups"] == 0
    ]

    warnings = []

    if circular_groups:

        warnings.append(
            "Circularly dependent files have "
            "been grouped into shared learning units."
        )

    if not graph.graph.get(
        "dependency_graph_available", False
    ):

        warnings.append(
            "Source dependency evidence is "
            "unavailable or incomplete."
        )

    if graph.number_of_edges() == 0:

        warnings.append(
            "No cross-group learning "
            "prerequisites were detected."
        )

    if graph.number_of_nodes() == 0:

        warnings.append(
            "No learning groups are available."
        )

    return {

        "repository_id": graph.graph.get(
            "repository_id"
        ),

        "summary": {

            "original_total_files": graph.graph.get(
                "original_total_files", 0
            ),

            "original_total_relationships": (
                graph.graph.get(
                    "original_total_relationships",
                    0
                )
            ),

            "total_learning_groups": (
                graph.number_of_nodes()
            ),

            "total_group_relationships": (
                graph.number_of_edges()
            ),

            "total_single_file_groups": len(
                single_file_groups
            ),

            "total_circular_groups": len(
                circular_groups
            ),

            "total_files_in_circular_groups": sum(
                group["total_files"]
                for group in circular_groups
            ),

            "internal_relationships_grouped": (
                graph.graph.get(
                    "internal_relationships_grouped",
                    0
                )
            ),

            "total_starting_groups": len(
                starting_groups
            ),

            "is_directed_acyclic_graph": (
                nx.is_directed_acyclic_graph(
                    graph
                )
            )
        },

        "learning_groups": groups,

        "group_relationships": relationships,

        "circular_groups": circular_groups,

        "starting_groups": starting_groups,

        "file_to_group_mapping": graph.graph.get(
            "file_to_group_mapping", {}
        ),

        "warnings": warnings,

        "limitations": [

            "Circular dependencies are grouped "
            "for learning purposes, not repaired "
            "in the repository source code.",

            "Group importance is based on the "
            "highest member importance score.",

            "Group priority is based on the "
            "highest-priority member.",

            "Ordering within a circular group "
            "does not satisfy every internal "
            "dependency relationship.",

            "Review time is the sum of heuristic "
            "file-level review estimates.",

            "Missing dependency evidence can "
            "affect learning group construction."
        ]
    }
