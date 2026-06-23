import os
from langchain_core.tools import tool

@tool
def read_multiple_files(
    paths: list[str],
    max_lines_per_file: int = 300
) -> str:
    """
    Read multiple files in one tool call.

    Parameters:
    - paths: List of file paths.
    - max_lines_per_file: Maximum lines to read per file.

    Returns contents with file separators.
    """

    output = []

    try:
        for path in paths:
            resolved_path = os.path.abspath(path)

            output.append(
                f"\n{'='*80}\nFILE: {path}\n{'='*80}"
            )

            if not os.path.exists(resolved_path):
                output.append("ERROR: File not found.")
                continue

            with open(
                resolved_path,
                "r",
                encoding="utf-8",
                errors="ignore"
            ) as f:
                lines = f.readlines()

            selected = lines[:max_lines_per_file]

            for idx, line in enumerate(selected, start=1):
                output.append(f"{idx}: {line.rstrip()}")

            if len(lines) > max_lines_per_file:
                output.append(
                    f"... truncated ({len(lines)} total lines)"
                )

        return "\n".join(output)

    except Exception as e:
        return f"Error reading files: {str(e)}"