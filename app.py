from fastapi import FastAPI, HTTPException
from sklearn.datasets import load_wine
import joblib
import redis
import os

app = FastAPI()

model = joblib.load('model.joblib')
wine = load_wine()
feature_names = list(wine.feature_names)

redis_host = os.environ.get('REDIS_HOST', 'redis')
redis_port = int(os.environ.get('REDIS_PORT', 6379))
r = redis.Redis(host=redis_host, port=redis_port, decode_responses=True)

@app.get("/")
def root():
    return {"message": "Wine classification API"}

@app.post("/predict")
def predict(data: dict):
    if "features" not in data:
        raise HTTPException(status_code=400, detail="Brak wymaganej wartosci 'features'")

    features = data["features"]

    if not isinstance(features, list):
        raise HTTPException(status_code=400, detail="'features' musi byc lista")

    if len(features) != len(feature_names):
        raise HTTPException(
            status_code=400,
            detail=f"Oczekiwano {len(feature_names)} cech, otrzymano {len(features)}"
        )

    try:
        features = [float(x) for x in features]
    except (ValueError, TypeError):
        raise HTTPException(status_code=400, detail="Wszystkie cechy musza byc liczbami")

    prediction = model.predict([features])

    try:
        count = r.incr('predictions_count')
    except redis.exceptions.ConnectionError:
        count = None

    return {"prediction": int(prediction[0]), "predictions_count": count}

@app.get("/info")
def info():
    return {
        "model_type": type(model).__name__,
        "n_features": len(feature_names),
        "feature_names": feature_names,
        "classes": [int(c) for c in model.classes_]
    }

@app.get("/health")
def health():
    return {"status": "ok"}