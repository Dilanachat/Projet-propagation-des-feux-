"""
Entraînement simple du modèle
"""
from sklearn.ensemble import RandomForestClassifier
import joblib
from pathlib import Path

def train_model():
    """Entraîne un modèle simple"""
    # TODO: Implémenter l'entraînement avec des données réelles
    model = RandomForestClassifier(n_estimators=50, random_state=42)
    
    model_dir = Path("ml/models")
    model_dir.mkdir(parents=True, exist_ok=True)
    
    print("Modèle simple créé (nécessite des données pour l'entraînement)")

if __name__ == "__main__":
    train_model()


