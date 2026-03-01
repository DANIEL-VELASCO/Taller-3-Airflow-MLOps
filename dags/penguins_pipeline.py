from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime

import pandas as pd
from sqlalchemy import create_engine
import joblib
import os

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score


# ==========================
# Configuración
# ==========================
DB_CONN = "mysql+pymysql://root:root@mysql_data:3306/penguins_db"
DATA_PATH = "/opt/airflow/data/penguins_lter.csv"
MODEL_PATH = "/opt/airflow/models/penguins_species_model.pkl"

engine = create_engine(DB_CONN)


# =====================================================
# 1️⃣ Borrar contenido base de datos
# =====================================================
def clear_database():
    with engine.connect() as conn:
        conn.execute("DROP TABLE IF EXISTS penguins_raw")
        conn.execute("DROP TABLE IF EXISTS penguins_processed")
    print("✔ Tablas eliminadas correctamente")


# =====================================================
# 2️⃣ Cargar datos SIN preprocesamiento
# =====================================================
def load_raw_data():
    df = pd.read_csv(DATA_PATH)
    df.to_sql("penguins_raw", engine, if_exists="replace", index=False)
    print("✔ Datos crudos cargados a MySQL")


# =====================================================
# 3️⃣ Preprocesamiento (desde la BD)
# =====================================================
def preprocess_data():

    df = pd.read_sql("SELECT * FROM penguins_raw", engine)

    # --- Limpieza ---
    cols_to_drop = [
        "studyName",
        "Sample Number",
        "Region",
        "Stage",
        "Individual ID",
        "Date Egg",
        "Comments"
    ]

    df = df.drop(columns=cols_to_drop)
    df = df.dropna()

    # --- Feature Engineering ---
    df["Culmen Ratio"] = (
        df["Culmen Length (mm)"] / df["Culmen Depth (mm)"]
    )

    # Guardar datos preprocesados en MySQL
    df.to_sql("penguins_processed", engine, if_exists="replace", index=False)

    print("✔ Datos preprocesados guardados en la base de datos")


# =====================================================
# 4️⃣ Entrenamiento usando datos PREPROCESADOS de la BD
# =====================================================
def train_model():

    df = pd.read_sql("SELECT * FROM penguins_processed", engine)

    # Variables
    X = df.drop("Species", axis=1)
    y = df["Species"]

    NUMERIC_FEATURES = [
        "Culmen Length (mm)",
        "Culmen Depth (mm)",
        "Flipper Length (mm)",
        "Body Mass (g)",
        "Delta 15 N (o/oo)",
        "Delta 13 C (o/oo)",
        "Culmen Ratio"
    ]

    CATEGORICAL_FEATURES = [
        "Island",
        "Sex",
        "Clutch Completion"
    ]

    # Preprocesador
    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), NUMERIC_FEATURES),
            (
                "cat",
                OneHotEncoder(drop="first", handle_unknown="ignore"),
                CATEGORICAL_FEATURES
            )
        ]
    )

    model = RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        class_weight="balanced"
    )

    pipeline = Pipeline(
        steps=[
            ("preprocessing", preprocessor),
            ("model", model)
        ]
    )

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y
    )

    pipeline.fit(X_train, y_train)

    # Evaluación simple
    acc = accuracy_score(y_test, pipeline.predict(X_test))
    print(f"✔ Accuracy del modelo: {acc:.4f}")

    # Guardar modelo
    joblib.dump(pipeline, MODEL_PATH)
    print("✔ Modelo guardado correctamente")


# =====================================================
# DAG
# =====================================================
with DAG(
    dag_id="penguins_pipeline",
    description="Pipeline Penguins completo usando MySQL y Airflow",
    start_date=datetime(2024, 1, 1),
    schedule_interval="@once",
    catchup=False,
) as dag:

    t1 = PythonOperator(
        task_id="clear_database",
        python_callable=clear_database
    )

    t2 = PythonOperator(
        task_id="load_raw_data",
        python_callable=load_raw_data
    )

    t3 = PythonOperator(
        task_id="preprocess_data",
        python_callable=preprocess_data
    )

    t4 = PythonOperator(
        task_id="train_model",
        python_callable=train_model
    )

    t1 >> t2 >> t3 >> t4