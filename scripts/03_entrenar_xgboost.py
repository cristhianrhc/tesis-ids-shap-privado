"""Entrena y valida el IDS basado en XGBoost (validación cruzada estratificada k=5).

Salidas (resultados/deteccion):
  metricas_kfold.csv, matriz_confusion_kfold.csv, roc_kfold.csv
  modelo_final.json (entrenado con el 80 % de entrenamiento), conjunto de prueba (20 %),
  alertas (instancias de prueba clasificadas como ataque) y conjunto de fondo para KernelSHAP.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score, precision_score,
                             recall_score, roc_auc_score, roc_curve)
from sklearn.model_selection import StratifiedKFold, train_test_split

RAIZ = Path(__file__).resolve().parents[1]
DATOS = RAIZ / "datos" / "procesados"
OUT = RAIZ / "resultados" / "deteccion"
SEMILLA = 42
PARAMS = dict(n_estimators=200, max_depth=6, learning_rate=0.1, subsample=0.8,
              colsample_bytree=0.8, objective="binary:logistic", eval_metric="logloss",
              tree_method="hist", base_score=0.5, random_state=SEMILLA, n_jobs=4)
N_ALERTAS = 200
N_FONDO = 50


def metricas(y, p, s):
    tn, fp, fn, tp = confusion_matrix(y, p, labels=[0, 1]).ravel()
    return dict(exactitud=accuracy_score(y, p), precision=precision_score(y, p),
                sensibilidad=recall_score(y, p), f1=f1_score(y, p),
                tfp=fp / (fp + tn), tfn=fn / (fn + tp), auc_roc=roc_auc_score(y, s),
                vp=tp, fp=fp, vn=tn, fn=fn)


def exportar_arboles(booster):
    """Exporta los árboles del modelo (tal como los interpreta SHAP) a un diccionario genérico
    para Fast TreeSHAP v2, de modo que ambas variantes de árbol expliquen el mismo modelo."""
    import pickle
    import shap
    ens = shap.TreeExplainer(booster).model
    d = {"trees": [{"children_left": t.children_left, "children_right": t.children_right,
                    "children_default": t.children_default, "features": t.features,
                    "thresholds": t.thresholds, "values": t.values,
                    "node_sample_weight": t.node_sample_weight} for t in ens.trees],
         "base_offset": ens.base_offset, "tree_output": "log_odds", "objective": "binary_crossentropy",
         "input_dtype": ens.input_dtype, "internal_dtype": ens.internal_dtype}
    pickle.dump(d, open(OUT / "arboles_modelo.pkl", "wb"))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(DATOS / "muestra_ciciot2023_10k.csv")
    X = df.drop(columns=["y", "tipo"])
    y = df["y"].to_numpy()
    filas, rocs, cm_total = [], [], np.zeros((2, 2), dtype=int)
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEMILLA)
    for k, (tr, te) in enumerate(skf.split(X, df["tipo"]), start=1):
        m = xgb.XGBClassifier(**PARAMS).fit(X.iloc[tr], y[tr])
        s = m.predict_proba(X.iloc[te])[:, 1]
        p = (s >= 0.5).astype(int)
        filas.append({"pliegue": k, **metricas(y[te], p, s)})
        cm_total += confusion_matrix(y[te], p, labels=[0, 1])
        fpr, tpr, _ = roc_curve(y[te], s)
        rocs.append(pd.DataFrame({"pliegue": k, "fpr": fpr, "tpr": tpr}))
        print(filas[-1])
    res = pd.DataFrame(filas)
    resumen = res.drop(columns="pliegue").agg(["mean", "std"])
    res.to_csv(OUT / "metricas_kfold.csv", index=False)
    resumen.to_csv(OUT / "metricas_kfold_resumen.csv")
    pd.DataFrame(cm_total, index=["real_benigno", "real_ataque"],
                 columns=["pred_benigno", "pred_ataque"]).to_csv(OUT / "matriz_confusion_kfold.csv")
    pd.concat(rocs).to_csv(OUT / "roc_kfold.csv", index=False)

    # Modelo final para el experimento de explicabilidad (80/20 estratificado por tipo)
    Xtr, Xte, ytr, yte, ttr, tte = train_test_split(X, y, df["tipo"], test_size=0.2,
                                                    stratify=df["tipo"], random_state=SEMILLA)
    m = xgb.XGBClassifier(**PARAMS).fit(Xtr, ytr)
    m.save_model(OUT / "modelo_final.json")
    exportar_arboles(m.get_booster())
    s = m.predict_proba(Xte)[:, 1]
    p = (s >= 0.5).astype(int)
    met_final = metricas(yte, p, s)
    pd.DataFrame([met_final]).to_csv(OUT / "metricas_modelo_final.csv", index=False)
    alertas = Xte[p == 1].copy()
    alertas["tipo"] = tte[p == 1].values
    rng = np.random.default_rng(SEMILLA)
    sel = alertas.iloc[np.sort(rng.choice(len(alertas), size=N_ALERTAS, replace=False))]
    sel.to_csv(OUT / "alertas_experimento.csv", index=False)
    Xtr.to_csv(OUT / "X_entrenamiento.csv", index=False)
    json.dump({"params": PARAMS, "n_train": len(Xtr), "n_test": len(Xte),
               "n_alertas_totales": int(p.sum()), "n_alertas_experimento": N_ALERTAS,
               "n_fondo_kernel": N_FONDO, "metricas_final": {k: float(v) for k, v in met_final.items()}},
              open(OUT / "config_modelo.json", "w"), indent=2)
    print(resumen)
    print("Final:", met_final)


if __name__ == "__main__":
    main()
