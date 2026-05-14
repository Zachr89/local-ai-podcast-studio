"""Tests for API endpoints."""
import pytest
from fastapi.testclient import TestClient
from podcast_studio.api import app


client = TestClient(app)


def test_index_page():
    """Test main page loads."""
    response = client.get("/")
    assert response.status_code == 200
    assert "Local AI Podcast Studio" in response.text


def test_generate_missing_params():
    """Test generate endpoint requires URL or file."""
    response = client.post("/generate")
    assert response.status_code == 422  # Validation error


def test_download_nonexistent_file():
    """Test download returns 404 for missing files."""
    response = client.get("/download/nonexistent.wav")
    assert response.status_code == 404


def test_success_page():
    """Test payment success page."""
    response = client.get("/success")
    assert response.status_code == 200
    assert "Success" in response.text


def test_cancel_page():
    """Test payment cancel page."""
    response = client.get("/cancel")
    assert response.status_code == 200
    assert "Cancelled" in response.text
