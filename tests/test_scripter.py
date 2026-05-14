"""Tests for dialogue script generation."""
import pytest
from podcast_studio.scripter import DialogueScripter


def test_scripter_initialization():
    """Test DialogueScripter can be initialized."""
    scripter = DialogueScripter()
    assert len(scripter.host_names) == 2


def test_script_generation():
    """Test basic script generation."""
    scripter = DialogueScripter()
    
    script = scripter.generate_script(
        title="Test Article",
        content="This is a test article with some content. It has multiple sentences. And it should generate dialogue."
    )
    
    # Should have intro, content, and outro
    assert len(script) >= 3
    
    # Each segment should have speaker and text
    for segment in script:
        assert 'speaker' in segment
        assert 'text' in segment
        assert segment['speaker'] in scripter.host_names


def test_chunk_splitting():
    """Test content is split into chunks."""
    scripter = DialogueScripter()
    
    long_content = "This is a sentence. " * 100
    chunks = scripter._split_into_chunks(long_content, chunk_size=200)
    
    assert len(chunks) > 1
    for chunk in chunks:
        assert len(chunk) <= 250  # Allow some overflow for sentence boundaries
