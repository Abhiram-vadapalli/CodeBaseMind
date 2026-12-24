
import json
import networkx as nx

from copy import deepcopy

from backend.test_learning_time_estimator import (
    create_relevance_profile
)

from backend.analysis.learning_time_estimator import (
    estimate_learning_time
)

from backend.analysis.activity_dependency_manager import (
    generate_activity_learning_order,
    manage_activity_dependencies
)


# ==========================================
# Test Synthetic Dependency Graph
# ==========================================

def test_topological_learning_order():

    graph = nx.DiGraph()

    activities = [
        ("A", "high", 20),
        ("B", "medium", 30),
        ("C", "critical", 95),
        ("D", "critical", 100),
        ("E", "medium", 40)
    ]

    for position, (activity_id, priority, score) in enumerate(
        activities,
        start=1
    ):

        graph.add_node(
            activity_id,
            priority=priority,
            relevance_score=score,
            generation_order=position
        )

    graph.add_edges_from([
        ("A", "B"),
        ("A", "C"),
        ("B", "D"),
        ("C", "D"),
        ("D", "E")
    ])

    order = generate_activity_learning_order(
        graph
    )

    assert order == ["A", "C", "B", "D", "E"]

    print("[PASS] Priority-aware topological sorting")

    # Introduce a circular dependency.

    graph.add_edge("E", "A")

    try:

        generate_activity_learning_order(graph)

    except ValueError:

        print("[PASS] Circular dependency rejection")

    else:

        raise AssertionError(
            "Circular dependency should be rejected."
        )


# ==========================================
# Create Time-Estimated Profile
# ==========================================

def create_time_estimated_profile():

    relevance_profile = create_relevance_profile()

    return estimate_learning_time(
        relevance_profile
    )


# ==========================================
# Test Complete Dependency Management
# ==========================================

def test_activity_dependency_management():

    profile = create_time_estimated_profile()

    original_snapshot = deepcopy(profile)

    result = manage_activity_dependencies(
        profile
    )

    assert result["validation"]["is_valid"]

    assert result["status"] == "dependencies_managed"

    print("[PASS] Unified activity dependency management")

    # Verify original input preservation.

    assert profile == original_snapshot

    print("[PASS] Original profile preservation")

    activities = result["activities"]

    dependencies = result["activity_dependencies"]

    # Verify activity preservation.

    assert len(activities) == len(
        profile["activities"]
    )

    assert {
        activity["activity_id"]
        for activity in activities
    } == {
        activity["activity_id"]
        for activity in profile["activities"]
    }

    print("[PASS] Activity preservation")

    # Verify orientation and knowledge review.

    assert activities[0]["activity_type"] == (
        "repository_orientation"
    )

    assert activities[-1]["activity_type"] == (
        "knowledge_review"
    )

    print("[PASS] Orientation and review ordering")

    # Verify every dependency relationship.

    positions = {
        activity["activity_id"]: position
        for position, activity in enumerate(activities)
    }

    for edge in dependencies["edges"]:

        source = edge["prerequisite_activity_id"]

        target = edge["dependent_activity_id"]

        assert positions[source] < positions[target]

    print("[PASS] Dependency order validation")

    # Verify technology-to-file prerequisites.

    technology_types = {
        "technology_learning",
        "technology_review",
        "skill_assessment",
        "skill_clarification"
    }

    file_types = {
        "file_review",
        "learning_group_review"
    }

    technology_activities = [
        activity
        for activity in activities
        if activity["activity_type"] in technology_types
    ]

    file_activities = [
        activity
        for activity in activities
        if activity["activity_type"] in file_types
    ]

    for technology in technology_activities:

        for file_activity in file_activities:

            shared_files = set(
                technology["source_files"]
            ).intersection(
                file_activity["source_files"]
            )

            if shared_files:

                assert technology["activity_id"] in (
                    file_activity["prerequisite_activity_ids"]
                )

    print("[PASS] Technology prerequisite validation")

    # Verify learning duration preservation.

    assert sum(
        activity["estimated_minutes"]
        for activity in activities
    ) == profile["summary"]["total_estimated_minutes"]

    print("[PASS] Learning duration preservation")

    # Verify JSON compatibility.

    json.dumps(result, allow_nan=False)

    print("[PASS] JSON serialization")

    # Display results.

    print("\nACTIVITY DEPENDENCY SUMMARY")

    for key in [
        "total_nodes",
        "total_edges",
        "graph_is_acyclic",
        "relationship_type_distribution"
    ]:

        print(f"{key}: {dependencies[key]}")

    print("\nDEPENDENCY-AWARE LEARNING ORDER")

    for activity in activities:

        print(
            activity["learning_position"],
            "|",
            activity["title"],
            "|",
            activity["priority"],
            "|",
            activity["estimated_minutes"],
            "minutes"
        )

        print(
            "  Prerequisites:",
            activity["prerequisite_activity_ids"]
        )

    return result


if __name__ == "__main__":

    print("=" * 60)

    print("ACTIVITY DEPENDENCY MANAGEMENT TEST")

    print("=" * 60)

    test_topological_learning_order()

    test_activity_dependency_management()

    print("\n" + "=" * 60)

    print("ALL ACTIVITY DEPENDENCY MANAGEMENT TESTS PASSED")

    print("=" * 60)
