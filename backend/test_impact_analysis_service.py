import json

from backend.services.impact_analysis_service import (
    analyze_repository_impact
)


repository_id = "repo_93ed36427a884d7cbc16b88ace06970b"

target_node = (
    "Abhiram-vadapalli-EDA-PROJECT-f72702c/eda2.ipynb"
)

result = analyze_repository_impact(
    repository_id,
    target_node
)

print(json.dumps(result, indent=4))