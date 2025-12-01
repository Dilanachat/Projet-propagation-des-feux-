"""
Composant de carte interactive pour Streamlit
"""
import pydeck as pdk
import streamlit as st

def create_fire_map(lat: float, lng: float, geojson: dict):
    """
    Crée une carte interactive avec Pydeck
    
    Args:
        lat: Latitude
        lng: Longitude
        geojson: Données GeoJSON de la propagation
    """
    # Extraire le polygone
    polygon_coords = geojson["features"][1]["geometry"]["coordinates"][0]
    
    # Créer le layer de polygone
    polygon_layer = pdk.Layer(
        "PolygonLayer",
        data=[{"polygon": polygon_coords}],
        get_polygon="polygon",
        get_fill_color=[255, 140, 0, 100],
        get_line_color=[255, 0, 0, 255],
        line_width_min_pixels=2,
        pickable=True
    )
    
    # Point d'origine du feu
    point_layer = pdk.Layer(
        "ScatterplotLayer",
        data=[{"position": [lng, lat]}],
        get_position="position",
        get_color=[255, 0, 0, 255],
        get_radius=200,
        pickable=True
    )
    
    # Vue de la carte
    view_state = pdk.ViewState(
        latitude=lat,
        longitude=lng,
        zoom=11,
        pitch=0
    )
    
    # Rendu de la carte
    deck = pdk.Deck(
        layers=[polygon_layer, point_layer],
        initial_view_state=view_state,
        map_style="mapbox://styles/mapbox/satellite-streets-v11"
    )
    
    return deck


