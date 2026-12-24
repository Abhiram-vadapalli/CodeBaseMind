
import heapq

import networkx as nx


# ==========================================
# Generate Learning Group Priority Key
# ==========================================

def get_group_priority_key(
    graph: nx.DiGraph,
    group_id: str
) -> tuple:

    attributes = graph.nodes[group_id]

    priority_level = attributes.get(
        "priority_level", 4
    )

    importance_score = attributes.get(
        "importance_score", 0
    )

    dependent_count = graph.out_degree(
        group_id
    )

    return (
        priority_level,
        -importance_score,
        -dependent_count,
        group_id
    )


# ==========================================
# Priority-Aware Topological Sorting
# ==========================================

def priority_topological_sort(
    graph: nx.DiGraph
) -> list[str]:

    if not nx.is_directed_acyclic_graph(
        graph
    ):

        raise ValueError(
            "Learning graph contains circular "
            "dependencies. Condense the graph first."
        )

    # Calculate remaining prerequisites.

    remaining_prerequisites = dict(
        graph.in_degree()
    )

    priority_queue = []

    # Add groups without prerequisites.

    for group_id, count in (
        remaining_prerequisites.items()
    ):

        if count == 0:

            heapq.heappush(
                priority_queue,
                get_group_priority_key(
                    graph,
                    group_id
                )
            )

    learning_order = []

    # Process available learning groups.

    while priority_queue:

        (
            priority_level,
            negative_importance,
            negative_dependents,
            group_id
        ) = heapq.heappop(
            priority_queue
        )

        learning_order.append(
            group_id
        )

        # Update groups that depend on
        # the currently selected group.

        for dependent_group in graph.successors(
            group_id
        ):

            remaining_prerequisites[
                dependent_group
            ] -= 1

            # All prerequisites completed.

            if remaining_prerequisites[
                dependent_group
            ] == 0:

                heapq.heappush(
                    priority_queue,
                    get_group_priority_key(
                        graph,
                        dependent_group
                    )
                )

    # Ensure every group was processed.

    if len(learning_order) != (
        graph.number_of_nodes()
    ):

        raise RuntimeError(
            "Unable to generate a complete "
            "learning order."
        )

    return learning_order


# ==========================================
# Validate Generated Learning Order
# ==========================================

def validate_learning_order(
    graph: nx.DiGraph,
    learning_order: list[str]
) -> dict:

    expected_groups = set(
        graph.nodes()
    )

    actual_groups = set(
        learning_order
    )

    missing_groups = sorted(
        expected_groups - actual_groups
    )

    unknown_groups = sorted(
        actual_groups - expected_groups
    )

    duplicate_groups = (
        len(learning_order)
        - len(actual_groups)
    )

    positions = {

        group_id: position

        for position, group_id in enumerate(
            learning_order
        )
    }

    dependency_violations = []

    for prerequisite, dependent in graph.edges():

        if (
            prerequisite not in positions
            or dependent not in positions
        ):

            continue

        if positions[prerequisite] >= (
            positions[dependent]
        ):

            dependency_violations.append({

                "prerequisite_group": prerequisite,

                "dependent_group": dependent,

                "prerequisite_position": (
                    positions[prerequisite] + 1
                ),

                "dependent_position": (
                    positions[dependent] + 1
                )
            })

    is_valid = (

        not missing_groups

        and not unknown_groups

        and duplicate_groups == 0

        and not dependency_violations
    )

    return {

        "is_valid": is_valid,

        "expected_groups": len(
            expected_groups
        ),

        "ordered_groups": len(
            learning_order
        ),

        "missing_groups": missing_groups,

        "unknown_groups": unknown_groups,

        "duplicate_groups": duplicate_groups,

        "total_dependency_violations": len(
            dependency_violations
        ),

        "dependency_violations": (
            dependency_violations
        )
    }


# ==========================================
# Generate Learning Group Explanation
# ==========================================

def generate_group_explanation(
    graph: nx.DiGraph,
    group_id: str
) -> list[str]:

    attributes = graph.nodes[group_id]

    prerequisites = list(
        graph.predecessors(group_id)
    )

    dependents = list(
        graph.successors(group_id)
    )

    reasons = []

    if prerequisites:

        reasons.append(
            f"Scheduled after {len(prerequisites)} "
            "detected prerequisite learning groups."
        )

    else:

        reasons.append(
            "No detected prerequisite learning "
            "groups need to be completed first."
        )

    if dependents:

        reasons.append(
            f"Provides a foundation for "
            f"{len(dependents)} dependent groups."
        )

    reasons.append(
        "Assigned "
        + attributes.get("priority", "optional")
        + " onboarding priority."
    )

    if attributes.get(
        "is_circular", False
    ):

        reasons.append(
            "Study the member files together "
            "because they form a circular "
            "dependency group."
        )

    return reasons


# ==========================================
# Build Ordered Learning Groups
# ==========================================

