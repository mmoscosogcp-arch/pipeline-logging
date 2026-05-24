import schedule
import time
from etl import run


contador = 0


def ejecutar():
    """Corre el ETL e incrementa el contador de ciclos completados."""
    global contador
    run()
    contador += 1


schedule.every(1).minutes.do(ejecutar)

while contador < 5:
    schedule.run_pending()
    time.sleep(1)
