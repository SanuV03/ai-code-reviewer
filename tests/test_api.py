import os
import sys
from fastapi.testclient import TestClient

# Add project root to path so we can import our FastAPI app
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(PROJECT_ROOT)

from app.main import app

# TestClient allows us to simulate API requests instantly
client = TestClient(app)

def test_health_check():
    """Verify that the health endpoint returns a 200 OK and the correct JSON."""
    response = client.get("/api/v1/health")
    
    assert response.status_code == 200
    
    data = response.json()
    assert data["status"] == "healthy"
    assert data["message"] == "System is operational"

def test_review_endpoint_valid_payload():
    """Verify that submitting normal Python code returns issues and metrics."""
    payload = {
        "code": "API_KEY = '12345'\nprint('Hello')",
        "language": "python"
    }
    response = client.post("/api/v1/review", json=payload)
    
    assert response.status_code == 200
    
    data = response.json()
    assert "issues" in data
    assert "metrics" in data
    
    # We expect our static analyzer to catch the hardcoded API_KEY
    assert len(data["issues"]) > 0

def test_review_endpoint_invalid_payload():
    """Verify that missing required fields trigger a 422 Validation Error."""
    
    payload = {
        "language": "python"
    }
    response = client.post("/api/v1/review", json=payload)
    
    # FastAPI/Pydantic should automatically reject this with a 422 Error
    assert response.status_code == 422