from langchain_core.tools import tool

MAX_RESULTS = 5


@tool
def web_search(query: str) -> str:
    """
    Search the web for information not available in this repository --
    current library APIs, framework version behavior, error message
    meanings, package documentation, or anything else outside this
    codebase.

    Do not use this for questions about this project's own code; use
    grep_search or find_files for that instead.
    
    Make at most 3 calls to this tool per question. If two searches
    return similar information, stop and use what you have rather than
    rephrasing the same query again.

    Returns up to 5 results, each with a title, URL, and short snippet.
    Use web_fetch on a specific URL afterward if you need the full page
    content rather than just the snippet.
    """
    try:
        from ddgs import DDGS
        from ddgs.exceptions import DDGSException, RatelimitException, TimeoutException
    except ImportError:
        return (
            "Error: the 'ddgs' package is not installed. "
            "Run: pip install ddgs"
        )

    if not query or not query.strip():
        return "Error: query must not be empty."

    try:
        results = DDGS().text(query.strip(), max_results=MAX_RESULTS)
    except RatelimitException:
        return (
            "Error: search was rate-limited by the provider. "
            "Wait a moment and try again, or rephrase and retry once."
        )
    except TimeoutException:
        return "Error: search timed out. Try again or narrow the query."
    except DDGSException as e:
        return f"Error: search failed ({str(e)})."
    except Exception as e:
        return f"Error: unexpected search failure ({str(e)})."

    if not results:
        return f"No results found for '{query}'."

    lines = [f"Search results for '{query}':\n"]
    for i, r in enumerate(results, start=1):
        title = r.get("title", "(no title)")
        url = r.get("href") or r.get("url", "")
        body = r.get("body", "").strip()
        lines.append(f"{i}. {title}\n   {url}\n   {body}\n")

    return "\n".join(lines)