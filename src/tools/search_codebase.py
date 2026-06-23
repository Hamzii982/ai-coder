import os
from langchain_core.tools import tool

@tool
def search_codebase(
    query: str,
    root_dir: str = ".",
    context_lines: int = 3,
    include_extensions: str = ".py,.js,.ts,.tsx,.jsx,.php,.java,.cpp,.c,.md,.txt"
) -> str:
    """
    Search the codebase and return matching lines
    with surrounding context.

    Useful for understanding implementations
    before editing code.
    """

    exclude_dirs = {
        ".git",
        "node_modules",
        "__pycache__",
        ".venv",
        "venv",
        "dist",
        "build"
    }

    extensions = tuple(
        ext.strip()
        for ext in include_extensions.split(",")
    )

    results = []

    try:
        for root, dirs, files in os.walk(root_dir):
            dirs[:] = [d for d in dirs if d not in exclude_dirs]

            for file in files:
                if not file.endswith(extensions):
                    continue

                path = os.path.join(root, file)

                try:
                    with open(
                        path,
                        "r",
                        encoding="utf-8",
                        errors="ignore"
                    ) as f:
                        lines = f.readlines()

                    for i, line in enumerate(lines):
                        if query.lower() in line.lower():

                            start = max(
                                0,
                                i - context_lines
                            )

                            end = min(
                                len(lines),
                                i + context_lines + 1
                            )

                            snippet = [
                                f"\nFILE: {path}"
                            ]

                            for line_no in range(start, end):
                                prefix = ">>> " if line_no == i else "    "
                                snippet.append(
                                    f"{prefix}{line_no + 1}: "
                                    f"{lines[line_no].rstrip()}"
                                )

                            results.append(
                                "\n".join(snippet)
                            )

                            if len(results) >= 30:
                                return (
                                    "\n\n".join(results)
                                    + "\n\n... too many matches"
                                )

                except Exception:
                    continue

        if not results:
            return f"No matches found for '{query}'."

        return "\n\n".join(results)

    except Exception as e:
        return f"Error searching codebase: {str(e)}"