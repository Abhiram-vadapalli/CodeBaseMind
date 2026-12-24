import json
import networkx as nx

from backend.analysis.impact_analyzer import (
    analyze_change_impact
)


graph = nx.DiGraph()

graph.add_edge(
    "main.py",
    "order.py",
    relationship="imports"
)

graph.add_edge(
    "order.py",
    "utils.py",
    relationship="imports"
)

graph.add_edge(
    "payment.py",
    "utils.py",
    relationship="imports"
)

graph.add_edge(
    "app.py",
    "main.py",
    relationship="imports"
)

graph.add_node("config.py")

result = analyze_change_impact(
    graph,
    "utils.py"
)

print(json.dumps(result, indent=4))