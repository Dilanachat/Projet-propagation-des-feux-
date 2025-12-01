import streamlit as st
import requests
import pydeck as pdk
import pandas as pd

# Configuration
st.set_page_config(
    page_title="🔥 Fire Prediction System",
    page_icon="🔥",
    layout="wide"
)

API_URL = "http://localhost:8000"

# Titre
st.title("🔥 Système de Prédiction de Propagation des Feux")
st.markdown("---")

# Sidebar pour les paramètres
with st.sidebar:
    st.header("📍 Recherche de Zone")
    lat = st.number_input("Latitude", value=34.05, format="%.4f")
    lng = st.number_input("Longitude", value=-118.25, format="%.4f")
    radius = st.slider("Rayon de recherche (degrés)", 0.1, 2.0, 0.5, 0.1)
    
    st.markdown("---")
    st.header("🔮 Prédiction")
    brightness = st.slider("Intensité (brightness)", 300, 500, 360)
    
    search_button = st.button("🔍 Rechercher les Feux Actifs", use_container_width=True, type="primary")
    predict_button = st.button("🔮 Prédire la Propagation", use_container_width=True)

# Colonnes principales
col1, col2 = st.columns([2, 1])

# Initialiser la session state
if "fires_data" not in st.session_state:
    st.session_state.fires_data = None
if "selected_fire" not in st.session_state:
    st.session_state.selected_fire = None

