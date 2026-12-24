import json

from backend.analysis.commit_analyzer import (
    analyze_commit
)


result = analyze_commit(
    repository_path="storage/git_history_test",
    commit_hash="0e5999a"
)

print(
    json.dumps(
        result,
        indent=4,
        ensure_ascii=False
    )
)