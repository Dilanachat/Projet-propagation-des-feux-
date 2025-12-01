"""
Tests pour l'API
"""
import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_root():
    """Test l'endpoint racine"""
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()

def test_health():
    """Test l'endpoint health"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_predict_endpoint():
    """Test l'endpoint de prédiction"""
    response = client.post(
        "/api/fire/predict",
        json={"lat": 34.05, "lng": -118.25, "brightness": 360}
    )
    assert response.status_code == 200
    data = response.json()
    assert "will_spread" in data
    assert "spread_probability" in data

def test_weather_endpoint():
    """Test l'endpoint météo"""
    response = client.get("/api/weather/current?lat=34.05&lng=-118.25")
    assert response.status_code == 200


