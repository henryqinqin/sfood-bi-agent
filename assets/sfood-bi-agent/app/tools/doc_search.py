"""Document Search Tool — keyword retrieval over Markdown documents."""

import logging
import os
from pathlib import Path

from langchain_core.tools import tool

logger = logging.getLogger(__name__)

_DOCS_DIR = os.environ.get(
    "DOCS_DIR", os.path.join(os.path.dirname(__file__), "..", "..", "data", "docs")
)

VALID_FOLDERS = {"reports", "emails", "memos", "all"}


def _get_doc_files(folder: str) -> list[Path]:
    base = Path(_DOCS_DIR)
    if folder == "all":
        return list(base.rglob("*.md"))
    folder_path = base / folder
    if not folder_path.exists():
        return []
    return list(folder_path.glob("*.md"))


def _score(text: str, query_terms: list[str]) -> float:
    lower = text.lower()
    return sum(1 for term in query_terms if term in lower)


@tool
def doc_search(query: str, folder: str = "all", top_n: int = 5) -> list[dict]:
    """Search internal Markdown documents for relevant passages.

    Args:
        query: Keywords or phrase to search for.
        folder: Restrict search to 'reports', 'emails', 'memos', or 'all' (default).
        top_n: Maximum number of matching documents to return (default 5).

    Returns:
        List of dicts with keys: 'file', 'folder', 'passage', 'score'.
        Each passage is up to 300 characters around the best matching line.
    """
    if folder not in VALID_FOLDERS:
        folder = "all"

    query_terms = query.lower().split()
    files = _get_doc_files(folder)
    results = []

    for path in files:
        try:
            content = path.read_text(encoding="utf-8")
        except Exception:
            continue
        score = _score(content, query_terms)
        if score == 0:
            continue
        # Find best matching line
        best_line = ""
        best_line_score = 0
        for line in content.splitlines():
            ls = _score(line, query_terms)
            if ls > best_line_score:
                best_line_score = ls
                best_line = line.strip()
        passage = best_line[:300] if best_line else content[:300]
        results.append(
            {
                "file": path.name,
                "folder": path.parent.name,
                "passage": passage,
                "score": score,
                "_source": str(path.relative_to(Path(_DOCS_DIR).parent)),
            }
        )

    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:top_n]
