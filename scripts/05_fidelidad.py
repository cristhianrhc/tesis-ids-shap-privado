"""Calcula las métricas de fidelidad interpretativa a partir de los valores SHAP guardados (modo alerta).

Por alerta y variante:
  * estabilidad: correlación de Spearman media entre todos los pares de repeticiones del vector SHAP
    de la alerta (1 = explicación idéntica en cada ejecución).
  * estabilidad_top5: índice de Jaccard medio entre los conjuntos de las 5 características más
    relevantes (|phi|) de cada par de repeticiones.
  * consistencia_cv: coeficiente de variación medio de |phi| de las 5 características principales entre
    repeticiones (0 = sin variación).
  * error_aditividad: |f(x) - (phi_0 + sum(phi))| en el espacio del margen (log-odds), media de reps.
  * concordancia_ref: Spearman entre el vector SHAP (rep 1) y el de TreeSHAP (referencia exacta).
  * precision_descriptiva: caída media del margen al sustituir las k = 1..10 características con mayor
    |phi| por su mediana en el entrenamiento, frente a sustituir k características al azar
    (prueba de eliminación; Arreche et al., 2024).
"""
import itertools
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb
from scipy.stats import spearmanr

RAIZ = Path(__file__).resolve().parents[1]
DET = RAIZ / "resultados" / "deteccion"
COR = RAIZ / "datos" / "crudos" / "experimento"
OUT = RAIZ / "resultados" / "explicabilidad"
VARIANTES = ["kernelshap", "treeshap", "fasttreeshap_v2"]
K_MAX = 10
N_AZAR = 20


def cargar(variante):
    fs = sorted(COR.glob(f"phi_{variante}_alerta_r*.npy"))
    return np.stack([np.load(f) for f in fs])  # (reps, alertas, features)


def spearman_seguro(a, b):
    if np.allclose(a, b):
        return 1.0
    r = spearmanr(a, b).statistic
    return float(r) if np.isfinite(r) else 0.0


def main():
    alertas = pd.read_csv(DET / "alertas_experimento.csv")
    tipos = alertas.pop("tipo").to_numpy()
    cols = list(alertas.columns)
    X = alertas.to_numpy(dtype=np.float64)
    Xtr = pd.read_csv(DET / "X_entrenamiento.csv")
    mediana = Xtr.median().to_numpy()
    booster = xgb.Booster()
    booster.load_model(DET / "modelo_final.json")
    f = lambda Z: booster.predict(xgb.DMatrix(Z, feature_names=cols), output_margin=True)  # noqa: E731
    margen = f(X)
    rng = np.random.default_rng(42)

    phis = {v: cargar(v) for v in VARIANTES}
    ref = phis["treeshap"][0]
    lat = pd.concat(pd.read_csv(p) for p in COR.glob("lat_*_alerta_r*.csv"))
    adit = lat.groupby(["variante", "alerta"])["error_aditividad"].mean()

    filas, curvas = [], []
    for v, P in phis.items():
        R, N, F = P.shape
        for i in range(N):
            pares = list(itertools.combinations(range(R), 2))
            est = np.mean([spearman_seguro(P[a, i], P[b, i]) for a, b in pares])
            tops = [set(np.argsort(-np.abs(P[r, i]))[:5]) for r in range(R)]
            jac = np.mean([len(tops[a] & tops[b]) / len(tops[a] | tops[b]) for a, b in pares])
            top5 = np.argsort(-np.abs(P[:, i].mean(0)))[:5]
            absv = np.abs(P[:, i, top5])
            cv = float(np.mean(absv.std(0) / (absv.mean(0) + 1e-12)))
            orden = np.argsort(-np.abs(P[0, i]))
            caidas, azar = [], []
            for k in range(1, K_MAX + 1):
                z = X[i].copy()
                z[orden[:k]] = mediana[orden[:k]]
                caidas.append(margen[i] - f(z[None])[0])
                za = np.repeat(X[i][None], N_AZAR, 0)
                for j in range(N_AZAR):
                    idx = rng.choice(F, k, replace=False)
                    za[j, idx] = mediana[idx]
                azar.append(float(np.mean(margen[i] - f(za))))
                curvas.append({"variante": v, "alerta": i, "k": k, "caida_shap": caidas[-1], "caida_azar": azar[-1]})
            filas.append({"variante": v, "alerta": i, "tipo": tipos[i], "estabilidad_spearman": est,
                          "estabilidad_top5_jaccard": jac, "consistencia_cv_top5": cv,
                          "error_aditividad": adit.loc[(v, i)],
                          "concordancia_treeshap": spearman_seguro(P[0, i], ref[i]),
                          "max_dif_abs_treeshap": float(np.max(np.abs(P[0, i] - ref[i]))),
                          "precision_descriptiva": float(np.mean(caidas)),
                          "precision_descriptiva_azar": float(np.mean(azar))})
        print(v, "listo")
    pd.DataFrame(filas).to_csv(OUT / "fidelidad_por_alerta.csv", index=False)
    pd.DataFrame(curvas).to_csv(OUT / "curvas_eliminacion.csv", index=False)

    # importancia global (media |phi|) por variante para comparar rankings
    imp = pd.DataFrame({v: np.abs(P[0]).mean(0) for v, P in phis.items()}, index=cols)
    imp.to_csv(OUT / "importancia_global.csv")


if __name__ == "__main__":
    main()
