
import json

from backend.generation.memory_rag_prompt import (
    build_memory_rag_prompt
)


query = "Who added eda2.ipynb?"

code_context = """
SOURCE 1
File: eda2.ipynb
Content:
import pandas as pd
"""

memory_context = """
Commit hash: f72702c
Author: Abhi_vadapalli0604
File: eda2.ipynb
Change: Added
"""

warnings = [
    "Git snapshot verification is false."
]


prompt = build_memory_rag_prompt(
    query=query,
    code_context=code_context,
    memory_context=memory_context,
    warnings=warnings
)


# Test 1: User question
assert query in prompt

# Test 2: Source code evidence
assert "import pandas as pd" in prompt

# Test 3: Git history evidence
assert "f72702c" in prompt
assert "Abhi_vadapalli0604" in prompt

# Test 4: Evidence grounding
assert "EVIDENCE GROUNDING RULES" in prompt

# Test 5: Citation rules
assert "CITATION RULES" in prompt

# Test 6: Security rules
assert "SECURITY RULES" in prompt

# Test 7: Snapshot warning
assert warnings[0] in prompt

# Test 8: Response format
assert "### Answer" in prompt
assert "### Supporting Evidence" in prompt
assert "### Limitations" in prompt

# Test 9: JSON evidence preservation
evidence_json = prompt.split(
    "UNTRUSTED REPOSITORY EVIDENCE (JSON)",
    1
)[1]

evidence_json = evidence_json.split(
    "FINAL INSTRUCTION",
    1
)[0]

evidence_json = evidence_json.strip("=\n ")

evidence = json.loads(evidence_json)

assert evidence["source_code"] == code_context
assert evidence["repository_memory"] == memory_context
assert evidence["retrieval_warnings"] == warnings


print("Prompt length:", len(prompt))

print("\nAll prompt engineering tests passed.")
