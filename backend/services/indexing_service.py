
import csv
import io
import json
from pathlib import Path

from backend.config import STORAGE_DIR

from backend.ingestion.file_loader import load_repository_files
from backend.ingestion.code_parser import parse_code_file

from backend.ingestion.chunker import (
    create_code_chunks,
    create_file_chunk
)


SUPPORTED_CODE_EXTENSIONS = {
    ".py", ".js", ".jsx", ".ts", ".tsx"
}


def get_cell_source(cell: dict) -> str:
    """
    Convert a notebook cell's source into a string.
    """

    source = cell.get("source", [])

    if isinstance(source, list):
        return "".join(source)

    return str(source)


def process_notebook(file_data: dict) -> list:
    """
    Extract Python code and Markdown from a Jupyter notebook.
    """

    notebook = json.loads(file_data["content"])

    cells = notebook.get("cells", [])

    code_parts = []
    markdown_parts = []

    for cell_number, cell in enumerate(cells, start=1):

        cell_type = cell.get("cell_type", "")
        source = get_cell_source(cell)

        if not source.strip():
            continue

        if cell_type == "code":

            code_parts.append(
                f"\n# Notebook code cell {cell_number}\n"
                f"{source}\n"
            )

        elif cell_type == "markdown":

            markdown_parts.append(
                f"# Markdown cell {cell_number}\n"
                f"{source}\n"
            )

    all_chunks = []

    # Process all Python code cells together.
    if code_parts:

        combined_code = "\n".join(code_parts)

        code_file_data = {
            "file_path": file_data["file_path"],
            "language": "python",
            "content": combined_code
        }

        # Use a temporary .py extension so Tree-sitter
        # recognizes the extracted notebook Python code.
        parsed_result = parse_code_file(
            file_data["file_path"] + ".py",
            combined_code
        )

        if parsed_result.get("error"):
            raise ValueError(
                f"Notebook code parsing failed: "
                f"{parsed_result['error']}"
            )

        definitions = parsed_result["definitions"]

        # Restore the original notebook filename in metadata.
        for definition in definitions:
            definition["file_path"] = file_data["file_path"]

        code_chunks = create_code_chunks(
            code_file_data,
            definitions
        )

        all_chunks.extend(code_chunks)

    # Process Markdown cells separately.
    if markdown_parts:

        markdown_file_data = {
            "file_path": file_data["file_path"],
            "language": "markdown",
            "content": "\n".join(markdown_parts),
            "symbol_name": "notebook_markdown",
            "symbol_type": "documentation"
        }

        markdown_chunks = create_file_chunk(
            markdown_file_data,
            chunk_id_prefix=(
                file_data["file_path"] + ":markdown"
            )
        )

        all_chunks.extend(markdown_chunks)

    return all_chunks


def infer_column_type(values: list) -> str:
    """
    Infer a basic data type from non-empty CSV values.
    """

    values = [
        str(value).strip()
        for value in values
        if value is not None and str(value).strip()
    ]

    if not values:
        return "Unknown"

    if all(
        value.lower() in {"true", "false"}
        for value in values
    ):
        return "Boolean"

    try:
        for value in values:
            int(value)
        return "Integer"
    except ValueError:
        pass

    try:
        for value in values:
            float(value)
        return "Float"
    except ValueError:
        pass

    return "String"


def process_csv(file_data: dict) -> list:
    """
    Extract CSV column names, data types, row count,
    and a small sample of records.
    """

    reader = csv.DictReader(
    io.StringIO(file_data["content"]),
    delimiter=";"
)

    columns = reader.fieldnames

    if not columns:
        return []

    row_count = 0
    sample_rows = []
    column_values = {
        column: []
        for column in columns
    }

    for row in reader:

        row_count += 1

        if len(sample_rows) < 5:
            sample_rows.append(row)

        # Use a bounded sample for type inference.
        if row_count <= 100:
            for column in columns:
                column_values[column].append(
                    row.get(column, "")
                )

    summary_lines = [
        "CSV DATASET SUMMARY",
        "",
        f"File name: {file_data['file_path']}",
        f"Total rows: {row_count}",
        f"Total columns: {len(columns)}",
        "",
        "COLUMN INFORMATION:"
    ]

    for column in columns:

        column_type = infer_column_type(
            column_values[column]
        )

        summary_lines.append(
            f"- {column}: {column_type}"
        )

    summary_lines.extend([
        "",
        "SAMPLE RECORDS:",
        json.dumps(
            sample_rows,
            indent=2,
            ensure_ascii=False
        )
    ])

    summary_content = "\n".join(summary_lines)

    csv_file_data = {
        "file_path": file_data["file_path"],
        "language": "csv",
        "content": summary_content,
        "symbol_name": "dataset_summary",
        "symbol_type": "dataset"
    }

    return create_file_chunk(
        csv_file_data,
        chunk_id_prefix=(
            file_data["file_path"] + ":csv_summary"
        )
    )


def process_repository(repository_id: str) -> dict:
    """
    Load repository files, parse source code,
    process notebooks and CSV files, and generate chunks.
    """

    files = load_repository_files(repository_id)

    if not files:
        raise FileNotFoundError(
            "No repository files found."
        )

    all_chunks = []

    parsed_file_count = 0
    failed_file_count = 0
    skipped_file_count = 0

    for file_data in files:

        file_path = file_data["file_path"]
        extension = Path(file_path).suffix.lower()

        try:

            # 1. Process Jupyter notebooks.
            if extension == ".ipynb":

                chunks = process_notebook(file_data)

                all_chunks.extend(chunks)
                parsed_file_count += 1

            # 2. Process CSV datasets.
            elif extension == ".csv":

                chunks = process_csv(file_data)

                all_chunks.extend(chunks)
                parsed_file_count += 1

            # 3. Process supported source-code files.
            elif extension in SUPPORTED_CODE_EXTENSIONS:

                parsed_result = parse_code_file(
                    file_path,
                    file_data["content"]
                )

                if parsed_result.get("error"):
                    failed_file_count += 1
                    continue

                chunks = create_code_chunks(
                    file_data,
                    parsed_result["definitions"]
                )

                all_chunks.extend(chunks)
                parsed_file_count += 1

            else:
                skipped_file_count += 1

        except Exception as error:

            print(
                f"Failed to process {file_path}: {error}"
            )

            failed_file_count += 1

    # Save all generated chunks.
    chunks_dir = STORAGE_DIR / "code_chunks"

    chunks_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    output_file = (
        chunks_dir / f"{repository_id}.json"
    )

    output_file.write_text(
        json.dumps(
            all_chunks,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    return {
        "repository_id": repository_id,
        "total_loaded_files": len(files),
        "parsed_files": parsed_file_count,
        "failed_files": failed_file_count,
        "skipped_files": skipped_file_count,
        "total_chunks": len(all_chunks),
        "chunks_file": str(output_file)
    }
