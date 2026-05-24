# Tarea Final — Módulo 5

**Autor:** Michael Moscoso  
**Curso:** Diplomado Data Engineer — USACH 2026

---

## Cómo correr el proyecto

Primero hay que crear el entorno virtual e instalar las librerías:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Con eso listo, correr el ETL una vez para generar la base de datos:

```bash
python etl.py
```

Debería aparecer en consola los logs de cada etapa y quedar generados los archivos `ventas.db`, `etl.log` y `alertas.log`.

---

## Levantar la API

```bash
uvicorn main:app --reload
```

Queda disponible en `http://127.0.0.1:8000`. Para probar los endpoints de forma interactiva, abrir `http://127.0.0.1:8000/docs` en el browser.

Los endpoints disponibles son:

- `GET /` — verifica que la API esté corriendo
- `GET /resumen` — devuelve los datos de la última corrida del ETL
- `GET /top-productos?n=5` — devuelve los N productos más vendidos (n entre 1 y 50)

---

## Correr el scheduler

```bash
python scheduler.py
```

Ejecuta el ETL cada 60 segundos durante 5 ciclos y se detiene solo. Tarda aproximadamente 5 minutos en completarse. Cada ciclo agrega una fila nueva en `ventas.db` y 6 líneas en `etl.log`.

---

## Cómo provocar una alerta

Para generar una entrada en `alertas.log`, hay que provocar un fallo a propósito. La forma más simple es cambiar el `CSV_PATH` en `etl.py` a un archivo que no existe (línea 24):

```python
CSV_PATH = "archivo_inexistente.csv"
```

Al correr `python etl.py` aparecerá el error en consola y se escribirá una línea `[ALERTA]` en `alertas.log`. Después hay que dejar el valor original:

```python
CSV_PATH = "ventas_marzo.csv"
```

---

## Archivos del proyecto

```
tarea_final_moscoso_michael/
├── etl.py              # ETL con logging JSON y manejo de errores
├── main.py             # API FastAPI
├── scheduler.py        # Corre el ETL cada 60 segundos
├── ventas_marzo.csv    # Dataset de entrada
├── ventas.db           # Base de datos generada por el ETL
├── etl.log             # Logs de cada corrida
├── alertas.log         # Alertas de errores
└── requirements.txt    # Librerías necesarias
```
