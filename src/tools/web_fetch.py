from langchain_core.tools import tool

MAX_CHARS = 8000
TIMEOUT_SECONDS = 10
USER_AGENT = "Mozilla/5.0 (compatible; AI-Engineer-CLI/1.0)"


@tool
def web_fetch(url: str) -> str:
    """
    Retrieve the readable text content of a specific URL -- typically a
    documentation page or article found via web_search, or a URL the
    user provided directly.

    Returns plain text extracted from the page, truncated if very long.
    Does not execute JavaScript, so content that is rendered client-side
    may not appear in the result.
    """
    if not url or not url.strip():
        return "Error: url must not be empty."

    url = url.strip()
    if not url.startswith(("http://", "https://")):
        return f"Error: '{url}' is not a valid http(s) URL."

    try:
        import requests
    except ImportError:
        return "Error: the 'requests' package is not installed. Run: pip install requests"

    try:
        from bs4 import BeautifulSoup
    except ImportError:
        return "Error: the 'beautifulsoup4' package is not installed. Run: pip install beautifulsoup4"

    try:
        response = requests.get(
            url,
            headers={"User-Agent": USER_AGENT},
            timeout=TIMEOUT_SECONDS,
        )
        response.raise_for_status()
    except requests.exceptions.Timeout:
        return f"Error: request to '{url}' timed out after {TIMEOUT_SECONDS}s."
    except requests.exceptions.HTTPError as e:
        return f"Error: '{url}' returned HTTP {e.response.status_code}."
    except requests.exceptions.RequestException as e:
        return f"Error: could not fetch '{url}' ({str(e)})."

    content_type = response.headers.get("Content-Type", "")
    if "text/html" not in content_type and "text" not in content_type:
        return (
            f"Error: '{url}' returned content type '{content_type}', "
            "which is not fetchable as text (likely a binary file, e.g. "
            "a PDF or image)."
        )

    try:
        soup = BeautifulSoup(response.text, "html.parser")

        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()

        text = soup.get_text(separator="\n", strip=True)
        lines = [line for line in text.splitlines() if line.strip()]
        text = "\n".join(lines)
    except Exception as e:
        return f"Error: failed to parse content from '{url}' ({str(e)})."

    if not text:
        return f"'{url}' returned no extractable text content (may be JavaScript-rendered)."

    truncated = len(text) > MAX_CHARS
    text = text[:MAX_CHARS]

    if truncated:
        text += f"\n\n... [truncated, content exceeded {MAX_CHARS} characters]"

    return f"Content from '{url}':\n\n{text}"