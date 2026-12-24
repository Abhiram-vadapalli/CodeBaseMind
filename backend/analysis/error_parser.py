import re


def parse_error(error_text: str) -> dict:

    if not error_text or not error_text.strip():
        raise ValueError("Error message cannot be empty.")

    error_text = error_text.strip()

    error_type = None
    error_message = None
    stack_frames = []

    # Extract Python stack trace information
    traceback_pattern = (
        r'File "([^"]+)", line (\d+)'
        r'(?:, in ([^\n]+))?'
    )

    matches = re.findall(
        traceback_pattern,
        error_text
    )

    for file_path, line_number, function_name in matches:

        stack_frames.append({
            "file_path": file_path,
            "line_number": int(line_number),
            "function_name": function_name.strip() or None
        })

    # Extract exception type and message
    exception_pattern = (
        r"^\s*([\w.]*(?:Error|Exception|Warning|Interrupt|Exit))"
        r"(?::\s*(.*))?$"
    )

    for line in reversed(error_text.splitlines()):

        match = re.match(exception_pattern, line)

        if match:
            error_type = match.group(1)
            error_message = match.group(2) or ""
            break

    # Handle plain bug descriptions
    if error_type is None:
        error_type = "Unknown"
        error_message = error_text

    # Extract the most recent stack frame
    latest_frame = (
        stack_frames[-1]
        if stack_frames
        else {}
    )

    # Extract useful keywords
    keywords = re.findall(
        r"[a-zA-Z_][a-zA-Z0-9_]*",
        error_message
    )

    stop_words = {
        "the", "a", "an", "is", "are",
        "in", "of", "to", "for", "with",
        "not", "has", "have", "was", "were"
    }

    keywords = list(dict.fromkeys(
        word for word in keywords
        if word.lower() not in stop_words
    ))

    return {
        "error_type": error_type,
        "error_message": error_message,
        "file_path": latest_frame.get("file_path"),
        "line_number": latest_frame.get("line_number"),
        "function_name": latest_frame.get("function_name"),
        "total_stack_frames": len(stack_frames),
        "stack_frames": stack_frames,
        "keywords": keywords
    }