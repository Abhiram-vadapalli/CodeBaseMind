import json

from backend.services.bug_retrieval_service import (
    retrieve_bug_context
)


repository_id = "repo_93ed36427a884d7cbc16b88ace06970b"

error_text = """
KeyError: 'quality'
"""

result = retrieve_bug_context(
    repository_id,
    error_text
)

print(json.dumps(result, indent=4))