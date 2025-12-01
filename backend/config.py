import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # API Keys
    NASA_API_KEY = os.getenv("NASA_API_KEY", "")
    
    # Paths
    MODEL_DIR = "ml/models"
    DATA_DIR = "data"
    
    # API Settings
    API_HOST = os.getenv("API_HOST", "0.0.0.0")
    API_PORT = int(os.getenv("API_PORT", 8000))

settings = Settings()

