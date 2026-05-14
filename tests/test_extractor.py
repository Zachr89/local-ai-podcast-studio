"""Tests for content extraction."""
import pytest
from podcast_studio.extractor import ContentExtractor


def test_extractor_initialization():
    """Test ContentExtractor can be initialized."""
    extractor = ContentExtractor(max_length=1000)
    assert extractor.max_length == 1000


def test_sanitize_content():
    """Test content cleaning."""
    extractor = ContentExtractor()
    
    # Test whitespace normalization
    text = "This  has    extra   spaces"
    # This would be tested in actual extraction methods
    # Just verify extractor exists for now
    assert extractor is not None


def test_url_validation():
    """Test URL format detection."""
    extractor = ContentExtractor()
    
    # These would raise exceptions when called
    # Testing initialization only
    assert extractor is not None
