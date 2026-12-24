import json

from backend.database.init_db import (
    initialize_database
)


result = initialize_database()

print(
    json.dumps(
        result,
        indent=4,
        ensure_ascii=False
    )
)