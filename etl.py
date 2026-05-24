import time
import pandas as pd
import uuid
from datetime import datetime, timezone
from sqlalchemy import create_engine
import logging
from pythonjsonlogger import jsonlogger
import os


log = logging.getLogger("etl")
log.setLevel(logging.DEBUG)

formatter = jsonlogger.JsonFormatter(
    "%(asctime)s %(levelname)s %(message)s "
)
consola = logging.StreamHandler()
consola.setFormatter(formatter)
log.addHandler(consola)

archivo = logging.FileHandler("etl.log")
archivo.setFormatter(formatter)
log.addHandler(archivo)

CSV_PATH = "ventas_marzo.csv"
# CSV_PATH = "archivo_inexistente.csv"  # ---> FALLO EN EL EXTRAER

DB_PATH = "ventas.db"
# DB_PATH = "/ruta/inexistente/ventas.db"  # --> FALLO PARA EL CARGAR


def alerta_log(run_id, etapa, error):
    """
    Escribe una línea en alertas.log cuando una etapa del ETL falla.
    El formato es: [ALERTA] run_id=X etapa=Y timestamp=Z error=msg
    """
    timestamp = datetime.now(timezone.utc).isoformat()
    with open("alertas.log", "a") as f:
        f.write(
            f"[ALERTA] run_id={run_id} etapa={etapa} timestamp={timestamp} error={error}\n")


def extraer(path: str, run_id) -> pd.DataFrame:
    """
    Lee el CSV desde path y retorna un DataFrame.
    Loguea inicio y fin de la etapa. Si falla, registra el error
    en etl.log y alertas.log, luego relanza la excepción hacia run().
    """
    inicio = time.time()
    log.info("Etapa Inicio", extra={
        "Run_id": run_id, "Etapa": "extraer", "Duracion_ms": None, "Status": "OK"})
    try:
        df = pd.read_csv(path)
        termino = time.time()
        duracion_ms = (termino-inicio)*1000
        log.info("Etapa Fin", extra={
            "Run_id": run_id, "Etapa": "extraer", "Duracion_ms": duracion_ms, "Status": "OK"})
        return df
    except Exception as e:
        termino = time.time()
        duracion_ms = (termino-inicio)*1000
        log.error("Etapa Fin", extra={
            "Run_id": run_id, "Etapa": "extraer", "Duracion_ms": duracion_ms, "Status": "ERROR", "Error": str(e)})
        alerta_log(run_id, "extraer", str(e))
        raise


def transformar(df: pd.DataFrame, run_id) -> dict:
    """
    Calcula métricas globales y agrupa ventas por producto.
    Retorna un dict con 'resumen' (métricas) y 'top_productos' (DataFrame).
    Si falla, registra el error en etl.log y alertas.log, y relanza la excepción.
    """
    inicio = time.time()
    log.info("Etapa Inicio", extra={
        "Run_id": run_id, "Etapa": "transformar", "Duracion_ms": None, "Status": "OK"})
    try:
        resumen = {
            # "total_ventas": df["columna_falsa"].sum(), ---> FALLO PARA EL TRANSFORMAR
            "total_ventas": df["total"].sum(),
            "n_transacciones": len(df),
            "ticket_promedio": df["total"].mean(),
            "clientes_unicos": df["cliente_id"].nunique()
        }
        top_productos = df.groupby(["sku", "producto"])[
            "total"].sum().reset_index()
        termino = time.time()
        duracion_ms = (termino-inicio)*1000
        log.info("Etapa Fin", extra={
            "Run_id": run_id, "Etapa": "transformar", "Duracion_ms": duracion_ms, "Status": "OK"})
        return {
            "resumen": resumen,
            "top_productos": top_productos
        }
    except Exception as e:
        termino = time.time()
        duracion_ms = (termino-inicio)*1000
        log.error("Etapa Fin", extra={
            "Run_id": run_id, "Etapa": "transformar", "Duracion_ms": duracion_ms, "Status": "ERROR", "Error": str(e)})
        alerta_log(run_id, "transformar", str(e))
        raise


def cargar(resultado: dict, run_id, df_path=DB_PATH) -> str:
    """
    Guarda el resumen y top productos en ventas.db (SQLite).
    Agrega una fila nueva en cada corrida. Si falla por problemas
    de conexión o escritura, registra el error y relanza la excepción.
    """
    inicio = time.time()
    log.info("Etapa inicio", extra={
        "Run_id": run_id, "Etapa": "cargar", "Duracion_ms": None, "Status": "OK"})
    try:
        timestamp = datetime.now(timezone.utc).isoformat()
        engine = create_engine(f"sqlite:///{df_path}")
        df = pd.DataFrame(
            [{"run_id": run_id, "timestamp": timestamp, **resultado["resumen"]}])
        df.to_sql("resumen", engine, if_exists="append", index=False)
        df_top = resultado["top_productos"].copy()
        df_top["run_id"] = run_id
        df_top.to_sql("top_productos", engine,
                      if_exists="replace", index=False)
        termino = time.time()
        duracion_ms = (termino-inicio)*1000
        log.info("Etapa fin", extra={
            "Run_id": run_id, "Etapa": "cargar", "Duracion_ms": duracion_ms, "Status": "OK"})
        return run_id
    except Exception as e:
        termino = time.time()
        duracion_ms = (termino-inicio)*1000
        log.error("Etapa Fin", extra={
            "Run_id": run_id, "Etapa": "cargar", "Duracion_ms": duracion_ms, "Status": "ERROR", "Error": str(e)})
        alerta_log(run_id, "cargar", str(e))
        raise


def run():
    """
    Orquesta las tres etapas del ETL (extraer, transformar, cargar).
    Genera un run_id único por corrida y lo pasa a cada etapa para
    mantener trazabilidad en los logs. Si cualquier etapa falla,
    registra el error en etl.log y alertas.log.
    """
    inicio = time.time()
    run_id = uuid.uuid4().hex[:8]
    if not os.path.exists("alertas.log"):
        open("alertas.log", "w").close()
    try:
        df = extraer(CSV_PATH, run_id)
        resultado = transformar(df, run_id)
        cargar(resultado, run_id)
    except Exception as e:
        termino = time.time()
        duracion_ms = (termino-inicio)*1000
        log.error("Run Fallido", extra={
            "Run_id": run_id, "Etapa": "run", "Duracion_ms": duracion_ms, "Status": "ERROR", "Error": str(e)})
        alerta_log(run_id, "run", str(e))


if __name__ == "__main__":
    run()
