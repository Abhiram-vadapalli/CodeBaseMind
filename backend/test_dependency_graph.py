
from backend.analysis.dependency_extractor import (
    extract_python_dependencies
)

from backend.analysis.dependency_graph import (
    build_dependency_graph,
    get_dependency_summary
)


main_code = """
from utils import calculate_total

def process_order():
    return calculate_total()
"""

utils_code = """
def calculate_total():
    return 100
"""


# Extract dependencies from both files
main_result = extract_python_dependencies(
    "main.py",
    main_code
)

utils_result = extract_python_dependencies(
    "utils.py",
    utils_code
)


# Build dependency graph
extracted_files = [
    main_result,
    utils_result
]

graph = build_dependency_graph(extracted_files)


# Display graph summary
summary = get_dependency_summary(graph)

print("Dependency graph created successfully!")
print("\nGraph summary:")
print(summary)

print("\nChecking dependency:")
print("main.py depends on utils.py:",
      graph.has_edge("main.py", "utils.py"))
