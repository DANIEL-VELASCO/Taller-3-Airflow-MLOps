# 🐧 Taller 3 – Pipeline MLOps con Airflow, MySQL y FastAPI

## 📌 Descripción

Este proyecto implementa un pipeline completo de Machine Learning orquestado con Airflow, utilizando MySQL para almacenamiento y FastAPI para inferencia.  
Toda la arquitectura se encuentra definida en un único archivo `docker-compose.yaml`.

El sistema realiza automáticamente:

- Limpieza de base de datos
- Carga de datos crudos
- Preprocesamiento
- Entrenamiento de modelo
- Exposición de API para inferencia

---

# 🏗️ Arquitectura

El entorno está compuesto por los siguientes servicios definidos en `docker-compose.yaml`:

- **mysql_data** → Base de datos de negocio (`penguins_db`)
- **mysql_airflow** → Base de datos de metadatos (`airflow_db`)
- **airflow-init**
- **airflow-webserver**
- **airflow-scheduler**
- **api** → Servicio de inferencia con FastAPI

Todos los servicios se ejecutan dentro del mismo entorno Docker Compose.

---

# 📂 Estructura del Proyecto

```
Taller-3-Airflow-MLOps/
│
├── api/
│   ├── main.py
│   └── Dockerfile
│
├── dags/
│   └── penguins_pipeline.py
│
├── data/
│   └── penguins.csv
│
├── models/
│
├── images/
│   ├── docker_compose_ps.png
│   ├── airflow_dag_success.png
│   ├── mysql_tables.png
│   ├── raw_data_table.png
│   ├── processed_data_table.png
│   ├── model_file.png
│   └── swagger_prediction.png
│
├── docker-compose.yaml
├── Dockerfile.airflow
├── requirements.txt
└── README.md
```

---

# 🐳 Ejecución del entorno

## 1️⃣ Clonar el repositorio

```bash
git clone https://github.com/DANIEL-VELASCO/Taller-3-Airflow-MLOps.git
cd Taller-3-Airflow-MLOps
```

## 2️⃣ Levantar los servicios

```bash
docker compose up -d
```

## 3️⃣ Verificar estado de contenedores

```bash
docker compose ps
```

### Evidencia

![Docker Compose](./images/docker_compose_ps.png)

---

# 🗄️ Bases de Datos

## Base de datos de datos

- Host: `localhost`
- Puerto: `3307`
- Base: `penguins_db`

Tablas creadas:

- `penguins_raw`
- `penguins_processed`

### Evidencia

![MySQL Tables](./images/mysql_tables.png)

---

## Base de datos de metadatos de Airflow

- Host: `localhost`
- Puerto: `3308`
- Base: `airflow_db`

Almacena información de ejecución de DAGs, tareas y estados del orquestador.

---

# 🔄 DAG Implementado

DAG: `penguins_pipeline`

Tareas:

1. `clear_database`
2. `load_raw_data`
3. `preprocess_data`
4. `train_model`

### Evidencia

![Airflow DAG](./images/airflow_dag_success.png)

---

# 📥 Carga de Datos Crudos

Los datos originales del dataset Penguins se almacenan en la tabla:

`penguins_raw`

### Evidencia

![Raw Data](./images/raw_data_table.png)

---

# 🧪 Preprocesamiento

Los datos transformados se almacenan en:

`penguins_processed`

### Evidencia

![Processed Data](./images/processed_data_table.png)

---

# 🤖 Entrenamiento del Modelo

El modelo es entrenado utilizando los datos almacenados en `penguins_processed` y se guarda como archivo `.pkl` en el volumen compartido `/models`.

### Evidencia

![Model File](./images/model_file.png)

---

# 🚀 API de Inferencia

Disponible en:

http://localhost:8000/docs

Ejemplo de entrada:

```json
{
  "culmen_length_mm": 39.1,
  "culmen_depth_mm": 18.7,
  "flipper_length_mm": 181,
  "body_mass_g": 3750,
  "delta_15_n": 8.5,
  "delta_13_c": -25.8,
  "island": "Torgersen",
  "sex": "male",
  "clutch_completion": "Yes"
}
```

Respuesta:

```json
{
  "predicted_species": "Adelie Penguin (Pygoscelis adeliae)"
}
```

### Evidencia

![Swagger Prediction](./images/swagger_prediction.png)

---

# 🏁 Resultado

Se implementó un pipeline MLOps completamente funcional que integra:

- Orquestación con Airflow
- Persistencia en MySQL
- Transformación de datos
- Entrenamiento automatizado
- Servicio de inferencia desacoplado
- Integración total mediante Docker Compose