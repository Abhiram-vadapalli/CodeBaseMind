import json

from backend.services.repository_memory_service import (
    store_repository_history,
    get_repository_history
)


REPOSITORY_ID = (
    "repo_49e00ae59f8e4aa4bdad330ea64068d4"
)


print("\n===== STORING REPOSITORY HISTORY =====\n")

store_result = store_repository_history(
    repository_id=REPOSITORY_ID
)

print(
    json.dumps(
        store_result,
        indent=4,
        ensure_ascii=False
    )
)


print("\n===== RETRIEVING REPOSITORY HISTORY =====\n")

history_result = get_repository_history(
    repository_id=REPOSITORY_ID
)

print(
    json.dumps(
        history_result,
        indent=4,
        ensure_ascii=False
    )
)