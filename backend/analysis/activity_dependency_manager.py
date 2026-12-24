
import heapq
import networkx as nx

from copy import deepcopy
from collections import Counter


TECHNOLOGY_ACTIVITY_TYPES = {
    "technology_learning",
    "technology_review",
    "skill_assessment",
    "skill_clarification"
}

FILE_ACTIVITY_TYPES = {
    "file_review",
    "learning_group_review"
}

PRIORITY_LEVELS = {
    "critical": 1,
    "high": 2,
    "medium": 3,
    "low": 4
}


# ==========================================
# Validate Input Profile
# ==========================================

def validate_dependency_input(
    activity_profile: dict
) -> None:

    if not activity_profile.get(
        "validation", {}
    ).get("is_valid", False):
        raise ValueError(
            "A valid activity profile is required."
        )

    if activity_profile.get("status") != "time_estimated":
        raise ValueError(
            "Expected a time-estimated activity profile."
        )

    if not activity_profile.get("repository_id"):
        raise ValueError("Repository ID is required.")

    activities = activity_profile.get("activities", [])

    if not activities:
        raise ValueError("No learning activities found.")

    activity_ids = [
        activity["activity_id"]
        for activity in activities
    ]

    if len(activity_ids) != len(set(activity_ids)):
        raise ValueError("Duplicate activity IDs detected.")

    for activity_type in [
        "repository_orientation",
        "knowledge_review"
    ]:

        count = sum(
            activity["activity_type"] == activity_type
            for activity in activities
        )

        if count != 1:
            raise ValueError(
                f"Expected exactly one {activity_type} activity."
            )


# ==========================================
# Add Dependency Relationship
# ==========================================

def add_activity_dependency(
    graph: nx.DiGraph,
    prerequisite_id: str,
    dependent_id: str,
    relationship_type: str
) -> None:

    if prerequisite_id not in graph:
        raise ValueError(
            f"Unknown prerequisite: {prerequisite_id}"
        )

    if dependent_id not in graph:
        raise ValueError(
            f"Unknown dependent activity: {dependent_id}"
        )

    if prerequisite_id == dependent_id:
        raise ValueError(
            "An activity cannot depend on itself."
        )

    if graph.has_edge(prerequisite_id, dependent_id):

        relationships = graph[
            prerequisite_id
        ][dependent_id]["relationship_types"]

        if relationship_type not in relationships:
            relationships.append(relationship_type)

    else:

        graph.add_edge(
            prerequisite_id,
            dependent_id,
            relationship_types=[relationship_type]
        )


# ==========================================
# Build Activity Dependency Graph
# ==========================================

