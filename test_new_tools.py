"""
Standalone smoke tests for edit_file, todo_write, web_search, web_fetch.

Run directly: python test_new_tools.py
No LangGraph, no LLM, no API keys needed. Tests the tool functions in
isolation so bugs in tool logic are caught before any agent behavior
is involved.

LangChain @tool-decorated functions are called via .invoke({...}) with
a dict matching the function's parameters, not called directly as
plain functions.
"""
import os
import tempfile

PASS = 0
FAIL = 0


def check(label, condition, detail=""):
    global PASS, FAIL
    if condition:
        PASS += 1
        print(f"  PASS: {label}")
    else:
        FAIL += 1
        print(f"  FAIL: {label}  {detail}")


def test_edit_file():
    print("\n--- edit_file ---")
    from src.tools.edit_file import edit_file

    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "sample.py")
        with open(path, "w") as f:
            f.write("def foo():\n    return 1\n\ndef bar():\n    return 1\n")

        # Case 1: ambiguous match should fail (text "return 1" appears twice)
        result = edit_file.invoke({
            "path": path, "old_text": "return 1", "new_text": "return 2"
        })
        check("rejects ambiguous match", "appears 2 times" in result, result)

        # Case 2: unique match should succeed
        result = edit_file.invoke({
            "path": path,
            "old_text": "def foo():\n    return 1",
            "new_text": "def foo():\n    return 42",
        })
        check("accepts unique match", result.startswith("SUCCESS"), result)
        with open(path) as f:
            content = f.read()
        check("file actually changed", "return 42" in content)

        # Case 3: text not found should fail clearly
        result = edit_file.invoke({
            "path": path, "old_text": "nonexistent_text_xyz", "new_text": "x"
        })
        check("rejects missing text", "Could not find" in result, result)

        # Case 4: no-op edit should be rejected
        result = edit_file.invoke({
            "path": path, "old_text": "def bar():", "new_text": "def bar():"
        })
        check("rejects no-op edit", "identical" in result, result)

        # Case 5: nonexistent file
        result = edit_file.invoke({
            "path": os.path.join(d, "missing.py"),
            "old_text": "a", "new_text": "b"
        })
        check("rejects nonexistent file", "not found" in result, result)


def test_todo_write():
    print("\n--- todo_write ---")
    from src.tools.todo_write import todo_write
    import json

    # Case 1: valid list should succeed and round-trip as JSON
    result = todo_write.invoke({"todos": [
        {"content": "Read auth service", "status": "completed"},
        {"content": "Add JWT generation", "status": "in_progress"},
        {"content": "Write tests", "status": "pending"},
    ]})
    check("valid list returns JSON", result.startswith("{"), result)
    parsed = json.loads(result) if result.startswith("{") else {}
    check("round-trips 3 todos", len(parsed.get("todos", [])) == 3)

    # Case 2: two in_progress should be rejected
    result = todo_write.invoke({"todos": [
        {"content": "A", "status": "in_progress"},
        {"content": "B", "status": "in_progress"},
    ]})
    check("rejects multiple in_progress", "Error" in result, result)

    # Case 3: invalid status should be rejected
    result = todo_write.invoke({"todos": [
        {"content": "A", "status": "done"},
    ]})
    check("rejects invalid status", "Error" in result, result)

    # Case 4: empty list should be rejected
    result = todo_write.invoke({"todos": []})
    check("rejects empty list", "Error" in result, result)


def test_web_search():
    print("\n--- web_search (requires network + ddgs installed) ---")
    try:
        from src.tools.web_search import web_search
    except ImportError as e:
        check("module imports", False, str(e))
        return

    result = web_search.invoke({"query": "python list comprehension syntax"})
    check(
        "returns results or a clear error (not a crash)",
        result.startswith("Search results") or result.startswith("Error") or result.startswith("No results"),
        result[:200],
    )
    if result.startswith("Search results"):
        check("includes a URL", "http" in result)

    # Empty query should fail cleanly, not call the API
    result = web_search.invoke({"query": "   "})
    check("rejects empty query", "Error" in result, result)


def test_web_fetch():
    print("\n--- web_fetch (requires network) ---")
    from src.tools.web_fetch import web_fetch

    # Case 1: invalid URL scheme
    result = web_fetch.invoke({"url": "not-a-url"})
    check("rejects non-http url", "Error" in result, result)

    # Case 2: a real, stable, lightweight page
    result = web_fetch.invoke({"url": "https://example.com"})
    check(
        "fetches example.com successfully",
        result.startswith("Content from") and "Example Domain" in result,
        result[:200],
    )

    # Case 3: a URL that will 404
    result = web_fetch.invoke({"url": "https://example.com/this-page-does-not-exist-xyz"})
    check("handles 404 gracefully", "Error" in result, result)


if __name__ == "__main__":
    test_edit_file()
    test_todo_write()
    test_web_search()
    test_web_fetch()

    print(f"\n{'='*40}\n{PASS} passed, {FAIL} failed\n{'='*40}")