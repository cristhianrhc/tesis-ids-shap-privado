"""Desempeño de detección por tipo de ataque (predicciones fuera de pliegue, k = 5) y figuras del IDS.

No modifica el modelo final: reproduce la misma validación cruzada de 03_entrenar_xgboost.py.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import xgboost as xgb  # noqa: E402
from sklearn.model_selection import StratifiedKFold  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from importlib import import_module  # noqa: E402

ent = import_module("03_entrenar_xgboost")
RAIZ = Path(__file__).resolve().parents[1]
OUT = RAIZ / "resultados" / "deteccion"
FIG = RAIZ / "resultados" / "figuras"
CATEG = {"DDoS": "DDoS", "DoS-": "DoS", "Mirai": "Mirai", "Recon": "Reconocimiento",
         "VulnerabilityScan": "Reconocimiento",
         "MITM": "Suplantación", "DNS_Spoofing": "Suplantación", "DictionaryBruteForce": "Fuerza bruta",
         "Benign": "Benigno"}
plt.rcParams.update({"font.family": "Arial", "font.size": 11, "figure.dpi": 150,
                     "axes.spines.top": False, "axes.spines.right": False})


def categoria(t):
    for k, v in CATEG.items():
        if t.startswith(k):
            return v
    return "Web"


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(RAIZ / "datos" / "procesados" / "muestra_ciciot2023_10k.csv")
    X, y = df.drop(columns=["y", "tipo"]), df["y"].to_numpy()
    pred = np.zeros(len(df), dtype=int)
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=ent.SEMILLA)
    for tr, te in skf.split(X, df["tipo"]):
        m = xgb.XGBClassifier(**ent.PARAMS).fit(X.iloc[tr], y[tr])
        pred[te] = (m.predict_proba(X.iloc[te])[:, 1] >= 0.5).astype(int)
    df["pred"] = pred
    df["categoria"] = df["tipo"].map(categoria)
    por_tipo = df.groupby(["categoria", "tipo"]).agg(n=("y", "size"), detectados=("pred", "sum")).reset_index()
    por_tipo["tasa_deteccion"] = por_tipo["detectados"] / por_tipo["n"]
    por_tipo.to_csv(OUT / "deteccion_por_tipo.csv", index=False)
    cat = df[df.y == 1].groupby("categoria").agg(n=("y", "size"), detectados=("pred", "sum"))
    cat["tasa_deteccion"] = cat.detectados / cat.n
    cat.sort_values("tasa_deteccion").to_csv(OUT / "deteccion_por_categoria.csv")
    print(cat.sort_values("tasa_deteccion"))

    # Figura: curva ROC por pliegue
    roc = pd.read_csv(OUT / "roc_kfold.csv")
    met = pd.read_csv(OUT / "metricas_kfold.csv")
    fig, ax = plt.subplots(figsize=(5.2, 4.4))
    for k, g in roc.groupby("pliegue"):
        auc = met.loc[met.pliegue == k, "auc_roc"].iloc[0]
        ax.plot(g.fpr, g.tpr, lw=1.2, label=f"Pliegue {k} (AUC = {auc:.3f})".replace(".", ","))
    ax.plot([0, 1], [0, 1], ls="--", color="gray", lw=0.8)
    ax.set_xlabel("Tasa de falsos positivos"); ax.set_ylabel("Tasa de verdaderos positivos")
    ax.legend(frameon=False, fontsize=9, loc="lower right")
    fig.tight_layout(); fig.savefig(FIG / "fig_roc.png"); plt.close(fig)

    # Figura: matriz de confusión agregada
    cm = pd.read_csv(OUT / "matriz_confusion_kfold.csv", index_col=0).to_numpy()
    fig, ax = plt.subplots(figsize=(4.4, 3.8))
    ax.imshow(cm, cmap="Blues")
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{cm[i, j]:,}".replace(",", " "), ha="center", va="center",
                    color="white" if cm[i, j] > cm.max() / 2 else "black", fontsize=13)
    ax.set_xticks([0, 1], ["Benigno", "Ataque"]); ax.set_yticks([0, 1], ["Benigno", "Ataque"])
    ax.set_xlabel("Clase predicha"); ax.set_ylabel("Clase real")
    ax.spines[:].set_visible(False)
    fig.tight_layout(); fig.savefig(FIG / "fig_matriz_confusion.png"); plt.close(fig)

    # Figura: tasa de detección por categoría
    c = cat.sort_values("tasa_deteccion")
    fig, ax = plt.subplots(figsize=(6.0, 3.4))
    ax.barh(c.index, 100 * c.tasa_deteccion, color="#2E86AB")
    for i, v in enumerate(100 * c.tasa_deteccion):
        ax.text(v + 1, i, f"{v:.1f} %".replace(".", ","), va="center", fontsize=9)
    ax.set_xlim(0, 112); ax.set_xlabel("Tasa de detección (%)")
    fig.tight_layout(); fig.savefig(FIG / "fig_deteccion_categoria.png"); plt.close(fig)


if __name__ == "__main__":
    main()
