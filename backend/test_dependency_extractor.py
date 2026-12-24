
from backend.analysis.dependency_extractor import (
    extract_python_dependencies
)


sample_code = """
import pandas as pd
from utils import calculate_total

class Order:
    pass

def process_order():
    total = calculate_total()
    return total
"""

result = extract_python_dependencies(
    file_path="main.py",
    content=sample_code
)

print("Dependency extraction successful!")
print("\nExtracted dependencies:\n")

print("Imports:", result["imports"])
print("Functions:", result["functions"])
print("Classes:", result["classes"])
print("Function calls:", result["function_calls"])
print("Error:", result["error"])
