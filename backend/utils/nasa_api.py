"""
Intégration avec l'API NASA FIRMS pour récupérer les données d'incendies actifs
"""
import httpx
from typing import Optional, List, Dict
from backend.config import settings


async def get_active_fires(
    bbox: Optional[str] = None,
    limit: int = 100,
    days: int = 1
) -> List[Dict]:
    """
    Récupère les incendies actifs depuis NASA FIRMS
    
    Args:
        bbox: Bounding box au format "min_lon,min_lat,max_lon,max_lat"
        limit: Nombre maximum de résultats
        days: Nombre de jours de données à récupérer
    
    Returns:
        Liste des incendies actifs
    """
    # Utiliser l'endpoint area qui fonctionne avec bbox (même sans clé pour certaines zones)
    # Si une clé API est configurée, on l'utilisera
    base_url = "https://firms.modaps.eosdis.nasa.gov/api/area/csv"
    
    params = {
        "days": days,
        "limit": limit
    }
    
    if settings.NASA_API_KEY:
        params["api_key"] = settings.NASA_API_KEY
    
    if bbox:
        # Parser le bbox et l'ajouter aux paramètres
        coords = bbox.split(",")
        if len(coords) == 4:
            params["bbox"] = bbox
    else:
        # Si pas de bbox, utiliser l'endpoint country (mais moins précis)
        base_url = "https://firms.modaps.eosdis.nasa.gov/api/country/csv"
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(base_url, params=params, timeout=30.0)
            response.raise_for_status()
            
            # Parser la réponse CSV
            import csv
            import io
            fires = []
            
            # Utiliser le module csv pour un parsing correct
            csv_reader = csv.DictReader(io.StringIO(response.text))
            for row in csv_reader:
                fires.append(dict(row))
            
            return fires[:limit]
    except httpx.HTTPError as e:
        raise Exception(f"Erreur lors de la récupération des données NASA FIRMS: {str(e)}")


async def get_fire_history(
    latitude: float,
    longitude: float,
    radius: float = 0.1
) -> List[Dict]:
    """
    Récupère l'historique des incendies pour une zone donnée
    
    Args:
        latitude: Latitude du centre
        longitude: Longitude du centre
        radius: Rayon de recherche en degrés
    
    Returns:
        Liste des incendies historiques
    """
    # Calculer le bbox
    min_lon = longitude - radius
    max_lon = longitude + radius
    min_lat = latitude - radius
    max_lat = latitude + radius
    
    bbox = f"{min_lon},{min_lat},{max_lon},{max_lat}"
    
    return await get_active_fires(bbox=bbox, days=30, limit=1000)


