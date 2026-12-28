"""Análisis estadístico y figuras del experimento.

Para cada variable dependiente: estadísticos descriptivos, Shapiro-Wilk (normalidad por grupo),
Levene (homocedasticidad) -> ANOVA de un factor + Tukey HSD si se cumplen ambos supuestos;
en caso contrario Kruskal-Wallis + Dunn (corrección de Bonferroni). Tamaño de efecto: eta^2 / epsilon^2.
Latencia frente al umbral de 500 ms: prueba de rangos con signo de Wilcoxon unilateral.
"""
from pathlib import Path

import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import scikit_posthocs as sp  # noqa: E402
from scipy import stats  # noqa: E402
from statsmodels.stats.multicomp import pairwise_tukeyhsd  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
RES = RAIZ / "resultados"
COR = RAIZ / "datos" / "crudos" / "experimento"
EST = RES / "estadistica"
FIG = RES / "figuras"
VAR = ["kernelshap", "treeshap", "fasttreeshap_v2"]
NOM = {"kernelshap": "KernelSHAP", "treeshap": "TreeSHAP", "fasttreeshap_v2": "Fast TreeSHAP v2"}
COL = {"kernelshap": "#C8553D", "treeshap": "#2E86AB", "fasttreeshap_v2": "#3B8B5A"}
UMBRAL_MS = 500.0
ALFA = 0.05

plt.rcParams.update({"font.family": "Arial", "font.size": 11, "figure.dpi": 150,
                     "axes.spines.top": False, "axes.spines.right": False})


def prueba(df, col, nombre):
    """Aplica el flujo de decisión paramétrico / no paramétrico y devuelve un dict + post-hoc."""
    grupos = [df.loc[df.variante == v, col].to_numpy() for v in VAR]
    out = {"variable": nombre, "n_por_grupo": [len(g) for g in grupos]}
    sw = []
    for v, g in zip(VAR, grupos):
        g_ = g if len(g) <= 5000 else g[:5000]
        p = stats.shapiro(g_).pvalue if np.ptp(g_) > 0 else 0.0
        sw.append(p)
        out[f"shapiro_p_{v}"] = p
    lev = stats.levene(*grupos, center="median").pvalue
    out["levene_p"] = lev
    parametrico = all(p > ALFA for p in sw) and lev > ALFA
    N, k = sum(len(g) for g in grupos), len(grupos)
    if parametrico:
        F, p = stats.f_oneway(*grupos)
        gm = np.concatenate(grupos).mean()
        ssb = sum(len(g) * (g.mean() - gm) ** 2 for g in grupos)
        sst = ((np.concatenate(grupos) - gm) ** 2).sum()
        out.update(prueba="ANOVA de un factor", estadistico=F, p_valor=p, efecto="eta^2", tam_efecto=ssb / sst)
        th = pairwise_tukeyhsd(df[col], df["variante"])
        ph = pd.DataFrame(th._results_table.data[1:], columns=th._results_table.data[0])
    else:
        H, p = stats.kruskal(*grupos)
        out.update(prueba="Kruskal-Wallis", estadistico=H, p_valor=p, efecto="epsilon^2",
                   tam_efecto=(H - k + 1) / (N - k))
        ph = sp.posthoc_dunn(df, val_col=col, group_col="variante", p_adjust="bonferroni")
    return out, ph


def descriptivos(df, col):
    g = df.groupby("variante")[col]
    d = g.agg(n="count", media="mean", de="std", mediana="median", minimo="min", maximo="max")
    d["p95"] = g.quantile(0.95)
    d["q1"] = g.quantile(0.25)
    d["q3"] = g.quantile(0.75)
    return d.loc[VAR]


