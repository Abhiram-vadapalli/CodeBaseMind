import json

from backend.database.connection import (
    test_database_connection
)


result = test_database_connection()

print(
    json.dumps(
        result,
        indent=4,
        ensure_ascii=False
    )
)