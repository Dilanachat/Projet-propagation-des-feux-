"""
Tests pour les modules ML
"""
import pytest
from backend.ml.predict_spread import predict_fire_spread

def test_predict_fire_spread():
    """Test la fonction de prédiction"""
    fire_data = {
        "lat": 34.05,
        "lng": -118.25,
        "brightness": 360
    }
    
    result = predict_fire_spread(fire_data)
    
    assert "will_spread" in result
    assert "spread_probability" in result
    assert "spread_distance_km" in result
    assert "environmental_data" in result
    assert "geojson" in result
    
    assert 0 <= result["spread_probability"] <= 1
    assert result["spread_distance_km"] > 0


