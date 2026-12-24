import json

from backend.services.bug_dependency_service import (
    investigate_bug_dependencies
)


repository_id = "repo_93ed36427a884d7cbc16b88ace06970b"

error_text = "KeyError: 'quality'"

result = investigate_bug_dependencies(
    repository_id,
    error_text
)

# Exclude lengthy code chunks from terminal output
summary = {
    key: value
    for key, value in result.items()
    if key != "relevant_code"
}

print(json.dumps(summary, indent=4))