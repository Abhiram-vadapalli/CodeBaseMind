
def split_into_chunks(
    definition: dict,
    max_chars: int = 3000,
    overlap_lines: int = 3
) -> list:
    """
    Split a function or class into smaller chunks.
    """

    content = definition["content"]
    lines = content.splitlines()

    if not lines:
        return []

    chunks = []
    current_start = 0
    part_number = 1

    while current_start < len(lines):

        current_end = current_start
        current_chars = 0

        while current_end < len(lines):
            line_length = len(lines[current_end]) + 1

            if (
                current_chars + line_length > max_chars
                and current_end > current_start
            ):
                break

            current_chars += line_length
            current_end += 1

        chunk_content = "\n".join(
            lines[current_start:current_end]
        )

        chunks.append({
            "chunk_id": (
                f"{definition['file_path']}:"
                f"{definition['symbol_name']}:"
                f"{part_number}"
            ),
            "symbol_name": definition["symbol_name"],
            "symbol_type": definition["symbol_type"],
            "file_path": definition["file_path"],
            "language": definition["language"],
            "start_line": (
                definition["start_line"] + current_start
            ),
            "end_line": (
                definition["start_line"] + current_end - 1
            ),
            "part_number": part_number,
            "content": chunk_content,
        })

        if current_end >= len(lines):
            break

        current_start = max(
            current_end - overlap_lines,
            current_start + 1
        )

        part_number += 1

    return chunks


def create_file_chunk(
    file_data: dict,
    max_chars: int = 3000,
    chunk_id_prefix: str = None
) -> list:
    """
    Create chunks for complete files, including CSV summaries
    and notebook Markdown content.
    """

    content = file_data.get("content", "")
    lines = content.splitlines()

    if not lines:
        return []

    chunks = []
    start = 0
    part = 1

    prefix = chunk_id_prefix or file_data["file_path"]

    while start < len(lines):

        end = start
        size = 0

        while end < len(lines):
            line_size = len(lines[end]) + 1

            if size + line_size > max_chars and end > start:
                break

            size += line_size
            end += 1

        chunks.append({
            "chunk_id": f"{prefix}:file:{part}",
            "symbol_name": file_data.get(
                "symbol_name", "file_content"
            ),
            "symbol_type": file_data.get(
                "symbol_type", "file"
            ),
            "file_path": file_data["file_path"],
            "language": file_data["language"],
            "start_line": start + 1,
            "end_line": end,
            "part_number": part,
            "content": "\n".join(lines[start:end]),
        })

        if end >= len(lines):
            break

        start = max(end - 3, start + 1)
        part += 1

    return chunks


def create_code_chunks(
    file_data: dict,
    definitions: list
) -> list:
    """
    Convert extracted functions and classes into chunks.
    If no definitions exist, chunk the complete file content.
    """

    if not definitions:
        return create_file_chunk(file_data)

    all_chunks = []

    for definition in definitions:
        all_chunks.extend(
            split_into_chunks(definition)
        )

    return all_chunks