def main():
    EST.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    lat = pd.concat(pd.read_csv(p) for p in COR.glob("lat_*_alerta_r*.csv"))
    res = pd.DataFrame([json.load(open(p)) for p in COR.glob("res_*.json")])
    fid = pd.read_csv(RES / "explicabilidad" / "fidelidad_por_alerta.csv")
    pruebas, desc = [], {}

    # ---- OE1: latencia por alerta (mediana por alerta a través de las repeticiones) ----
    lat_alerta = lat.groupby(["variante", "alerta"], as_index=False)["latencia_ms"].median()
    desc["latencia_ms"] = descriptivos(lat_alerta, "latencia_ms")
    desc["latencia_ms_todas_obs"] = descriptivos(lat, "latencia_ms")
    o, ph = prueba(lat_alerta, "latencia_ms", "Latencia de explicación por alerta (ms)")
    pruebas.append(o); ph.to_csv(EST / "posthoc_latencia.csv")
    umbral = []
    for v in VAR:
        x = lat_alerta.loc[lat_alerta.variante == v, "latencia_ms"].to_numpy()
        w = stats.wilcoxon(x - UMBRAL_MS, alternative="less")
        umbral.append({"variante": v, "mediana_ms": np.median(x), "p95_ms": np.percentile(x, 95),
                       "pct_alertas_bajo_umbral": 100 * np.mean(x < UMBRAL_MS),
                       "wilcoxon_W": w.statistic, "p_valor_menor_500ms": w.pvalue})
    pd.DataFrame(umbral).to_csv(EST / "latencia_vs_umbral_500ms.csv", index=False)
    lote = res[res.modo == "lote"]
    if len(lote):
        lote.groupby("variante")["latencia_media_ms"].agg(["mean", "std", "count"]).loc[VAR].to_csv(
            EST / "latencia_modo_lote.csv")
        lf = lote.loc[lote.variante == "fasttreeshap_v2", "latencia_media_ms"]
        lt = lote.loc[lote.variante == "treeshap", "latencia_media_ms"]
        mw = stats.mannwhitneyu(lf, lt, alternative="less")
        pd.DataFrame([{"comparacion": "fasttreeshap_v2 < treeshap (modo lote)", "U": mw.statistic,
                       "p_valor": mw.pvalue, "mediana_fast": lf.median(), "mediana_tree": lt.median()}]).to_csv(
            EST / "lote_fast_vs_tree.csv", index=False)
    res[res.modo == "alerta"].groupby("variante")["t_inicializacion_ms"].agg(["mean", "std"]).loc[VAR].to_csv(
        EST / "tiempo_inicializacion.csv")

    # ---- OE2: fidelidad interpretativa ----
    for col, nom in [("estabilidad_spearman", "Estabilidad (Spearman entre repeticiones)"),
                     ("estabilidad_top5_jaccard", "Estabilidad top-5 (Jaccard)"),
                     ("consistencia_cv_top5", "Coeficiente de variación top-5"),
                     ("error_aditividad", "Error de aditividad (log-odds)"),
                     ("precision_descriptiva", "Precisión descriptiva (caída del margen)")]:
        desc[col] = descriptivos(fid, col)
        o, ph = prueba(fid, col, nom)
        pruebas.append(o); ph.to_csv(EST / f"posthoc_{col}.csv")
    desc["concordancia_treeshap"] = descriptivos(fid, "concordancia_treeshap")
    desc["max_dif_abs_treeshap"] = descriptivos(fid, "max_dif_abs_treeshap")
    # TreeSHAP vs Fast TreeSHAP v2: equivalencia numérica
    sub = fid[fid.variante == "fasttreeshap_v2"]
    pd.DataFrame([{"max_dif_abs_global": sub.max_dif_abs_treeshap.max(),
                   "concordancia_media": sub.concordancia_treeshap.mean()}]).to_csv(
        EST / "equivalencia_fast_vs_tree.csv", index=False)
    # SHAP vs azar en precisión descriptiva (Wilcoxon pareado)
    pa = []
    for v in VAR:
        s = fid[fid.variante == v]
        w = stats.wilcoxon(s.precision_descriptiva, s.precision_descriptiva_azar, alternative="greater")
        pa.append({"variante": v, "media_shap": s.precision_descriptiva.mean(),
                   "media_azar": s.precision_descriptiva_azar.mean(), "W": w.statistic, "p_valor": w.pvalue})
    pd.DataFrame(pa).to_csv(EST / "precision_descriptiva_vs_azar.csv", index=False)

    # ---- OE3: RAM (una observación por corrida independiente) ----
    ram = res[res.modo == "alerta"].copy()
    for col, nom in [("ram_incremento_mb", "Incremento de RAM (MB)"), ("ram_pico_mb", "Pico de RAM (MB)")]:
        desc[col] = descriptivos(ram, col)
        o, ph = prueba(ram, col, nom)
        pruebas.append(o); ph.to_csv(EST / f"posthoc_{col}.csv")
    desc["cpu_s"] = descriptivos(ram, "cpu_s")

    pd.DataFrame(pruebas).to_csv(EST / "pruebas_hipotesis.csv", index=False)
    with pd.ExcelWriter(EST / "descriptivos.xlsx") as xw:
        for k, d in desc.items():
            d.to_excel(xw, sheet_name=k[:31])
    for k, d in desc.items():
        d.to_csv(EST / f"desc_{k}.csv")

    figuras(lat_alerta, fid, ram, lote)
    print(pd.DataFrame(pruebas)[["variable", "prueba", "estadistico", "p_valor", "tam_efecto"]].to_string())


