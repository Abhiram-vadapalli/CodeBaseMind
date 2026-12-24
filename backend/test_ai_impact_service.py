import json

from backend.services.ai_impact_service import (
    generate_impact_report
)


repository_id = "repo_93ed36427a884d7cbc16b88ace06970b"

target_node = (
    "Abhiram-vadapalli-EDA-PROJECT-f72702c/eda2.ipynb"
)

proposed_change = (
    "Replace the existing missing value checking "
    "logic with median imputation for numerical columns."
)

result = generate_impact_report(
    repository_id,
    target_node,
    proposed_change
)

print(json.dumps(result, indent=4))