import json

from backend.services.git_history_service import (
    clone_github_history
)


result = clone_github_history(
    repository_id="repo_49e00ae59f8e4aa4bdad330ea64068d4"
)

print(
    json.dumps(
        result,
        indent=4,
        ensure_ascii=False
    )
)