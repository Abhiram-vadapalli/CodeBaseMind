import json

from backend.services.ai_bug_service import (
    generate_bug_report
)


repository_id = "repo_93ed36427a884d7cbc16b88ace06970b"

error_text = "KeyError: 'quality'"

result = generate_bug_report(
    repository_id,
    error_text
)

print(json.dumps(
    result,
    indent=4,
    ensure_ascii=False
))