# Recherche des feux actifs
if search_button:
    with st.spinner("🔍 Recherche des feux actifs via NASA FIRMS..."):
        try:
            response = requests.get(
                f"{API_URL}/api/fire/active",
                params={"lat": lat, "lng": lng, "radius": radius, "days": 1},
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                st.session_state.fires_data = data
                st.success(f"✅ {data['count']} feu(x) actif(s) trouvé(s) dans la zone")
            else:
                st.error(f"Erreur API: {response.status_code}")
                st.session_state.fires_data = None
        except Exception as e:
            st.error(f"Erreur: {str(e)}")
            st.session_state.fires_data = None

# Affichage de la carte avec les feux actifs
with col1:
    st.subheader("🗺️ Carte des Feux Actifs")
    
    # Préparer les données pour la carte
    if st.session_state.fires_data and st.session_state.fires_data["count"] > 0:
        fires = st.session_state.fires_data["fires"]
        
        # Créer les layers pour la carte
        fire_points = []
        for fire in fires:
            fire_points.append({
                "position": [fire["lng"], fire["lat"]],
                "brightness": fire["brightness"],
                "color": [255, min(255, int(fire["brightness"] - 200)), 0, 200]
            })
        
        # Layer des feux actifs
        fires_layer = pdk.Layer(
            "ScatterplotLayer",
            data=fire_points,
            get_position="position",
            get_color="color",
            get_radius=300,
            pickable=True,
            radius_min_pixels=5,
            radius_max_pixels=20
        )
        
        # Point central (zone de recherche)
        center_layer = pdk.Layer(
            "ScatterplotLayer",
            data=[{"position": [lng, lat]}],
            get_position="position",
            get_color=[0, 0, 255, 200],
            get_radius=500,
            pickable=True
        )
        
        # Cercle de recherche
        circle_points = []
        import math
        for i in range(64):
            angle = (2 * math.pi * i) / 64
            circle_lat = lat + radius * math.sin(angle)
            circle_lng = lng + radius * math.cos(angle)
            circle_points.append([circle_lng, circle_lat])
        circle_points.append(circle_points[0])  # Fermer le cercle
        
        circle_layer = pdk.Layer(
            "PathLayer",
            data=[{"path": circle_points}],
            get_path="path",
            get_color=[255, 0, 0, 100],
            width_min_pixels=2
        )
        
        # Vue
        view_state = pdk.ViewState(
            latitude=lat,
            longitude=lng,
            zoom=8 if radius > 1 else 10,
            pitch=0
        )
        
        # Rendu
        r = pdk.Deck(
            layers=[circle_layer, center_layer, fires_layer],
            initial_view_state=view_state,
            map_style="road",
            tooltip={
                "html": "<b>Feu Actif</b><br/>Brightness: {brightness}<br/>Lat: {position[1]:.4f}, Lng: {position[0]:.4f}",
                "style": {"color": "white"}
            }
        )
        
        st.pydeck_chart(r)
        
        # Liste des feux trouvés
        st.markdown("### 🔥 Feux Actifs Trouvés")
        for idx, fire in enumerate(fires[:10]):  # Limiter à 10 pour l'affichage
            with st.expander(f"Feu #{idx+1} - Brightness: {fire['brightness']:.0f}"):
                st.write(f"**Coordonnées:** {fire['lat']:.4f}, {fire['lng']:.4f}")
                st.write(f"**Date:** {fire.get('date', 'N/A')}")
                if st.button(f"Prédire ce feu", key=f"predict_{idx}"):
                    st.session_state.selected_fire = fire
                    predict_button = True
    else:
        # Carte par défaut
        view_state = pdk.ViewState(
            latitude=lat,
            longitude=lng,
            zoom=10,
            pitch=0
        )
        
        center_layer = pdk.Layer(
            "ScatterplotLayer",
            data=[{"position": [lng, lat]}],
            get_position="position",
            get_color=[0, 0, 255, 200],
            get_radius=500,
            pickable=True
        )
        
        r = pdk.Deck(
            layers=[center_layer],
            initial_view_state=view_state,
            map_style="road"
        )
        
        st.pydeck_chart(r)
        st.info("👈 Cliquez sur 'Rechercher les Feux Actifs' pour voir les feux dans cette zone")

# Prédiction de propagation
if predict_button or st.session_state.selected_fire:
    with st.spinner("Prédiction en cours..."):
        try:
            # Utiliser le feu sélectionné ou les coordonnées manuelles
            if st.session_state.selected_fire:
                fire_data = st.session_state.selected_fire
                lat_pred = fire_data["lat"]
                lng_pred = fire_data["lng"]
                brightness_pred = fire_data["brightness"]
            else:
                lat_pred = lat
                lng_pred = lng
                brightness_pred = brightness
            
            # Appel API
            response = requests.post(
                f"{API_URL}/api/fire/predict",
                json={"lat": lat_pred, "lng": lng_pred, "brightness": brightness_pred}
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Affichage des résultats
                with col2:
                    st.subheader("📊 Résultats de Prédiction")
                    
                    if st.session_state.selected_fire:
                        st.info(f"📍 Feu sélectionné: {lat_pred:.4f}, {lng_pred:.4f}")
                    
                    # Métriques principales
                    st.metric("🔥 Propagation", 
                             "OUI" if data["will_spread"] else "NON")
                    st.metric("📈 Probabilité", 
                             f"{data['spread_probability']:.2%}")
                    st.metric("📏 Distance", 
                             f"{data['spread_distance_km']:.2f} km")
                    st.metric("🧭 Direction", 
                             f"{data['spread_direction']:.0f}°")
                    
                    st.markdown("---")
                    
                    # Données environnementales
                    st.subheader("🌡️ Données Environnementales")
                    env_data = data["environmental_data"]
                    st.write(f"**Température:** {env_data['temperature']:.1f}°C")
                    st.write(f"**Humidité:** {env_data['humidity']:.1f}%")
                    st.write(f"**Vent:** {env_data['wind_speed']:.1f} km/h")
                    st.write(f"**Élévation:** {env_data['elevation']:.0f}m")
                    st.write(f"**Sécheresse:** {env_data['drought']:.2f}")
                    st.write(f"**Végétation:** {env_data['vegetation']:.2f}")
                
                # Carte de propagation
                with col1:
                    st.subheader("🗺️ Visualisation de la Propagation")
                    
                    # Extraire le polygone
                    geojson = data["geojson"]
                    polygon_coords = geojson["features"][1]["geometry"]["coordinates"][0]
                    
                    # Créer le layer de propagation
                    propagation_layer = pdk.Layer(
                        "PolygonLayer",
                        data=[{"polygon": polygon_coords}],
                        get_polygon="polygon",
                        get_fill_color=[255, 140, 0, 100],
                        get_line_color=[255, 0, 0, 255],
                        line_width_min_pixels=2,
                        pickable=True
                    )
                    
                    # Point d'origine
                    origin_layer = pdk.Layer(
                        "ScatterplotLayer",
                        data=[{"position": [lng_pred, lat_pred]}],
                        get_position="position",
                        get_color=[255, 0, 0, 255],
                        get_radius=300,
                        pickable=True
                    )
                    
                    # Vue
                    view_state = pdk.ViewState(
                        latitude=lat_pred,
                        longitude=lng_pred,
                        zoom=11,
                        pitch=0
                    )
                    
                    # Rendu
                    r = pdk.Deck(
                        layers=[propagation_layer, origin_layer],
                        initial_view_state=view_state,
                        map_style="road"
                    )
                    
                    st.pydeck_chart(r)
                
                st.success("✅ Prédiction réussie !")
                st.session_state.selected_fire = None  # Réinitialiser
                
            else:
                st.error(f"Erreur API: {response.status_code}")
                
        except Exception as e:
            st.error(f"Erreur: {str(e)}")
