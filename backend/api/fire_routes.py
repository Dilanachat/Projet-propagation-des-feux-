from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from ml.predict_spread import predict_fire_spread
from backend.utils.nasa_api import get_active_fires

router = APIRouter()

class FireData(BaseModel):
    lat: float
    lng: float
    brightness: float = 350

class PredictionResponse(BaseModel):
    will_spread: bool
    spread_probability: float
    spread_ratio: float
    spread_direction: float
    spread_distance_km: float
    environmental_data: dict
    geojson: dict

@router.post("/predict", response_model=PredictionResponse)
async def predict_spread(fire: FireData):
    """Prédire la propagation du feu"""
    try:
        result = predict_fire_spread(fire.dict())
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/active")
async def get_active_fires_around(
    lat: float,
    lng: float,
    radius: float = 0.5,  # Rayon en degrés (environ 55 km)
    days: int = 1
):
    """
    Récupère les feux actifs autour d'une zone donnée depuis NASA FIRMS
    
    Args:
        lat: Latitude du centre
        lng: Longitude du centre
        radius: Rayon de recherche en degrés (défaut: 0.5 = ~55 km)
        days: Nombre de jours de données (défaut: 1)
    """
    try:
        # Calculer le bounding box
        min_lon = lng - radius
        max_lon = lng + radius
        min_lat = lat - radius
        max_lat = lat + radius
        
        bbox = f"{min_lon},{min_lat},{max_lon},{max_lat}"
        
        # Récupérer les feux actifs
        fires = await get_active_fires(bbox=bbox, limit=100, days=days)
        
        # Formater les données pour le frontend
        formatted_fires = []
        for fire in fires:
            try:
                formatted_fires.append({
                    "lat": float(fire.get("latitude", fire.get("lat", 0))),
                    "lng": float(fire.get("longitude", fire.get("lon", fire.get("lng", 0)))),
                    "brightness": float(fire.get("brightness", fire.get("bright_ti4", 350))),
                    "date": fire.get("acq_date", ""),
                    "time": fire.get("acq_time", ""),
                    "confidence": fire.get("confidence", "n/a")
                })
            except (ValueError, KeyError):
                continue
        
        return {
            "fires": formatted_fires,
            "count": len(formatted_fires),
            "center": {"lat": lat, "lng": lng},
            "radius": radius
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/test")
async def test_prediction():
    """Endpoint de test avec données par défaut"""
    test_data = {
        "lat": 34.05,
        "lng": -118.25,
        "brightness": 360
    }
    result = predict_fire_spread(test_data)
    return result

