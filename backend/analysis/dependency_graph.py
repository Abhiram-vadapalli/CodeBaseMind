
import networkx as nx


def build_dependency_graph(extracted_files: list) -> nx.DiGraph:
    """
    Build a directed graph containing:
    - File nodes
    - Function nodes
    - File import relationships
    - Function definition relationships
    - File-to-function call relationships
    """

    graph = nx.DiGraph()

    # Step 1: Add file nodes and collect defined functions
    defined_functions = {}

    for file_data in extracted_files:

        file_path = file_data["file_path"]

        graph.add_node(
            file_path,
            node_type="file"
        )

        for function in file_data.get("functions", []):

            function_name = function["name"]

            function_id = f"{file_path}::{function_name}"

            graph.add_node(
                function_id,
                node_type="function",
                name=function_name,
                file_path=file_path,
                line=function["line"]
            )

            graph.add_edge(
                file_path,
                function_id,
                relationship="defines"
            )

            defined_functions.setdefault(
                function_name, []
            ).append(function_id)

    # Step 2: Add internal import relationships
    for file_data in extracted_files:

        source_file = file_data["file_path"]

        for imported in file_data.get("imports", []):

            module_name = imported["module"]

            for target_data in extracted_files:

                target_file = target_data["file_path"]

                target_module = (
                    target_file.replace("\\", "/")
                    .split("/")[-1]
                    .removesuffix(".py")
                    .removesuffix(".ipynb")
                )

                if module_name.split(".")[0] == target_module:

                    graph.add_edge(
                        source_file,
                        target_file,
                        relationship="imports",
                        line=imported["line"]
                    )

    # Step 3: Add function call relationships
    for file_data in extracted_files:

        source_file = file_data["file_path"]

        for call in file_data.get("function_calls", []):

            function_name = call["function"]

            matching_functions = defined_functions.get(
                function_name, []
            )

            for function_id in matching_functions:

                graph.add_edge(
                    source_file,
                    function_id,
                    relationship="calls",
                    line=call["line"]
                )

    return graph


def get_dependency_summary(graph: nx.DiGraph) -> dict:
    """
    Return a summary of the dependency graph.
    """

    return {
        "total_files": sum(
            1 for _, data in graph.nodes(data=True)
            if data.get("node_type") == "file"
        ),
        "total_functions": sum(
            1 for _, data in graph.nodes(data=True)
            if data.get("node_type") == "function"
        ),
        "total_dependencies": graph.number_of_edges(),
        "files": [
            node for node, data in graph.nodes(data=True)
            if data.get("node_type") == "file"
        ],
        "dependencies": [
            {
                "source": source,
                "target": target,
                **attributes
            }
            for source, target, attributes
            in graph.edges(data=True)
        ]
    }
