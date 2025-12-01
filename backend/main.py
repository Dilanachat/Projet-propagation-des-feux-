from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.fire_routes import router as fire_router
from api.weather_routes import router as weather_router

app = FastAPI(
    title="Fire Prediction API",
    description="API pour la prédiction de propagation des feux",
    version="1.0.0"
)

# CORS pour Streamlit
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(fire_router, prefix="/api/fire", tags=["Fire"])
app.include_router(weather_router, prefix="/api/weather", tags=["Weather"])

@app.get("/")
async def root():
    return {"message": "Fire Prediction API is running", "status": "OK"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

