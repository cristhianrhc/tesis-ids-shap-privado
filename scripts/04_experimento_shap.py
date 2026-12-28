"""Ejecuta UNA corrida de una variante SHAP en el entorno Edge IoT simulado (Raspberry Pi 5 de 4 GB).

Uso: python 04_experimento_shap.py --variante {kernelshap,treeshap,fasttreeshap_v2} --rep R --modo {alerta,lote}

  * modo alerta: cada alerta se explica de forma individual (escenario de tiempo real); se mide la
    latencia de cada explicación con time.perf_counter.
  * modo lote: las N alertas se explican en una sola llamada; latencia por alerta = tiempo total / N.
Cada corrida se ejecuta en un proceso nuevo para que la medición de RAM sea independiente.
"""
import restricciones  # noqa: F401  (debe ir primero: fija hilos antes de importar numpy)

import argparse
import gc
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import psutil

RAIZ = Path(__file__).resolve().parents[1]
DET = RAIZ / "resultados" / "deteccion"
OUT = RAIZ / "datos" / "crudos" / "experimento"  # mediciones originales; para repetir, usar --salida
N_CALENTAMIENTO = 3


def mb(x):
    return x / 2**20


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variante", required=True, choices=["kernelshap", "treeshap", "fasttreeshap_v2"])
    ap.add_argument("--rep", type=int, required=True)
    ap.add_argument("--modo", default="alerta", choices=["alerta", "lote"])
    ap.add_argument("--n_alertas", type=int, default=None)
    ap.add_argument("--salida", type=Path, default=OUT, help="carpeta donde se guardan las mediciones")
    a = ap.parse_args()
    info_restr = restricciones.aplicar()
    proc = psutil.Process()

    import xgboost as xgb
    alertas = pd.read_csv(DET / "alertas_experimento.csv").drop(columns=["tipo"])
    if a.n_alertas:
        alertas = alertas.iloc[: a.n_alertas]
    cols = list(alertas.columns)
    X = alertas.to_numpy(dtype=np.float64)
    modelo = xgb.XGBClassifier()
    modelo.load_model(DET / "modelo_final.json")
    modelo.set_params(n_jobs=restricciones.N_NUCLEOS)
    booster = modelo.get_booster()
    margen = booster.predict(xgb.DMatrix(X, feature_names=cols), output_margin=True)
    gc.collect()
    ram_base = mb(proc.memory_info().rss)

    t0 = time.perf_counter()
    if a.variante == "kernelshap":
        import shap
        Xtr = pd.read_csv(DET / "X_entrenamiento.csv")
        fondo = shap.kmeans(Xtr.to_numpy(dtype=np.float64), 50)
        f = lambda Z: booster.predict(xgb.DMatrix(Z, feature_names=cols), output_margin=True)  # noqa: E731
        expl = shap.KernelExplainer(f, fondo)
        np.random.seed(a.rep)  # KernelSHAP es estocástico: la semilla cambia en cada repetición
        explicar = lambda Z: np.asarray(expl.shap_values(Z, silent=True))  # noqa: E731
    elif a.variante == "treeshap":
        import shap
        expl = shap.TreeExplainer(booster)
        explicar = lambda Z: np.asarray(expl.shap_values(Z))  # noqa: E731
    else:
        import pickle
        import fasttreeshap
        # fasttreeshap 0.1.6 no interpreta correctamente el formato de XGBoost 2.x; se le entrega la
        # misma estructura de árboles (exportada en 03_entrenar_xgboost.py) en el formato de
        # diccionario genérico que acepta TreeExplainer, garantizando el mismo modelo en ambos grupos.
        arboles = pickle.load(open(DET / "arboles_modelo.pkl", "rb"))
        expl = fasttreeshap.TreeExplainer(arboles, algorithm="v2", n_jobs=restricciones.N_NUCLEOS)
        # La verificación interna se desactiva: el valor base (phi_0) de fasttreeshap 0.1.6 presenta un
        # desfase constante; el error de aditividad se mide y reporta explícitamente más abajo.
        explicar = lambda Z: np.asarray(expl.shap_values(Z, check_additivity=False))  # noqa: E731
    t_init = (time.perf_counter() - t0) * 1000

    # calentamiento (no se registra): compilación JIT, carga de cachés
    for i in range(N_CALENTAMIENTO):
        explicar(X[i:i + 1])

    lat = []
    if a.modo == "alerta":
        phi = np.zeros_like(X)
        cpu0 = proc.cpu_times()
        for i in range(len(X)):
            t = time.perf_counter()
            phi[i] = explicar(X[i:i + 1]).reshape(-1)
            lat.append((time.perf_counter() - t) * 1000)
    else:
        cpu0 = proc.cpu_times()
        t = time.perf_counter()
        phi = explicar(X).reshape(X.shape)
        total = (time.perf_counter() - t) * 1000
        lat = [total / len(X)] * len(X)
    cpu1 = proc.cpu_times()

    # phi_0 se lee después de explicar: shap.TreeExplainer lo actualiza con el término de sesgo exacto
    valor_base = float(np.ravel(expl.expected_value)[0])
    mi = proc.memory_info()
    pico = mb(getattr(mi, "peak_wset", mi.rss))
    pico_job = restricciones.pico_memoria_job_mb()
    aditividad = np.abs(phi.sum(axis=1) + valor_base - margen)

    tag = f"{a.variante}_{a.modo}_r{a.rep:02d}"
    if (a.salida / f"res_{tag}.json").exists():
        raise SystemExit(f"Ya existe {tag} en {a.salida}; los datos crudos no se sobrescriben")
    a.salida.mkdir(parents=True, exist_ok=True)
    np.save(a.salida / f"phi_{tag}.npy", phi)
    pd.DataFrame({"variante": a.variante, "modo": a.modo, "rep": a.rep, "alerta": np.arange(len(X)),
                  "latencia_ms": lat, "error_aditividad": aditividad}).to_csv(a.salida / f"lat_{tag}.csv", index=False)
    resumen = {"variante": a.variante, "modo": a.modo, "rep": a.rep, "n_alertas": len(X),
               "t_inicializacion_ms": t_init, "valor_base": valor_base,
               "ram_base_mb": ram_base, "ram_pico_mb": pico, "ram_incremento_mb": pico - ram_base,
               "ram_pico_comprometida_job_mb": pico_job,
               "cpu_s": (cpu1.user + cpu1.system) - (cpu0.user + cpu0.system),
               "latencia_media_ms": float(np.mean(lat)), "latencia_mediana_ms": float(np.median(lat)),
               "latencia_p95_ms": float(np.percentile(lat, 95)), **info_restr}
    json.dump(resumen, open(a.salida / f"res_{tag}.json", "w"), indent=1)
    print(json.dumps(resumen))


if __name__ == "__main__":
    main()
