import pytest
from backend.ingestion.parser import ParsedElement
from backend.ingestion.chunker import DocumentChunker

def test_chunker_basic(chunker):
    elements = [
        ParsedElement(text="Header 1", element_type="Header", page_number=1, source_filename="test.pdf"),
        ParsedElement(text="This is some narrative text that should follow the header.", element_type="NarrativeText", page_number=1, source_filename="test.pdf")
    ]
    chunks = chunker.chunk(elements)
    assert len(chunks) == 1
    assert "Header 1" in chunks[0].text
    assert "narrative text" in chunks[0].text

def test_chunker_table(chunker):
    elements = [
        ParsedElement(text="| col1 | col2 |\n|---|---|\n| v1 | v2 |", element_type="Table", page_number=1, source_filename="test.pdf")
    ]
    chunks = chunker.chunk(elements)
    assert len(chunks) == 1
    assert chunks[0].element_type == "Table"
    assert "| col1 |" in chunks[0].text
