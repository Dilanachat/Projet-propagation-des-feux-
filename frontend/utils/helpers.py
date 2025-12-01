"""
Fonctions utilitaires pour le frontend
"""
import requests
from typing import Dict, Any, Optional

API_URL = "http://localhost:8000"

def call_prediction_api(lat: float, lng: float, brightness: float = 350) -> Optional[Dict[str, Any]]:
    """
    Appelle l'API de prédiction
    
    Args:
        lat: Latitude
        lng: Longitude
        brightness: Intensité du feu
    
    Returns:
        Données de prédiction ou None en cas d'erreur
    """
    try:
        response = requests.post(
            f"{API_URL}/api/fire/predict",
            json={"lat": lat, "lng": lng, "brightness": brightness},
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Erreur API: {e}")
        return None

def call_weather_api(lat: float, lng: float) -> Optional[Dict[str, Any]]:
    """
    Appelle l'API météo
    
    Args:
        lat: Latitude
        lng: Longitude
    
    Returns:
        Données météo ou None en cas d'erreur
    """
    try:
        response = requests.get(
            f"{API_URL}/api/weather/current",
            params={"lat": lat, "lng": lng},
            timeout=5
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Erreur API météo: {e}")
        return None