def build_activity_dependency_graph(
    activities: list[dict]
) -> nx.DiGraph:

    graph = nx.DiGraph()

    for activity in activities:

        graph.add_node(
            activity["activity_id"],
            activity_type=activity["activity_type"],
            title=activity["title"],
            priority=activity["priority"],
            estimated_minutes=activity["estimated_minutes"],
            relevance_score=activity["combined_relevance_score"],
            generation_order=activity["generation_order"]
        )

    orientation_id = next(
        activity["activity_id"]
        for activity in activities
        if activity["activity_type"]
        == "repository_orientation"
    )

    review_id = next(
        activity["activity_id"]
        for activity in activities
        if activity["activity_type"]
        == "knowledge_review"
    )

    # Rule 1: Orientation precedes other activities.
    # Rule 2: Knowledge review follows other activities.

    for activity in activities:

        activity_id = activity["activity_id"]

        if activity_id != orientation_id:

            add_activity_dependency(
                graph,
                orientation_id,
                activity_id,
                "orientation_prerequisite"
            )

        if activity_id != review_id:

            add_activity_dependency(
                graph,
                activity_id,
                review_id,
                "knowledge_review_prerequisite"
            )

    technology_activities = [
        activity
        for activity in activities
        if activity["activity_type"]
        in TECHNOLOGY_ACTIVITY_TYPES
    ]

    file_activities = [
        activity
        for activity in activities
        if activity["activity_type"]
        in FILE_ACTIVITY_TYPES
    ]

    # Rule 3: Technology activities precede
    # associated repository file activities.

    # Build a file-to-activity lookup.

    file_activity_lookup = {}

    for activity in file_activities:

        for file_path in activity["source_files"]:

            file_activity_lookup.setdefault(
                file_path, set()
            ).add(activity["activity_id"])

    for technology_activity in technology_activities:

        technology_id = technology_activity["activity_id"]

        associated_activity_ids = set()

        for file_path in technology_activity["source_files"]:

            associated_activity_ids.update(
                file_activity_lookup.get(file_path, set())
            )

        for file_activity_id in sorted(
            associated_activity_ids
        ):

            add_activity_dependency(
                graph,
                technology_id,
                file_activity_id,
                "technology_prerequisite"
            )

    # Rule 4: Preserve repository learning
    # group dependencies.

    group_activity_lookup = {}

    for activity in file_activities:

        group_id = activity[
            "source_reference"
        ]["group_id"]

        if group_id in group_activity_lookup:
            raise ValueError(
                f"Duplicate learning group: {group_id}"
            )

        group_activity_lookup[group_id] = (
            activity["activity_id"]
        )

    for activity in file_activities:

        prerequisite_groups = activity[
            "source_reference"
        ].get("prerequisite_groups", [])

        for group_id in prerequisite_groups:

            if group_id not in group_activity_lookup:

                raise ValueError(
                    f"Missing prerequisite group: {group_id}"
                )

            add_activity_dependency(
                graph,
                group_activity_lookup[group_id],
                activity["activity_id"],
                "repository_dependency"
            )

    # Preserve any existing explicit activity dependencies.

    for activity in activities:

        for prerequisite_id in activity.get(
            "prerequisite_activity_ids", []
        ):

            add_activity_dependency(
                graph,
                prerequisite_id,
                activity["activity_id"],
                "existing_prerequisite"
            )

    # Reject unexpected circular dependencies.

    if not nx.is_directed_acyclic_graph(graph):

        cycle = nx.find_cycle(graph)

        raise ValueError(
            f"Circular activity dependency detected: {cycle}"
        )

    return graph


# ==========================================
# Calculate Scheduling Priority
# ==========================================

def get_activity_sort_key(
    graph: nx.DiGraph,
    activity_id: str
) -> tuple:

    activity = graph.nodes[activity_id]

    return (
        PRIORITY_LEVELS[activity["priority"]],
        -activity["relevance_score"],
        -graph.out_degree(activity_id),
        activity["generation_order"],
        activity_id
    )


# ==========================================
# Generate Dependency-Aware Learning Order
# ==========================================

def generate_activity_learning_order(
    graph: nx.DiGraph
) -> list[str]:

    if not nx.is_directed_acyclic_graph(graph):
        raise ValueError(
            "Activity dependency graph must be acyclic."
        )

    in_degrees = dict(graph.in_degree())

    ready_queue = []

    # Activities with no prerequisites are ready.

    for activity_id, degree in in_degrees.items():

        if degree == 0:

            heapq.heappush(
                ready_queue,
                (
                    get_activity_sort_key(
                        graph,
                        activity_id
                    ),
                    activity_id
                )
            )

    learning_order = []

    # Kahn's topological sorting algorithm.

    while ready_queue:

        _, activity_id = heapq.heappop(
            ready_queue
        )

        learning_order.append(activity_id)

        for dependent_id in graph.successors(activity_id):

            in_degrees[dependent_id] -= 1

            if in_degrees[dependent_id] == 0:

                heapq.heappush(
                    ready_queue,
                    (
                        get_activity_sort_key(
                            graph,
                            dependent_id
                        ),
                        dependent_id
                    )
                )

    if len(learning_order) != graph.number_of_nodes():

        raise RuntimeError(
            "Unable to generate complete learning order."
        )

    return learning_order


# ==========================================
# Enrich Learning Activities
# ==========================================

