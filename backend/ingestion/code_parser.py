
from pathlib import Path

from tree_sitter_language_pack import get_parser


# Map file extensions to Tree-sitter grammar names
LANGUAGE_MAP = {
    ".py": "python",
    ".js": "javascript",
    ".jsx": "javascript",
    ".ts": "typescript",
    ".tsx": "tsx",
}

# Syntax-tree node types that represent useful code structures
DEFINITION_TYPES = {
    "function_definition": "function",
    "class_definition": "class",
    "function_declaration": "function",
    "class_declaration": "class",
    "method_definition": "method",
}


def get_parser_name(file_path: str):
    extension = Path(file_path).suffix.lower()
    return LANGUAGE_MAP.get(extension)


def get_node_name(node, source_bytes: bytes) -> str:
    """
    Extract the name of a function, class, or method.
    """

    name_node = node.child_by_field_name("name")

    if name_node is not None:
        return source_bytes[
            name_node.start_byte:name_node.end_byte
        ].decode("utf-8", errors="replace")

    # Handle anonymous or arrow functions assigned to variables
    parent = node.parent

    if parent is not None and parent.type == "variable_declarator":
        name_node = parent.child_by_field_name("name")

        if name_node is not None:
            return source_bytes[
                name_node.start_byte:name_node.end_byte
            ].decode("utf-8", errors="replace")

    return "anonymous"


def extract_definitions(node, source_bytes, file_path, language):
    """
    Recursively find functions, classes, and methods.
    """

    definitions = []

    if node.type in DEFINITION_TYPES:
        code = source_bytes[
            node.start_byte:node.end_byte
        ].decode("utf-8", errors="replace")

        definitions.append({
            "symbol_name": get_node_name(node, source_bytes),
            "symbol_type": DEFINITION_TYPES[node.type],
            "file_path": file_path,
            "language": language,
            "start_line": node.start_point.row + 1,
            "end_line": node.end_point.row + 1,
            "content": code,
        })

    # Continue walking so methods inside classes are also extracted
    for child in node.children:
        definitions.extend(
            extract_definitions(
                child,
                source_bytes,
                file_path,
                language
            )
        )

    return definitions


def parse_code_file(file_path: str, content: str) -> dict:
    """
    Parse one source-code file and extract its definitions.
    """

    parser_name = get_parser_name(file_path)

    if parser_name is None:
        return {
            "file_path": file_path,
            "language": "Unknown",
            "definitions": [],
            "error": "Unsupported programming language."
        }

    try:
        parser = get_parser(parser_name)

        source_bytes = content.encode("utf-8")
        tree = parser.parse(source_bytes)

        if tree is None:
            raise ValueError("Tree-sitter could not parse this file.")

        language = parser_name

        definitions = extract_definitions(
            tree.root_node,
            source_bytes,
            file_path,
            language
        )

        return {
            "file_path": file_path,
            "language": language,
            "definitions": definitions,
            "has_syntax_errors": tree.root_node.has_error,
            "error": None
        }

    except Exception as error:
        return {
            "file_path": file_path,
            "language": parser_name,
            "definitions": [],
            "error": str(error)
        }
