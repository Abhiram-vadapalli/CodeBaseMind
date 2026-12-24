import json

from backend.analysis.error_parser import (
    parse_error
)


error_text = """
Traceback (most recent call last):
  File "main.py", line 10, in main
    process_data()
  File "utils.py", line 25, in process_data
    result = df["quality"]
KeyError: 'quality'
"""


result = parse_error(error_text)

print(json.dumps(result, indent=4))