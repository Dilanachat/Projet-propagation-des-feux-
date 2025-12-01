from fastapi import APIRouter, HTTPException
import requests

router = APIRouter()

@router.get("/current")
async def get_current_weather(lat: float, lng: float):
    """Récupérer les données météo actuelles"""
    try:
        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lng}&current=temperature_2m,relative_humidity_2m,wind_speed_10m,wind_direction_10m"
        response = requests.get(url, timeout=5)
        return response.json()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/elevation")
async def get_elevation(lat: float, lng: float):
    """Récupérer l'élévation"""
    try:
        url = f"https://api.open-meteo.com/v1/elevation?latitude={lat}&longitude={lng}"
        response = requests.get(url, timeout=5)
        return response.json()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

