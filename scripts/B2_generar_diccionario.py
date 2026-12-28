"""Genera el diccionario de datos: 41 variables de CICIoT2023 (39 características, tipo, y) y las del experimento.

Los rangos y faltantes se calculan sobre los 37 CSV de datos/crudos/ciciot2023 y las corridas de datos/crudos/experimento.
Definiciones: Neto et al. (2023), tabla 4. Donde el dato real difiere del artículo, se indica en la columna nota.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
CIC = RAIZ / "datos" / "crudos" / "ciciot2023"
EXP = RAIZ / "datos" / "crudos" / "experimento"
OUT = RAIZ / "resultados" / "examen" / "B2_diccionario_datos.csv"
PROP = "proporción de paquetes de la ventana"
NETO = "Neto et al. (2023), tabla 4"
VENTANA = "Cada fila resume una ventana de 10 o 100 paquetes; el valor es el promedio de la ventana."

D = {  # nombre: (descripción, unidad, valores permitidos, nota)
    "Header_Length": ("Longitud media de la cabecera de los paquetes", "bytes (inferida)", "real >= 0", VENTANA),
    "Protocol Type": ("Número de protocolo IP", "código IANA (1=ICMP, 6=TCP, 17=UDP, 47=GRE)", "entero de 0 a 255", "Categoría codificada como número."),
    "Time_To_Live": ("Tiempo de vida (TTL) medio de los paquetes", "saltos", "real de 0 a 255", "En el artículo figura como Duration."),
    "Rate": ("Tasa de transmisión de paquetes", "paquetes por segundo (comprobada: Rate x IAT es cercano a 1)", "real >= 0 y finito",
             "Contiene inf cuando el tiempo entre paquetes es 0; es la única variable con valores infinitos."),
    **{f"{f}_flag_number": (f"Presencia de la bandera TCP {f.upper()}", PROP, "real de 0 a 1", VENTANA)
       for f in ("fin", "syn", "rst", "psh", "ack", "ece", "cwr")},
    **{f"{f}_count": (f"Paquetes con la bandera TCP {f.upper()} en la ventana", "paquetes", "entero de 0 a 100", "")
       for f in ("ack", "syn", "fin", "rst")},
    **{p: (f"Uso del protocolo {p} ({c})", PROP, "real de 0 a 1", VENTANA) for p, c in
       [("HTTP", "capa de aplicación"), ("HTTPS", "capa de aplicación"), ("DNS", "capa de aplicación"), ("Telnet", "capa de aplicación"),
        ("SMTP", "capa de aplicación"), ("SSH", "capa de aplicación"), ("IRC", "capa de aplicación"), ("TCP", "capa de transporte"),
        ("UDP", "capa de transporte"), ("DHCP", "capa de aplicación"), ("ARP", "capa de enlace"), ("ICMP", "capa de red"),
        ("IGMP", "capa de red")]},
    "IPv": ("Uso del protocolo IP (capa de red)", PROP, "real de 0 a 1", VENTANA),
    "LLC": ("Uso del protocolo LLC (capa de enlace)", PROP, "real de 0 a 1", VENTANA),
    "Tot sum": ("Suma de las longitudes de los paquetes", "bytes", "entero > 0", ""),
    "Min": ("Longitud mínima de paquete", "bytes", "entero > 0 y <= Max", ""),
    "Max": ("Longitud máxima de paquete", "bytes", "entero >= Min", ""),
    "AVG": ("Longitud media de paquete", "bytes", "real entre Min y Max", "Comprobado: igual a Tot sum / Number."),
    "Std": ("Desviación estándar de la longitud de paquete", "bytes", "real >= 0", "Vacío cuando la ventana tiene un solo paquete."),
    "Tot size": ("Longitud del paquete", "bytes", "real > 0", "En estos archivos es idéntica a AVG: variable redundante."),
    "IAT": ("Tiempo medio desde el paquete anterior", "segundos (comprobada: Rate x IAT es cercano a 1)", "real >= 0", "La escala difiere de la tabla 5 del artículo."),
    "Number": ("Número de paquetes de la ventana", "paquetes", "entero de 1 a 100", "10 o 100 según la clase; menos en ventanas incompletas."),
    "Variance": ("Varianza de la longitud de paquete", "bytes al cuadrado", "real >= 0",
                 "El artículo la define como cociente de varianzas; en estos archivos es Std al cuadrado."),
}
E_ = [  # tabla de mediciones propias
    ("variante", "Método de explicación aplicado (variable independiente)", "texto", "categoría", "kernelshap; treeshap; fasttreeshap_v2"),
    ("modo", "Forma de explicar: una alerta a la vez o las 200 juntas", "texto", "categoría", "alerta; lote"),
    ("rep", "Número de repetición; en KernelSHAP también es la semilla", "entero", "repetición", "entero de 1 a 10"),
    ("alerta", "Identificador de la alerta explicada (fila de alertas_experimento.csv)", "entero", "identificador", "entero de 0 a 199"),
    ("latencia_ms", "Tiempo para generar la explicación de una alerta (OE1)", "real", "milisegundos", "real > 0"),
    ("error_aditividad", "Diferencia absoluta entre la salida del modelo y la suma de la explicación", "real", "log-odds", "real >= 0"),
    ("ram_base_mb", "Memoria residente antes de cargar el explicador", "real", "MiB", "real > 0"),
    ("ram_pico_mb", "Memoria residente máxima del proceso", "real", "MiB", "real >= ram_base_mb"),
    ("ram_incremento_mb", "Memoria que añade la explicación: pico menos base (OE3)", "real", "MiB", "real >= 0"),
    ("cpu_s", "Tiempo de procesador usado para explicar las 200 alertas", "real", "segundos", "real >= 0"),
    ("t_inicializacion_ms", "Tiempo de carga del explicador, no incluido en la latencia", "real", "milisegundos", "real > 0"),
]


def num(x):
    return f"{x:.6g}"


def main():
    d = pd.concat([pd.read_csv(f, low_memory=False) for f in sorted(CIC.glob("*/*.csv"))], ignore_index=True)
    assert list(d.columns) == list(D) or set(d.columns) == set(D), set(d.columns) ^ set(D)
    filas = []
    for c in d.columns:
        des, uni, perm, nota = D[c]
        x = d[c].to_numpy(dtype=float); fin = x[np.isfinite(x)]
        filas.append(["CICIoT2023", c, des, "entero" if d[c].dtype.kind == "i" else "real", uni, perm,
                      "celda vacía (NaN); inf si no se pudo dividir" if c == "Rate" else "celda vacía (NaN)",
                      int(np.isnan(x).sum()), int(np.isinf(x).sum()), f"{num(fin.min())} a {num(fin.max())}", NETO if c != "IGMP" else
                      "Nombre de la columna; no figura en la tabla 4 de Neto et al. (2023)", nota])
    clases = sorted(p.name for p in CIC.iterdir() if p.is_dir())
    filas.append(["CICIoT2023", "tipo", "Clase del tráfico, tomada del nombre de la carpeta de origen", "texto", "categoría",
                  "Benign; " + "; ".join(c for c in clases if c != "Benign_Final"), "no admite faltantes", 0, 0, f"{len(clases)} clases",
                  "Asignada en 02_preparar_muestra.py", "Solo en la muestra procesada."])
    filas.append(["CICIoT2023", "y", "Etiqueta binaria que predice el detector", "entero", "categoría", "0 = benigno; 1 = ataque",
                  "no admite faltantes", 0, 0, "0 a 1", "Asignada en 02_preparar_muestra.py", "Solo en la muestra procesada."])
    lat = pd.concat(pd.read_csv(f) for f in sorted(EXP.glob("lat_*.csv")))
    res = pd.DataFrame([json.loads(f.read_text()) for f in sorted(EXP.glob("res_*.json"))])
    for n, des, t, u, perm in E_:
        s = lat[n] if n in lat else res[n]
        rango = f"{num(s.min())} a {num(s.max())}" if s.dtype.kind in "if" else f"{s.nunique()} valores"
        filas.append(["Experimento SHAP", n, des, t, u, perm, "celda vacía (NaN)", int(s.isna().sum()), 0, rango,
                      "Medición propia: 04_experimento_shap.py",
                      "En la tesis se escribe MB; son unidades de 2^20 bytes." if u == "MiB" else ""])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(filas, columns=["tabla", "variable", "descripcion", "tipo", "unidad", "valores_permitidos", "codigo_faltante",
                                 "n_faltantes", "n_infinitos", "rango_observado", "fuente", "nota"]).to_csv(OUT, index=False, encoding="utf-8-sig")
    print(len(filas), "variables en", OUT)


if __name__ == "__main__":
    main()
