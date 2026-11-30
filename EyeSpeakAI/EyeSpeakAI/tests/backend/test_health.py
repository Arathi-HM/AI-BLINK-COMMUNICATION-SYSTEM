"""Tests for basic FastAPI application health and root endpoints."""

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_endpoint():
    """Verify that root endpoint returns the unified EyeSpeakAI application HTML."""
    response = client.get("/")
    assert response.status_code == 200
    assert "EyeSpeakAI" in response.text


def test_health_endpoint():
    """Verify that health check endpoint returns healthy status."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_patient_board_endpoint():
    """Verify that patient board UI endpoint returns 200 OK and HTML content."""
    response = client.get("/board")
    assert response.status_code == 200
    assert "EyeSpeakAI" in response.text
    assert "Patient Communication Board" in response.text
