from src.metadata_agent.apply_metadata import _escape

def test_escape_single_quote():
    assert _escape("Bob's table") == "Bob''s table"

def test_escape_no_quotes():
    assert _escape("clean text") == "clean text"