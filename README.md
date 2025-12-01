# 🔥 Fire Prediction System

Système de prédiction et de suivi des incendies de forêt utilisant l'apprentissage automatique et les données en temps réel.

## 📋 Description

Ce projet combine des modèles de machine learning pour prédire la propagation des incendies avec des données en temps réel provenant de:
- **NASA FIRMS**: Données satellitaires d'incendies actifs
- **Open-Meteo**: Données météorologiques

## 🏗️ Architecture

```
Fire-Prediction-System/
├── backend/          # API FastAPI
├── frontend/         # Interface Streamlit
├── data/            # Données et modèles
└── tests/           # Tests unitaires
```

## 🚀 Installation

1. Cloner le repository
2. Installer les dépendances:
```bash
pip install -r requirements.txt
```

3. Configurer les variables d'environnement:
```bash
cp .env.example .env
# Éditer .env avec vos clés API
```

4. Entraîner les modèles (optionnel):
```bash
python backend/ml/train_classifier_advanced.py
python backend/ml/train_regressor_advanced.py
```

## 🎯 Utilisation

### Backend API
```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Ou depuis la racine:
```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Streamlit
```bash
cd frontend
streamlit run streamlit_app.py
```

Ou depuis la racine:
```bash
streamlit run frontend/streamlit_app.py
```

## 📚 Documentation API

Une fois le serveur lancé, accédez à:
- API Documentation: http://localhost:8000/docs
- Alternative: http://localhost:8000/redoc

## 🔑 Variables d'environnement

Créer un fichier `.env` à la racine du projet (voir `.env.example`):

- `NASA_API_KEY`: Clé API NASA FIRMS (optionnel)
- `API_HOST`: Host du serveur (défaut: 0.0.0.0)
- `API_PORT`: Port du serveur (défaut: 8000)

## 📝 License

MIT

