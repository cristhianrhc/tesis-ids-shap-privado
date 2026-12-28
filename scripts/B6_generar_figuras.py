"""Bloque 6. Genera las dos figuras de resultados a partir de los datos procesados del bloque 5.

Lee:     datos/procesados/B5_datos_procesados.csv  (6 000 latencias, salida de B5_preparar_analizar.py)
         resultados/examen/B5_resultados.csv       (medianas e IC 95 % por remuestreo, salida del mismo script)
Escribe: resultados/examen/B6_fig1.png  comparación principal con su incertidumbre
         resultados/examen/B6_fig2.png  distribución de los datos
Uso: python scripts/B6_generar_figuras.py
Colores: primeros tres colores de la paleta categórica validada para daltonismo (dataviz, referencia por defecto).
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.ticker import FuncFormatter, LogLocator, NullFormatter  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
DATOS = RAIZ / "datos" / "procesados" / "B5_datos_procesados.csv"
RES = RAIZ / "resultados" / "examen" / "B5_resultados.csv"
OUT = RAIZ / "resultados" / "examen"
VAR = ["kernelshap", "treeshap", "fasttreeshap_v2"]
NOM = {"kernelshap": "KernelSHAP", "treeshap": "TreeSHAP", "fasttreeshap_v2": "Fast TreeSHAP v2"}
COL = {"kernelshap": "#257de0", "treeshap": "#f47230", "fasttreeshap_v2": "#00b894"}
TXT, TXT2, GRID = "#1f1f1f", "#5f5f5f", "#e3e3e3"
UMBRAL = 500
plt.rcParams.update({"font.family": "Arial", "font.size": 11, "axes.edgecolor": TXT2, "axes.labelcolor": TXT,
                     "xtick.color": TXT2, "ytick.color": TXT, "axes.spines.top": False, "axes.spines.right": False})


def num(x, d=1):
    s = f"{x:,.{d}f}".replace(",", " ").replace(".", ",")
    return s


def eje_log(ax):
    ax.set_xscale("log")
    ax.xaxis.set_major_locator(LogLocator(base=10))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: num(v, 0) if v >= 1 else num(v, 1)))
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.grid(axis="x", which="major", color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def umbral(ax, y):
    ax.axvline(UMBRAL, color=TXT2, ls="--", lw=1.2)
    ax.text(UMBRAL * 0.93, y, "umbral de 500 ms", ha="right", va="center", color=TXT2, fontsize=10)


def pie(fig, texto):
    fig.text(0.01, 0.015, texto, ha="left", va="bottom", fontsize=8.5, color=TXT2)


def punto(ax, yi, v, m, lo, hi):
    ax.errorbar(m, yi, xerr=[[m - lo], [hi - m]], fmt="o", ms=9, color=COL[v], mec="white", mew=2,
                ecolor=COL[v], elinewidth=2.5, capsize=7, zorder=3)


def figura1(res):
    r = res[(res.medida == "Latencia por alerta") & res.comparacion.isin(VAR)].set_index("comparacion").loc[VAR]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.8), gridspec_kw=dict(width_ratios=[1.5, 1]))
    y = np.arange(len(VAR))[::-1]
    for yi, v in zip(y, VAR):
        m, lo, hi = r.loc[v, ["estimacion", "ic95_inf", "ic95_sup"]]
        punto(a1, yi, v, m, lo, hi)
        a1.text(m * 1.25 if v == "kernelshap" else m, yi + (0 if v == "kernelshap" else 0.25), f"{num(m, 1)} ms",
                ha="left" if v == "kernelshap" else "center", va="center" if v == "kernelshap" else "bottom", fontsize=10, color=TXT)
    eje_log(a1); a1.set_xlim(1, 3000); a1.set_ylim(-0.6, 2.9)
    umbral(a1, 2.65)
    a1.set_yticks(y, [NOM[v] for v in VAR]); a1.tick_params(axis="y", length=0)
    a1.set_xlabel("Latencia por alerta (ms, escala logarítmica)")
    a1.set_title("a) Las tres variantes", loc="left", fontsize=11, color=TXT)
    y2 = np.array([1, 0])
    for yi, v in zip(y2, VAR[1:]):
        m, lo, hi = r.loc[v, ["estimacion", "ic95_inf", "ic95_sup"]]
        punto(a2, yi, v, m, lo, hi)
        a2.text(m, yi + 0.18, f"{num(m, 2)} ms\nIC 95 %: {num(lo, 2)} a {num(hi, 2)}", ha="center", va="bottom", fontsize=9.5, color=TXT)
    a2.set_xlim(2.4, 4.3); a2.set_ylim(-0.5, 1.75)
    a2.xaxis.set_major_formatter(FuncFormatter(lambda v, _: num(v, 1)))
    a2.grid(axis="x", color=GRID, lw=0.8); a2.set_axisbelow(True)
    a2.set_yticks(y2, [NOM[v] for v in VAR[1:]]); a2.tick_params(axis="y", length=0)
    a2.set_xlabel("Latencia por alerta (ms, escala lineal)")
    a2.set_title("b) Ampliación de las variantes de árbol", loc="left", fontsize=11, color=TXT)
    fig.suptitle("Solo KernelSHAP supera los 500 ms (262 veces TreeSHAP); TreeSHAP es 1,5 veces más rápida que Fast TreeSHAP v2",
                 x=0.01, ha="left", fontsize=12.5, color=TXT)
    pie(fig, "Punto: mediana de 200 alertas (cada alerta, mediana de 10 repeticiones). Barra: IC 95 % por remuestreo de las alertas (10 000 veces, semilla 42);\n"
             "en a) las barras son más cortas que el punto. Fuente: datos/procesados/B5_datos_procesados.csv y resultados/examen/B5_resultados.csv. "
             "Script: scripts/B6_generar_figuras.py.")
    fig.tight_layout(rect=(0, 0.09, 1, 0.95)); fig.savefig(OUT / "B6_fig1.png", dpi=200); plt.close(fig)


def figura2(d):
    t = d.groupby(["variante", "alerta"])["latencia_ms"].median().unstack(0)[VAR]
    rng = np.random.default_rng(42)
    fig, ax = plt.subplots(figsize=(9, 5))
    y = np.arange(len(VAR))[::-1]
    for yi, v in zip(y, VAR):
        x = t[v].to_numpy()
        ax.scatter(x, yi + rng.uniform(-0.22, 0.22, len(x)), s=22, color=COL[v], alpha=0.75, edgecolors="white",
                   linewidths=0.6, zorder=2)
        ax.plot([np.median(x)] * 2, [yi - 0.3, yi + 0.3], color=TXT, lw=2.5, zorder=3)
        lab = f"rango {num(x.min(), 1)} a {num(x.max(), 1)} ms"
        ax.text(x.max() * 1.15, yi, lab, ha="left", va="center", fontsize=9.5, color=TXT)
    eje_log(ax); ax.set_xlim(1, 20000); ax.set_ylim(-0.6, 2.85)
    umbral(ax, 2.62)
    ax.set_yticks(y, [NOM[v] for v in VAR]); ax.tick_params(axis="y", length=0)
    ax.set_xlabel("Latencia de explicación por alerta (ms, escala logarítmica)")
    ax.set_title("Los rangos de las tres variantes no se solapan: ninguna alerta de KernelSHAP baja de 500 ms",
                 loc="left", fontsize=13, color=TXT, pad=12)
    pie(fig, "Cada punto: mediana de 10 repeticiones de una alerta (posición vertical al azar, solo para separar los puntos). Línea negra: mediana de las 200 alertas.\n"
             "Fuente: datos/procesados/B5_datos_procesados.csv (6 000 mediciones). Script: scripts/B6_generar_figuras.py.")
    fig.tight_layout(rect=(0, 0.08, 1, 1)); fig.savefig(OUT / "B6_fig2.png", dpi=200); plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    figura1(pd.read_csv(RES))
    figura2(pd.read_csv(DATOS))
    print("Figuras en", OUT)


if __name__ == "__main__":
    main()