def build_ordered_learning_groups(
    graph: nx.DiGraph,
    learning_order: list[str]
) -> list[dict]:

    ordered_groups = []

    cumulative_minutes = 0

    for position, group_id in enumerate(
        learning_order,
        start=1
    ):

        attributes = dict(
            graph.nodes[group_id]
        )

        estimated_minutes = attributes.get(
            "estimated_review_minutes", 0
        )

        cumulative_minutes += (
            estimated_minutes
        )

        prerequisites = sorted(
            graph.predecessors(group_id)
        )

        dependents = sorted(
            graph.successors(group_id)
        )

        ordered_groups.append({

            **attributes,

            "group_id": group_id,

            "learning_position": position,

            "prerequisite_groups": prerequisites,

            "dependent_groups": dependents,

            "total_prerequisite_groups": len(
                prerequisites
            ),

            "total_dependent_groups": len(
                dependents
            ),

            "estimated_review_minutes": (
                estimated_minutes
            ),

            "cumulative_review_minutes": (
                cumulative_minutes
            ),

            "ordering_reasons": (
                generate_group_explanation(
                    graph,
                    group_id
                )
            )
        })

    return ordered_groups


# ==========================================
# Generate File-Level Learning Sequence
# ==========================================

def build_file_learning_sequence(
    ordered_groups: list[dict]
) -> list[dict]:

    file_sequence = []

    cumulative_minutes = 0

    for group in ordered_groups:

        for position, file in enumerate(
            group.get("files", []),
            start=1
        ):

            estimated_minutes = file.get(
                "estimated_review_minutes", 0
            )

            cumulative_minutes += (
                estimated_minutes
            )

            file_sequence.append({

                **file,

                "group_id": group["group_id"],

                "group_learning_position": (
                    group["learning_position"]
                ),

                "position_within_group": position,

                "learning_position": (
                    len(file_sequence) + 1
                ),

                "is_circular_group_member": (
                    group.get("is_circular", False)
                ),

                "group_prerequisites": (
                    group["prerequisite_groups"]
                ),

                "cumulative_review_minutes": (
                    cumulative_minutes
                )
            })

    return file_sequence


# ==========================================
# Unified Learning Order Generation
# ==========================================

def generate_priority_learning_order(
    graph: nx.DiGraph
) -> dict:

    # Step 1: Generate topological order.

    learning_order = priority_topological_sort(
        graph
    )

    # Step 2: Validate ordering.

    validation = validate_learning_order(
        graph,
        learning_order
    )

    if not validation["is_valid"]:

        raise RuntimeError(
            "Generated learning order failed "
            "dependency validation."
        )

    # Step 3: Build ordered learning groups.

    ordered_groups = (
        build_ordered_learning_groups(
            graph,
            learning_order
        )
    )

    # Step 4: Generate file-level sequence.

    file_sequence = (
        build_file_learning_sequence(
            ordered_groups
        )
    )

    # Step 5: Calculate review time.

    total_review_minutes = sum(
        group["estimated_review_minutes"]
        for group in ordered_groups
    )

    circular_groups = [

        group

        for group in ordered_groups

        if group.get("is_circular", False)
    ]

    # Step 6: Generate warnings.

    warnings = []

    if not graph.graph.get(
        "dependency_graph_available",
        False
    ):

        warnings.append(
            "Source dependency evidence is "
            "unavailable or incomplete."
        )

    if graph.number_of_edges() == 0:

        warnings.append(
            "No cross-group prerequisites "
            "were detected. Ordering is based "
            "primarily on file priorities."
        )

    if circular_groups:

        warnings.append(
            "Circular dependency groups must "
            "be studied as combined learning units."
        )

    if not ordered_groups:

        warnings.append(
            "No learning groups were available."
        )

    # Step 7: Return learning order profile.

    return {

        "repository_id": graph.graph.get(
            "repository_id"
        ),

        "algorithm": (
            "Priority-Aware Kahn Topological Sort"
        ),

        "summary": {

            "total_learning_groups": len(
                ordered_groups
            ),

            "total_learning_files": len(
                file_sequence
            ),

            "total_group_relationships": (
                graph.number_of_edges()
            ),

            "total_circular_groups": len(
                circular_groups
            ),

            "estimated_total_review_minutes": (
                total_review_minutes
            ),

            "estimated_total_review_hours": round(
                total_review_minutes / 60,
                2
            ),

            "first_learning_group": (
                learning_order[0]
                if learning_order
                else None
            ),

            "first_learning_file": (
                file_sequence[0]["file_path"]
                if file_sequence
                else None
            ),

            "last_learning_file": (
                file_sequence[-1]["file_path"]
                if file_sequence
                else None
            ),

            "dependency_order_valid": (
                validation["is_valid"]
            )
        },

        "sorting_strategy": [

            "Respect detected prerequisite relationships.",

            "Prefer higher-priority available groups.",

            "Prefer higher importance scores.",

            "Prefer groups with more direct dependents.",

            "Use group ID for deterministic tie-breaking."
        ],

        "learning_group_order": learning_order,

        "ordered_learning_groups": ordered_groups,

        "file_learning_sequence": file_sequence,

        "validation": validation,

        "warnings": warnings,

        "limitations": [

            "The sequence respects detected "
            "dependencies, not necessarily every "
            "actual repository dependency.",

            "Priority-based selection is a greedy "
            "heuristic, not a globally optimized "
            "learning schedule.",

            "Internal ordering of circular groups "
            "cannot satisfy every cycle relationship.",

            "Review times are approximate estimates.",

            "Developer-specific skills and time "
            "constraints are not applied yet."
        ]
    }
