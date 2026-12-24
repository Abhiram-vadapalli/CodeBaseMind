
import ast
from pathlib import Path


def extract_python_dependencies(
    file_path: str,
    content: str
) -> dict:
    """
    Extract imports and function calls from a Python file.
    """

    imports = []
    function_calls = []
    functions = []
    classes = []

    try:
        tree = ast.parse(content)

    except SyntaxError as error:
        return {
            "file_path": file_path,
            "imports": [],
            "function_calls": [],
            "functions": [],
            "classes": [],
            "error": str(error)
        }

    for node in ast.walk(tree):

        # Extract import statements
        if isinstance(node, ast.Import):

            for alias in node.names:
                imports.append({
                    "module": alias.name,
                    "line": node.lineno
                })

        elif isinstance(node, ast.ImportFrom):

            imports.append({
                "module": node.module or "",
                "line": node.lineno
            })

        # Extract function definitions
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):

            functions.append({
                "name": node.name,
                "line": node.lineno
            })

        # Extract class definitions
        elif isinstance(node, ast.ClassDef):

            classes.append({
                "name": node.name,
                "line": node.lineno
            })

        # Extract function calls
        elif isinstance(node, ast.Call):

            function_name = None

            if isinstance(node.func, ast.Name):
                function_name = node.func.id

            elif isinstance(node.func, ast.Attribute):
                function_name = node.func.attr

            if function_name:
                function_calls.append({
                    "function": function_name,
                    "line": node.lineno
                })

    return {
        "file_path": file_path,
        "imports": imports,
        "function_calls": function_calls,
        "functions": functions,
        "classes": classes,
        "error": None
    }
