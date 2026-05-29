"""Unit tests for doc_search tool."""

import os
import pytest

os.environ["DOCS_DIR"] = os.path.join(os.path.dirname(__file__), "..", "data", "docs")


def test_keyword_match_returns_passage():
    from tools.doc_search import doc_search
    result = doc_search.invoke({"query": "supplier cost procurement", "folder": "all"})
    assert isinstance(result, list)
    assert len(result) > 0
    first = result[0]
    assert "file" in first
    assert "passage" in first
    assert len(first["passage"]) > 0


def test_folder_filter_restricts_to_emails():
    from tools.doc_search import doc_search
    result = doc_search.invoke({"query": "resignation manager", "folder": "emails"})
    assert isinstance(result, list)
    for r in result:
        assert r["folder"] == "emails"


def test_no_match_returns_empty():
    from tools.doc_search import doc_search
    result = doc_search.invoke({"query": "zzzzxyznonexistentterm12345", "folder": "all"})
    assert result == []
