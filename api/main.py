from fastapi import FastAPI
from pydantic import BaseModel
import joblib
import pandas as pd

MODEL_PATH = "/models/penguins_species_model.pkl"

app = FastAPI()

# Cargar modelo al iniciar
model = joblib.load(MODEL_PATH)


@app.get("/")
def root():
    return {"message": "API funcionando correctamente"}


class PenguinInput(BaseModel):
    culmen_length_mm: float
    culmen_depth_mm: float
    flipper_length_mm: float
    body_mass_g: float
    delta_15_n: float
    delta_13_c: float
    island: str
    sex: str
    clutch_completion: str


@app.post("/predict")
def predict(data: PenguinInput):

    df = pd.DataFrame([{
        "Culmen Length (mm)": data.culmen_length_mm,
        "Culmen Depth (mm)": data.culmen_depth_mm,
        "Flipper Length (mm)": data.flipper_length_mm,
        "Body Mass (g)": data.body_mass_g,
        "Delta 15 N (o/oo)": data.delta_15_n,
        "Delta 13 C (o/oo)": data.delta_13_c,
        "Island": data.island,
        "Sex": data.sex,
        "Clutch Completion": data.clutch_completion,
        "Culmen Ratio": data.culmen_length_mm / data.culmen_depth_mm
    }])

    prediction = model.predict(df)[0]

    return {"predicted_species": prediction}