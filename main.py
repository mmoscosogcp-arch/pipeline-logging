from fastapi import FastAPI
from sqlalchemy import create_engine
from fastapi import Query
import pandas as pd


app = FastAPI(
    title="API de ventas",
    description="API para subir el trabajo"
)


@app.get("/")
def root():
    """Verifica que la API esté corriendo."""
    return {"mensaje": "API de ventas funcionando"}


@app.get("/resumen")
def get_resumen():
    """Retorna los datos de la última corrida del ETL."""
    engine = create_engine("sqlite:///ventas.db")
    df = pd.read_sql(
        "SELECT * FROM resumen ORDER BY timestamp DESC LIMIT 1", engine)
    return df.to_dict(orient="records")[0]


@app.get("/top-productos")
def get_top_productos(n: int = Query(1, ge=1, le=50)):
    """Retorna los N productos más vendidos. n debe estar entre 1 y 50."""
    engine = create_engine("sqlite:///ventas.db")
    df = pd.read_sql(
        f"SELECT * FROM top_productos ORDER BY total DESC LIMIT {n}", engine)
    return df.to_dict(orient="records")