def enrich_activities_with_dependencies(
    activities: list[dict],
    graph: nx.DiGraph,
    learning_order: list[str]
) -> list[dict]:

    activity_lookup = {
        activity["activity_id"]: activity
        for activity in activities
    }

    position_lookup = {
        activity_id: position
        for position, activity_id in enumerate(
            learning_order,
            start=1
        )
    }

    enriched_activities = []

    cumulative_minutes = 0

    for activity_id in learning_order:

        activity = deepcopy(
            activity_lookup[activity_id]
        )

        prerequisites = sorted(
            graph.predecessors(activity_id),
            key=lambda item: position_lookup[item]
        )

        dependents = sorted(
            graph.successors(activity_id),
            key=lambda item: position_lookup[item]
        )

        cumulative_minutes += activity[
            "estimated_minutes"
        ]

        activity.update({

            "learning_position": position_lookup[
                activity_id
            ],

            "prerequisite_activity_ids": prerequisites,

            "dependent_activity_ids": dependents,

            "total_prerequisites": len(prerequisites),

            "total_dependent_activities": len(dependents),

            "dependency_ready_at_start": not prerequisites,

            "cumulative_estimated_minutes": (
                cumulative_minutes
            ),

            "prerequisite_relationships": [

                {
                    "prerequisite_activity_id": prerequisite,

                    "relationship_types": list(
                        graph[prerequisite][activity_id][
                            "relationship_types"
                        ]
                    )
                }

                for prerequisite in prerequisites
            ]
        })

        enriched_activities.append(activity)

    return enriched_activities


# ==========================================
# Validate Dependency Management
# ==========================================

def validate_activity_dependencies(
    original_activities: list[dict],
    ordered_activities: list[dict],
    graph: nx.DiGraph
) -> dict:

    original_ids = [
        activity["activity_id"]
        for activity in original_activities
    ]

    ordered_ids = [
        activity["activity_id"]
        for activity in ordered_activities
    ]

    positions = {
        activity_id: position
        for position, activity_id in enumerate(
            ordered_ids
        )
    }

    original_lookup = {
        activity["activity_id"]: activity
        for activity in original_activities
    }

    activity_preservation_valid = (
        Counter(original_ids) == Counter(ordered_ids)
        and len(ordered_ids) == len(set(ordered_ids))
        and set(ordered_ids) == set(graph.nodes)
    )

    dependency_order_valid = all(

        positions[source] < positions[target]

        for source, target in graph.edges
    )

    metadata_preservation_valid = all(

        activity.get(key) == value

        for activity in ordered_activities

        for key, value in original_lookup[
            activity["activity_id"]
        ].items()

        if key != "prerequisite_activity_ids"
    )

    prerequisite_mapping_valid = all(

        set(activity["prerequisite_activity_ids"])

        == set(graph.predecessors(
            activity["activity_id"]
        ))

        for activity in ordered_activities
    )

    duration_preservation_valid = (

        sum(
            activity["estimated_minutes"]
            for activity in original_activities
        )

        == sum(
            activity["estimated_minutes"]
            for activity in ordered_activities
        )
    )

    boundary_order_valid = (

        ordered_activities[0]["activity_type"]
        == "repository_orientation"

        and ordered_activities[-1]["activity_type"]
        == "knowledge_review"
    )

    checks = {
        "activity_preservation_valid": (
            activity_preservation_valid
        ),

        "graph_is_acyclic": (
            nx.is_directed_acyclic_graph(graph)
        ),

        "dependency_order_valid": dependency_order_valid,

        "metadata_preservation_valid": (
            metadata_preservation_valid
        ),

        "prerequisite_mapping_valid": (
            prerequisite_mapping_valid
        ),

        "duration_preservation_valid": (
            duration_preservation_valid
        ),

        "boundary_order_valid": boundary_order_valid
    }

    return {
        "is_valid": all(checks.values()),
        **checks
    }


# ==========================================
# Unified Activity Dependency Management
# ==========================================