def caja(ax, df, col, log=False):
    datos = [df.loc[df.variante == v, col] for v in VAR]
    b = ax.boxplot(datos, tick_labels=[NOM[v] for v in VAR], patch_artist=True, widths=0.55,
                   medianprops=dict(color="black"), flierprops=dict(markersize=2, alpha=0.4))
    for p, v in zip(b["boxes"], VAR):
        p.set_facecolor(COL[v]); p.set_alpha(0.75)
    if log:
        ax.set_yscale("log")


def figuras(lat_alerta, fid, ram, lote):
    fig, ax = plt.subplots(figsize=(6.3, 4))
    caja(ax, lat_alerta, "latencia_ms", log=True)
    ax.axhline(UMBRAL_MS, ls="--", color="gray", lw=1)
    ax.text(3.45, UMBRAL_MS * 1.1, "umbral 500 ms", ha="right", fontsize=9, color="gray")
    ax.set_ylabel("Latencia por alerta (ms, escala log)")
    fig.tight_layout(); fig.savefig(FIG / "fig_latencia_boxplot.png"); plt.close(fig)

    fig, axs = plt.subplots(1, 2, figsize=(6.5, 3.4))
    caja(axs[0], fid, "estabilidad_spearman"); axs[0].set_ylabel("Spearman entre repeticiones")
    caja(axs[1], fid, "estabilidad_top5_jaccard"); axs[1].set_ylabel("Jaccard top-5 entre repeticiones")
    for a in axs:
        a.tick_params(axis="x", labelsize=8)
    fig.tight_layout(); fig.savefig(FIG / "fig_estabilidad.png"); plt.close(fig)

    cur = pd.read_csv(RES / "explicabilidad" / "curvas_eliminacion.csv")
    fig, ax = plt.subplots(figsize=(6.3, 4))
    for v in VAR:
        c = cur[cur.variante == v].groupby("k")[["caida_shap", "caida_azar"]].mean()
        ax.plot(c.index, c.caida_shap, marker="o", ms=3, color=COL[v], label=NOM[v])
    c = cur[cur.variante == "treeshap"].groupby("k")["caida_azar"].mean()
    ax.plot(c.index, c, ls="--", color="gray", label="Eliminación aleatoria")
    ax.set_xlabel("Número de características eliminadas (k)")
    ax.set_ylabel("Caída del margen de ataque (log-odds)")
    ax.legend(frameon=False)
    fig.tight_layout(); fig.savefig(FIG / "fig_curvas_eliminacion.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.3, 4))
    caja(ax, ram, "ram_incremento_mb")
    ax.set_ylabel("Incremento de RAM durante la explicación (MB)")
    fig.tight_layout(); fig.savefig(FIG / "fig_ram.png"); plt.close(fig)

    imp = pd.read_csv(RES / "explicabilidad" / "importancia_global.csv", index_col=0)
    top = imp["treeshap"].sort_values(ascending=False).index[:12]
    fig, ax = plt.subplots(figsize=(6.3, 4.6))
    y = np.arange(len(top))
    for j, v in enumerate(VAR):
        ax.barh(y + (j - 1) * 0.27, imp.loc[top, v], height=0.27, color=COL[v], label=NOM[v])
    ax.set_yticks(y, top); ax.invert_yaxis()
    ax.set_xlabel("Importancia media |SHAP| (log-odds)")
    ax.legend(frameon=False, fontsize=9)
    fig.tight_layout(); fig.savefig(FIG / "fig_importancia_global.png"); plt.close(fig)


if __name__ == "__main__":
    main()
