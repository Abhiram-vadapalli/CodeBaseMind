
import json
from pathlib import Path

from backend.services.ai_history_service import (
    generate_repository_history_report
)


REPOSITORY_ID = (
    "repo_49e00ae59f8e4aa4bdad330ea64068d4"
)


print("Generating AI Repository History Report...")
print("Please wait...\n")


result = generate_repository_history_report(
    repository_id=REPOSITORY_ID,
    limit=100
)


# Display repository statistics

print("=" * 60)
print("REPOSITORY HISTORY STATISTICS")
print("=" * 60)

print("Repository:", result["repository_name"])

print("Status:", result["status"])

print("Total commits:", result["total_analyzed_commits"])

print("Contributors:", result["total_contributors"])

print("Changed files:", result["total_unique_changed_files"])

print("Development decisions:", result["total_decisions_retrieved"])

print("Snapshot verified:", result["snapshot_verified"])


# Display generated AI report

print("\n" + "=" * 60)
print("AI REPOSITORY HISTORY REPORT")
print("=" * 60)

print(result["report"])


# Display warnings

print("\n" + "=" * 60)
print("WARNINGS")
print("=" * 60)

for warning in result["warnings"]:
    print("-", warning)


# Save the complete response locally

output_directory = Path("storage/history_reports")

output_directory.mkdir(
    parents=True,
    exist_ok=True
)

output_path = output_directory / (
    f"{REPOSITORY_ID}.json"
)

with output_path.open(
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        result,
        file,
        indent=4,
        ensure_ascii=False
    )


print("\nReport saved to:", output_path)

assert result["status"] == "success"
assert result["report"].strip()

print("\nAI History Report generated successfully.")
