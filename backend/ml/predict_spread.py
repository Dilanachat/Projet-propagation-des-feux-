"""
Module de prédiction de propagation des feux
"""
import numpy as np
import requests
import json
from typing import Dict, Any
import math

def get_weather_data(lat: float, lng: float) -> Dict[str, float]:
    """Récupère les données météorologiques depuis Open-Meteo"""
    try:
        # Données météo actuelles
        weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lng}&current=temperature_2m,relative_humidity_2m,wind_speed_10m,wind_direction_10m"
        weather_response = requests.get(weather_url, timeout=5)
        weather_data = weather_response.json()
        
        # Données d'élévation
        elevation_url = f"https://api.open-meteo.com/v1/elevation?latitude={lat}&longitude={lng}"
        elevation_response = requests.get(elevation_url, timeout=5)
        elevation_data = elevation_response.json()
        
        current = weather_data.get("current", {})
        
        return {
            "temperature": current.get("temperature_2m", 20.0),
            "humidity": current.get("relative_humidity_2m", 50.0),
            "wind_speed": current.get("wind_speed_10m", 10.0),
            "wind_direction": current.get("wind_direction_10m", 180.0),
            "elevation": elevation_data.get("elevation", [0])[0] if elevation_data.get("elevation") else 0
        }
    except Exception as e:
        # Valeurs par défaut en cas d'erreur
        return {
            "temperature": 25.0,
            "humidity": 40.0,
            "wind_speed": 15.0,
            "wind_direction": 180.0,
            "elevation": 0
        }


def calculate_fire_risk(weather: Dict[str, float], brightness: float) -> Dict[str, float]:
    """Calcule les facteurs de risque d'incendie"""
    # Facteur de température (plus chaud = plus risqué)
    temp_factor = max(0, (weather["temperature"] - 10) / 30)
    
    # Facteur d'humidité (plus sec = plus risqué)
    humidity_factor = max(0, (100 - weather["humidity"]) / 100)
    
    # Facteur de vent (plus de vent = plus risqué)
    wind_factor = min(1.0, weather["wind_speed"] / 50)
    
    # Facteur de sécheresse (basé sur température et humidité)
    drought = (temp_factor + humidity_factor) / 2
    
    # Facteur de végétation (simulé, basé sur l'élévation)
    vegetation = max(0.3, min(1.0, 1 - (abs(weather["elevation"]) / 3000)))
    
    # Probabilité de propagation
    spread_probability = (temp_factor * 0.3 + humidity_factor * 0.3 + wind_factor * 0.2 + drought * 0.2)
    spread_probability = min(0.95, max(0.1, spread_probability))
    
    # Ajustement basé sur la brillance
    brightness_factor = min(1.0, (brightness - 300) / 200)
    spread_probability = spread_probability * (0.7 + 0.3 * brightness_factor)
    
    return {
        "drought": drought,
        "vegetation": vegetation,
        "spread_probability": spread_probability
    }


def calculate_spread_direction(wind_direction: float, wind_speed: float) -> Dict[str, float]:
    """Calcule la direction et la distance de propagation"""
    # La propagation suit principalement la direction du vent
    spread_direction = wind_direction
    
    # Distance de propagation (en km) basée sur la vitesse du vent
    base_distance = 2.0  # km de base
    wind_multiplier = 1 + (wind_speed / 20)  # Plus de vent = plus de distance
    spread_distance = base_distance * wind_multiplier
    
    return {
        "spread_direction": spread_direction,
        "spread_distance_km": min(20.0, spread_distance)  # Max 20 km
    }


def generate_geojson(lat: float, lng: float, spread_distance: float, direction: float) -> Dict[str, Any]:
    """Génère un GeoJSON représentant la zone de propagation"""
    # Convertir la direction en radians
    direction_rad = math.radians(direction)
    
    # Créer un polygone elliptique dans la direction du vent
    num_points = 32
    points = []
    
    for i in range(num_points):
        angle = (2 * math.pi * i) / num_points
        # Forme elliptique (plus long dans la direction du vent)
        r = spread_distance / 111.0  # Conversion km en degrés (approximatif)
        
        # Ajuster le rayon selon l'angle par rapport à la direction du vent
        angle_diff = abs(angle - direction_rad)
        if angle_diff > math.pi:
            angle_diff = 2 * math.pi - angle_diff
        
        # Rayon plus grand dans la direction du vent
        if angle_diff < math.pi / 4:
            r *= 1.5
        else:
            r *= 0.7
        
        point_lng = lng + r * math.cos(angle)
        point_lat = lat + r * math.sin(angle)
        points.append([point_lng, point_lat])
    
    # Fermer le polygone
    points.append(points[0])
    
    return {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [lng, lat]
                },
                "properties": {
                    "name": "Fire Origin"
                }
            },
            {
                "type": "Feature",
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [points]
                },
                "properties": {
                    "name": "Predicted Spread Area"
                }
            }
        ]
    }


def predict_fire_spread(fire_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Prédit la propagation d'un feu de forêt
    
    Args:
        fire_data: Dictionnaire contenant:
            - lat: Latitude
            - lng: Longitude
            - brightness: Intensité du feu (optionnel, défaut: 350)
    
    Returns:
        Dictionnaire avec les prédictions et données environnementales
    """
    lat = fire_data.get("lat")
    lng = fire_data.get("lng")
    brightness = fire_data.get("brightness", 350)
    
    # Note: L'API NASA FIRMS est disponible dans backend/utils/nasa_api.py
    # mais n'est pas encore intégrée ici. Elle peut être utilisée pour:
    # - Récupérer les feux actifs à proximité
    # - Vérifier si un feu existe déjà à cette position
    # Pour l'instant, on utilise seulement Open-Meteo pour les données météo
    
    # Récupérer les données météorologiques
    weather = get_weather_data(lat, lng)
    
    # Calculer les facteurs de risque
    risk_factors = calculate_fire_risk(weather, brightness)
    
    # Calculer la direction et distance de propagation
    spread_info = calculate_spread_direction(weather["wind_direction"], weather["wind_speed"])
    
    # Déterminer si le feu va se propager
    will_spread = risk_factors["spread_probability"] > 0.5
    
    # Calculer le ratio de propagation
    spread_ratio = risk_factors["spread_probability"]
    
    # Générer le GeoJSON
    geojson = generate_geojson(
        lat, 
        lng, 
        spread_info["spread_distance_km"], 
        spread_info["spread_direction"]
    )
    
    # Préparer les données environnementales
    environmental_data = {
        "temperature": weather["temperature"],
        "humidity": weather["humidity"],
        "wind_speed": weather["wind_speed"],
        "wind_direction": weather["wind_direction"],
        "elevation": weather["elevation"],
        "drought": risk_factors["drought"],
        "vegetation": risk_factors["vegetation"]
    }
    
    return {
        "will_spread": will_spread,
        "spread_probability": risk_factors["spread_probability"],
        "spread_ratio": spread_ratio,
        "spread_direction": spread_info["spread_direction"],
        "spread_distance_km": spread_info["spread_distance_km"],
        "environmental_data": environmental_data,
        "geojson": geojson
    }


