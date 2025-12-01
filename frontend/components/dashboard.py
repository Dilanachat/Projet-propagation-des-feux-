"""
Composant dashboard pour Streamlit
"""
import streamlit as st

def display_prediction_results(data: dict):
    """
    Affiche les résultats de prédiction dans un dashboard
    
    Args:
        data: Données de prédiction
    """
    st.subheader("📊 Résultats de Prédiction")
    
    # Métriques principales
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("🔥 Propagation", "OUI" if data["will_spread"] else "NON")
    
    with col2:
        st.metric("📈 Probabilité", f"{data['spread_probability']:.2%}")
    
    with col3:
        st.metric("📏 Distance", f"{data['spread_distance_km']:.2f} km")
    
    with col4:
        st.metric("🧭 Direction", f"{data['spread_direction']:.0f}°")
    
    st.markdown("---")
    
    # Données environnementales
    st.subheader("🌡️ Données Environnementales")
    env_data = data["environmental_data"]
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write(f"**Température:** {env_data['temperature']:.1f}°C")
        st.write(f"**Humidité:** {env_data['humidity']:.1f}%")
        st.write(f"**Vent:** {env_data['wind_speed']:.1f} km/h")
    
    with col2:
        st.write(f"**Élévation:** {env_data['elevation']:.0f}m")
        st.write(f"**Sécheresse:** {env_data['drought']:.2f}")
        st.write(f"**Végétation:** {env_data['vegetation']:.2f}")


