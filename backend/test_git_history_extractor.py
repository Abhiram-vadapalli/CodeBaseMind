import json

from backend.analysis.git_history_extractor import (
    extract_git_history
)

result = extract_git_history(
    repository_path="storage/git_history_test",
    max_commits=10
)

print(
    json.dumps(
        result,
        indent=4,
        ensure_ascii=False
    )
)