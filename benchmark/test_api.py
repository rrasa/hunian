import joblib
from fastapi.testclient import TestClient
from .api import app, ARTIFACT
from .train import FIELDS, split
import pandas as pd

HOME = dict(district="Wiyung", land_m2=100, building_m2=120, bedrooms=3, bathrooms=2)


def test_group_split():
    x = pd.DataFrame([dict(HOME, land_m2=i) for i in range(1, 25)] * 2)
    train, test, _ = split(x)
    assert set(x.iloc[train].land_m2).isdisjoint(x.iloc[test].land_m2)
    assert len(train) + len(test) == len(x)


def test_predictions():
    with TestClient(app) as client:
        assert client.get("/health").json()["status"] == "ready"
        assert "Wiyung" in client.get("/districts").json()
        model = joblib.load(ARTIFACT)["model"]
        expected = model.predict(pd.DataFrame([HOME], columns=FIELDS))[0]
        response = client.post("/predict", json=HOME)
        assert response.status_code == 200
        assert response.json()["asking_price_idr"] == round(expected * 1e6)
        for extra in [{"land_m2": -1}, {"bedrooms": 2.6}, {"district": "Unknown"}, {"price": 1}]:
            assert client.post("/predict", json={**HOME, **extra}).status_code == 422