def manage_activity_dependencies(
    activity_profile: dict
) -> dict:

    validate_dependency_input(activity_profile)

    original_activities = activity_profile["activities"]

    # Step 1: Build dependency graph.

    graph = build_activity_dependency_graph(
        original_activities
    )

    # Step 2: Generate dependency-aware learning order.

    learning_order = generate_activity_learning_order(
        graph
    )

    # Step 3: Enrich activities with dependencies.

    ordered_activities = enrich_activities_with_dependencies(
        original_activities,
        graph,
        learning_order
    )

    # Step 4: Validate the generated learning order.

    validation = validate_activity_dependencies(
        original_activities,
        ordered_activities,
        graph
    )

    if not validation["is_valid"]:

        raise RuntimeError(
            "Activity dependency validation failed."
        )

    # Step 5: Serialize dependency graph.

    nodes = [
        {
            "activity_id": activity_id,
            **deepcopy(dict(attributes))
        }
        for activity_id, attributes
        in graph.nodes(data=True)
    ]

    edges = [
        {
            "prerequisite_activity_id": source,
            "dependent_activity_id": target,
            "relationship_types": list(
                attributes["relationship_types"]
            )
        }
        for source, target, attributes
        in graph.edges(data=True)
    ]

    relationship_distribution = Counter(

        relationship

        for edge in edges

        for relationship in edge["relationship_types"]
    )

    starting_activities = [
        activity_id
        for activity_id in learning_order
        if graph.in_degree(activity_id) == 0
    ]

    result = deepcopy(activity_profile)

    result["status"] = "dependencies_managed"

    result["activities"] = ordered_activities

    result["activity_dependencies"] = {

        "algorithm": (
            "Priority-aware Kahn topological sorting"
        ),

        "graph_is_acyclic": True,

        "total_nodes": graph.number_of_nodes(),

        "total_edges": graph.number_of_edges(),

        "relationship_type_distribution": dict(
            relationship_distribution
        ),

        "nodes": nodes,

        "edges": edges,

        "starting_activity_ids": starting_activities,

        "learning_order": learning_order,

        "sorting_strategy": [
            "Prerequisites must be satisfied first",
            "Higher activity priority",
            "Higher combined relevance score",
            "Greater number of direct dependents",
            "Original generation order"
        ]
    }

    result["summary"].update({

        "total_activity_dependency_nodes": (
            graph.number_of_nodes()
        ),

        "total_activity_dependencies": (
            graph.number_of_edges()
        ),

        "total_starting_activities": len(
            starting_activities
        ),

        "total_activities_with_prerequisites": sum(
            graph.in_degree(activity_id) > 0
            for activity_id in graph.nodes
        ),

        "dependency_order_valid": True,

        "first_learning_activity": (
            ordered_activities[0]["title"]
        ),

        "last_learning_activity": (
            ordered_activities[-1]["title"]
        )
    })

    result["validation"] = {

        **validation,

        "time_estimation_validation": deepcopy(
            activity_profile["validation"]
        )
    }

    # Remove warnings that no longer apply.

    result["warnings"] = [
        warning
        for warning in result.get("warnings", [])
        if warning != (
            "Activities have been generated but not "
            "scheduled or assigned activity prerequisites."
        )
    ]

    result["warnings"].append(
        "Activity dependencies have been assigned, "
        "but daily scheduling has not been performed."
    )

    outdated_limitations = {
        "Generation order is not the final learning schedule.",
        "Activity prerequisites will be assigned during "
        "dependency management.",
        "Activity dependencies and daily scheduling "
        "have not been applied yet."
    }

    result["limitations"] = [
        limitation
        for limitation in result.get("limitations", [])
        if limitation not in outdated_limitations
    ]

    result["limitations"].extend([

        "Technology prerequisites are inferred from "
        "associated repository files.",

        "Detected repository dependencies may be incomplete.",

        "Completing a skill assessment does not establish "
        "technology proficiency.",

        "The generated learning order has not yet been "
        "allocated within the developer's time budget.",

        "Activity durations have not been shortened or split."
    ])

    result["limitations"] = list(dict.fromkeys(
        result["limitations"]
    ))

    return result
