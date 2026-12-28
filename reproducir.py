"""Regenera resultados y figuras con un solo comando, desde datos/crudos/.

Uso:  python reproducir.py                      análisis completo con las mediciones guardadas (unos 5 minutos)
      python reproducir.py --experimento DIR    además repite las 60 corridas y las guarda en DIR (cerca de 1 hora)
Si faltan los CSV de CICIoT2023, primero los descarga (664 MB) y comprueba sus SHA-256.
Cada paso queda registrado en resultados/examen/registro_reproduccion.csv.
"""
import csv
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
S = RAIZ / "scripts"


def correr(paso, args, filas):
    t, inicio = time.time(), datetime.now().isoformat(timespec="seconds")
    print(f"[{inicio}] {paso} ...", flush=True)
    r = subprocess.run([sys.executable, *map(str, args)], cwd=RAIZ, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    estado = "OK" if r.returncode == 0 else "ERROR"
    filas.append({"paso": paso, "inicio": inicio, "segundos": round(time.time() - t, 1), "estado": estado,
                  "detalle": (r.stdout if r.returncode == 0 else r.stderr).strip().splitlines()[-1:] or [""]})
    print(f"    {estado} en {filas[-1]['segundos']} s: {filas[-1]['detalle'][0][:150]}", flush=True)
    if r.returncode:
        print(r.stderr[-2000:])
        raise SystemExit(f"Falló el paso {paso}")


def main():
    filas = []
    exp = sys.argv[sys.argv.index("--experimento") + 1] if "--experimento" in sys.argv else None
    if not any((RAIZ / "datos" / "crudos" / "ciciot2023").glob("*/*.csv")):
        correr("01 descargar CICIoT2023", [S / "01_descargar_dataset.py"], filas)
    correr("B3 verificar SHA-256 de los datos crudos", [S / "B3_calcular_hashes.py", "--verificar"], filas)
    for paso, script in [("02 muestra estratificada", "02_preparar_muestra.py"), ("03 entrenar y validar XGBoost", "03_entrenar_xgboost.py"),
                         ("03b detección por tipo de ataque", "03b_deteccion_por_tipo.py")]:
        correr(paso, [S / script], filas)
    if exp:
        correr("04b repetir las 60 corridas", [S / "04b_ejecutar_experimento.py", exp], filas)
    for paso, script in [("05 fidelidad", "05_fidelidad.py"), ("06 estadística de la tesis", "06_analisis_estadistico.py"),
                         ("B2 diccionario de datos", "B2_generar_diccionario.py"), ("B5 preparación, análisis y sensibilidad", "B5_preparar_analizar.py"),
                         ("B6 figuras", "B6_generar_figuras.py")]:
        correr(paso, [S / script], filas)
    out = RAIZ / "resultados" / "examen" / "registro_reproduccion.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["paso", "inicio", "segundos", "estado", "detalle"])
        w.writeheader()
        for x in filas:
            w.writerow({**x, "detalle": x["detalle"][0]})
    print("Listo. Registro en", out)


if __name__ == "__main__":
    main()
