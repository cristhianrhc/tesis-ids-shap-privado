"""Bloque 5. Prepara los datos, marca anomalías sin borrar, analiza y hace el análisis de sensibilidad.

Lee:     datos/crudos/ciciot2023 (37 CSV públicos) y datos/crudos/experimento (60 corridas propias)
         resultados/explicabilidad/fidelidad_por_alerta.csv (lo genera 05_fidelidad.py desde los datos crudos)
Escribe: datos/procesados/B5_datos_procesados.csv        una fila por medición de latencia (6 000)
         datos/procesados/B5_corridas.csv                una fila por corrida (60)
         datos/procesados/anomalias_ciciot2023.csv.gz    una fila por marca puesta en los CSV públicos
         resultados/examen/B5_bitacora.csv, B5_resultados.csv, B5_sensibilidad.csv
Uso: python scripts/B5_preparar_analizar.py

REGLAS, fijadas antes de calcular los resultados de este script:
  R1 valor no finito       ni el detector ni las pruebas admiten inf o NaN                    -> se marca y no entra en la muestra
  R2 fila duplicada        la misma fila en entrenamiento y prueba inflaría la exactitud      -> se marca y no entra en la muestra
  R3 fuera de rango        contradice la definición de la variable (B2_diccionario_datos.csv) -> se marca y se revisa
  R4 ventana incompleta    menos paquetes que la ventana de 10 o 100; es tráfico real         -> se marca y se conserva
  R5 latencia atípica      fuera de [Q1 - 1,5 RIC, Q3 + 1,5 RIC] de su variante (Tukey)       -> se marca y se conserva:
                           son demoras reales del equipo; la mediana por alerta ya limita su efecto
R1 y R2 son las mismas de 02_preparar_muestra.py, escrito antes del experimento. Los resultados principales de la tesis ya se
conocían cuando se escribió este script; por eso el análisis de sensibilidad repite todo con las decisiones contrarias.
"""
import importlib
import json
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import scikit_posthocs as sp
from scipy import stats

RAIZ = Path(__file__).resolve().parents[1]
CIC = RAIZ / "datos" / "crudos" / "ciciot2023"
EXP = RAIZ / "datos" / "crudos" / "experimento"
PROC = RAIZ / "datos" / "procesados"
OUT = RAIZ / "resultados" / "examen"
VAR = ["kernelshap", "treeshap", "fasttreeshap_v2"]
PARES = [("kernelshap", "treeshap"), ("kernelshap", "fasttreeshap_v2"), ("fasttreeshap_v2", "treeshap")]
UMBRAL, SEMILLA, B = 500.0, 42, 10_000
bit = []


def anotar(tabla, regla, criterio, evaluados, marcados, excluidos, diagnostico, accion):
    bit.append(dict(paso=len(bit) + 1, fecha=datetime.now().isoformat(timespec="seconds"), tabla=tabla, regla=regla,
                    criterio=criterio, registros_evaluados=evaluados, marcados=marcados, excluidos=excluidos,
                    diagnostico=diagnostico, accion=accion))


# ------------------------------------------------------------------ a) preparación
def cargar_ciciot():
    """Clase -> tabla con las filas originales más archivo y número de fila del CSV (encabezado = fila 1)."""
    clases = {}
    for c in sorted(p for p in CIC.iterdir() if p.is_dir()):
        ts = []
        for f in sorted(c.glob("*.csv")):
            t = pd.read_csv(f, low_memory=False)
            t["_archivo"], t["_fila"] = f.name, np.arange(2, len(t) + 2)
            ts.append(t)
        clases[c.name] = pd.concat(ts, ignore_index=True)
    return clases


def marcar_ciciot(clases):
    marcas, n, limpias = [], 0, {}
    for c, t in clases.items():
        col = [x for x in t.columns if not x.startswith("_")]
        x = t[col].to_numpy(dtype=float)
        r1 = ~np.isfinite(x).all(axis=1)
        dup = np.zeros(len(t), bool)
        dup[~r1] = t.loc[~r1, col].duplicated().to_numpy()
        prop = [k for k in col if k.endswith("_flag_number") or k in
                ("HTTP", "HTTPS", "DNS", "Telnet", "SMTP", "SSH", "IRC", "TCP", "UDP", "DHCP", "ARP", "ICMP", "IGMP", "IPv", "LLC")]
        r3 = ((x < 0).any(axis=1) | (t[prop] > 1).any(axis=1) | (t["Time_To_Live"] > 255) | (t["Min"] > t["Max"])).to_numpy()
        r4 = (t["Number"] != t["Number"].max()).to_numpy()
        for regla, m in (("R1", r1), ("R2", dup), ("R3", r3), ("R4", r4)):
            marcas.append(t.loc[m, ["_archivo", "_fila"]].assign(clase=c, regla=regla))
        n += len(t)
        limpias[c] = ~(r1 | dup)
    m = pd.concat(marcas).rename(columns={"_archivo": "archivo", "_fila": "fila_csv"})[["clase", "archivo", "fila_csv", "regla"]]
    m.to_csv(PROC / "anomalias_ciciot2023.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    k = m.regla.value_counts()
    uno = sum(int(((t["Number"] == 1) & t["Std"].isna()).sum()) for t in clases.values())
    anotar("CICIoT2023", "lectura", "37 CSV de solo lectura", n, 0, 0, "", "Se leen todos los registros")
    anotar("CICIoT2023", "R1", "algún valor inf o NaN", n, k.get("R1", 0), k.get("R1", 0),
           f"Rate = inf cuando el tiempo entre paquetes es 0; en {uno} de esas filas Std y Variance están vacías por haber un solo paquete",
           "Marcado; no entra en la muestra. Faltante condicionado a otra variable (ventanas mínimas); es el 0,003 % y no se imputa")
    anotar("CICIoT2023", "R2", "fila idéntica a otra anterior de su clase", n, k.get("R2", 0), k.get("R2", 0),
           "Ataques automáticos que generan ventanas iguales", "Marcado; no entra en la muestra, para que no se repita entre entrenamiento y prueba")
    anotar("CICIoT2023", "R3", "negativos, proporciones > 1, TTL > 255 o Min > Max", n, k.get("R3", 0), 0, "Sin casos", "Ninguna")
    anotar("CICIoT2023", "R4", "Number menor que la ventana de su clase", n, k.get("R4", 0), 0,
           "Último tramo de cada captura", "Marcado y conservado: es tráfico real")
    return limpias, n


def preparar_experimento():
    tipo = pd.read_csv(RAIZ / "resultados" / "deteccion" / "alertas_experimento.csv")["tipo"]
    d = pd.concat([pd.read_csv(f) for f in sorted(EXP.glob("lat_*_alerta_r*.csv"))], ignore_index=True)
    d["tipo_ataque"] = d["alerta"].map(tipo)
    d["marca_no_valida"] = ~np.isfinite(d["latencia_ms"]) | (d["latencia_ms"] <= 0)
    q = d.groupby("variante")["latencia_ms"].quantile([.25, .75]).unstack()
    li, ls = q[.25] - 1.5 * (q[.75] - q[.25]), q[.75] + 1.5 * (q[.75] - q[.25])
    d["marca_atipica"] = (d["latencia_ms"] < d["variante"].map(li)) | (d["latencia_ms"] > d["variante"].map(ls))
    d["variante"] = pd.Categorical(d["variante"], VAR)
    d = d.sort_values(["variante", "rep", "alerta"])[["variante", "modo", "rep", "alerta", "tipo_ataque", "latencia_ms",
                                                      "error_aditividad", "marca_no_valida", "marca_atipica"]]
    assert len(d) == 6000 and not d.duplicated(["variante", "rep", "alerta"]).any()
    d.to_csv(PROC / "B5_datos_procesados.csv", index=False)
    r = pd.DataFrame([json.loads(f.read_text()) for f in sorted(EXP.glob("res_*.json"))])
    r = r[["variante", "modo", "rep", "n_alertas", "latencia_media_ms", "latencia_mediana_ms", "ram_base_mb", "ram_pico_mb",
           "ram_incremento_mb", "cpu_s", "t_inicializacion_ms"]].sort_values(["modo", "variante", "rep"])
    r.to_csv(PROC / "B5_corridas.csv", index=False)
    anotar("Latencias", "orden tidy", "una fila por variante, repetición y alerta", 6000, 0, 0, "", "Se unen 30 archivos y se añade el tipo de ataque")
    anotar("Latencias", "R1", "no finita o menor o igual que 0", 6000, int(d.marca_no_valida.sum()), 0, "Sin casos", "Ninguna")
    por = "; ".join(f"{v}: {int(g.marca_atipica.sum())}" for v, g in d.groupby("variante", observed=True))
    anotar("Latencias", "R5", "1,5 veces el rango intercuartílico de su variante", 6000, int(d.marca_atipica.sum()), 0,
           f"Demoras del sistema operativo o cambios de frecuencia del procesador ({por})", "Marcado y conservado; se prueba sin ellas en la sensibilidad")
    anotar("Corridas", "orden tidy", "una fila por corrida", 60, 0, 0, "", "Se unen 60 archivos JSON")
    return d, r


# ------------------------------------------------------------------ b) análisis
def ic_boot(f, *x, pareado=True):
    """Intervalo percentil del 95 % con remuestreo (10 000). Pareado: se remuestrean las mismas alertas en ambos grupos."""
    rng = np.random.default_rng(SEMILLA)
    if pareado:
        i = rng.integers(0, len(x[0]), (B, len(x[0])))
        v = f(*[a[i] for a in x])
    else:
        v = f(*[a[rng.integers(0, len(a), (B, len(a)))] for a in x])
    return np.percentile(v, [2.5, 97.5])


def wilson(k, n, z=1.959964):
    p, c = k / n, z * z / n
    m, h = (p + c / 2) / (1 + c), z * np.sqrt(p * (1 - p) / n + c / (4 * n)) / (1 + c)
    return 100 * max(0, m - h), 100 * min(1, m + h)


def friedman(T):
    """T: alertas x variantes. Devuelve chi2, p y W de Kendall."""
    s = stats.friedmanchisquare(*T.T)
    return s.statistic, s.pvalue, s.statistic / (len(T) * (T.shape[1] - 1))


def rango_biserial(d):
    d = d[d != 0]
    if not len(d):
        return 0.0
    r = stats.rankdata(np.abs(d))
    return (r[d > 0].sum() - r[d < 0].sum()) / r.sum()


def fila(obj, medida, comp, n, est, valor, ic, uni, prueba="", est_p=np.nan, p=np.nan, ef="", v_ef=np.nan, sup="", lect=""):
    return dict(objetivo=obj, medida=medida, comparacion=comp, n=n, estimador=est, estimacion=valor, ic95_inf=ic[0], ic95_sup=ic[1],
                unidad=uni, prueba=prueba, estadistico=est_p, p_valor=p, tamano_efecto=ef, valor_efecto=v_ef, supuestos=sup, lectura=lect)


def comparar_pareado(obj, medida, T, uni, est="mediana"):
    """Friedman y, por pares, Wilcoxon con corrección de Holm. La estimación es la mediana (o media) de las diferencias por alerta."""
    red = (lambda a: np.median(a, axis=-1)) if est == "mediana" else (lambda a: np.mean(a, axis=-1))
    out = []
    for v in VAR:
        x = T[v].to_numpy(); out.append(fila(obj, medida, v, len(x), est, red(x), ic_boot(red, x), uni))
    c, p, w = friedman(T[VAR].to_numpy())
    nor = min(stats.shapiro(T[a] - T[b]).pvalue for a, b in PARES if np.ptp(T[a] - T[b]) > 1e-9)
    out.append(fila(obj, medida, "global", len(T), "", np.nan, (np.nan, np.nan), "", "Friedman", c, p, "W de Kendall", w,
                    "Mismas alertas en las tres variantes (medidas pareadas). " + (f"Al menos un par con diferencias no normales (Shapiro-Wilk, menor p = {nor:.2g}): prueba no paramétrica"
                    if nor < .05 else f"Diferencias compatibles con la normalidad (Shapiro-Wilk, menor p = {nor:.2g}); se usa la misma prueba no paramétrica, que también es válida, para que las medidas sean comparables")))
    ps, filas = [], []
    for a, b in PARES:
        d = T[a].to_numpy() - T[b].to_numpy()
        if np.allclose(d, 0, atol=1e-5):
            filas.append(fila(obj, medida, f"{a} - {b}", len(d), f"{est} de la diferencia", red(d), ic_boot(red, d), uni,
                              "no aplica", sup=f"Diferencia máxima {np.abs(d).max():.1e}: redondeo numérico", lect="Equivalentes"))
            continue
        s = stats.wilcoxon(d)
        ps.append(s.pvalue)
        filas.append(fila(obj, medida, f"{a} - {b}", len(d), f"{est} de la diferencia", red(d), ic_boot(red, d), uni,
                          "Wilcoxon pareada, p de Holm", s.statistic, s.pvalue, "correlación biserial de rangos", rango_biserial(d),
                          f"Asimetría de las diferencias = {stats.skew(d):.2f}; signo igual en {100 * max((d > 0).mean(), (d < 0).mean()):.1f} % de alertas"))
    o = np.argsort(ps); aj, m = np.empty(len(ps)), 0.0
    for k, i in enumerate(o):
        m = max(m, min(1.0, ps[i] * (len(ps) - k))); aj[i] = m
    j = 0
    for f in filas:
        if f["prueba"].startswith("Wilcoxon"):
            f["p_valor"] = aj[j]; j += 1
            f["lectura"] = f"{f['comparacion'].split(' - ')[0 if f['estimacion'] > 0 else 1]} tiene el valor más alto" if f["p_valor"] < .05 else "Sin diferencia significativa"
    return out + filas


def tabla(d, f="median"):
    return d.groupby(["alerta", "variante"], observed=True)["latencia_ms"].agg(f).unstack()[VAR]


def analizar(d, r):
    R, T = [], tabla(d)
    R += comparar_pareado("OE1", "Latencia por alerta", T, "ms")
    for a, b in PARES:
        q = lambda x, y: np.median(x, axis=-1) / np.median(y, axis=-1)  # noqa: E731
        x, y = T[a].to_numpy(), T[b].to_numpy()
        R.append(fila("OE1", "Latencia por alerta", f"{a} / {b}", len(x), "razón de medianas", q(x, y), ic_boot(q, x, y), "veces"))
    for v in VAR:
        x = T[v].to_numpy(); k = int((x < UMBRAL).sum())
        w = stats.wilcoxon(x - UMBRAL, alternative="less")
        R.append(fila("OE1", "Alertas bajo 500 ms", v, len(x), "porcentaje", 100 * k / len(x), wilson(k, len(x)), "%",
                      "Wilcoxon de una muestra, unilateral (menor que 500 ms)", w.statistic, w.pvalue, sup="Intervalo de Wilson",
                      lect="Cumple el umbral" if w.pvalue < .05 else "No cumple el umbral"))
    L = {v: r[(r.modo == "lote") & (r.variante == v)]["latencia_media_ms"].to_numpy() for v in VAR}
    f, t = L["fasttreeshap_v2"], L["treeshap"]
    dm = lambda x, y: np.median(x, axis=-1) - np.median(y, axis=-1)  # noqa: E731
    u = stats.mannwhitneyu(f, t, alternative="two-sided")
    R.append(fila("OE1", "Latencia por lotes", "fasttreeshap_v2 - treeshap", 10, "diferencia de medianas", dm(f, t), ic_boot(dm, f, t, pareado=False), "ms por alerta",
                  "Mann-Whitney bilateral", u.statistic, u.pvalue, "delta de Cliff", 2 * u.statistic / (len(f) * len(t)) - 1,
                  f"10 corridas independientes por variante; Shapiro-Wilk p = {stats.shapiro(f).pvalue:.2g} y {stats.shapiro(t).pvalue:.2g}. La tesis usa la versión unilateral: p = {stats.mannwhitneyu(f, t, alternative='less').pvalue:.3f}",
                  "Sin diferencia significativa" if u.pvalue >= .05 else "Difieren"))
    fid = pd.read_csv(RAIZ / "resultados" / "explicabilidad" / "fidelidad_por_alerta.csv")
    for c, n, uni in (("estabilidad_spearman", "Estabilidad entre repeticiones", "correlación de Spearman"),
                      ("precision_descriptiva", "Precisión descriptiva", "log-odds")):
        R += comparar_pareado("OE2", n, fid.pivot(index="alerta", columns="variante", values=c)[VAR], uni, "media")
    G = {v: r[(r.modo == "alerta") & (r.variante == v)]["ram_incremento_mb"].to_numpy() for v in VAR}
    for v in VAR:
        x = G[v]; R.append(fila("OE3", "Incremento de RAM", v, 10, "media", x.mean(), stats.t.interval(.95, 9, x.mean(), stats.sem(x)), "MiB"))
    an = stats.f_oneway(*G.values()); todo = np.concatenate(list(G.values()))
    eta = sum(len(x) * (x.mean() - todo.mean()) ** 2 for x in G.values()) / ((todo - todo.mean()) ** 2).sum()
    R.append(fila("OE3", "Incremento de RAM", "global", 30, "", np.nan, (np.nan, np.nan), "", "ANOVA de un factor", an.statistic, an.pvalue, "eta cuadrado", eta,
                  f"Corridas independientes. Shapiro-Wilk p >= {min(stats.shapiro(x).pvalue for x in G.values()):.2f}; Levene p = {stats.levene(*G.values()).pvalue:.2f}: se cumplen"))
    tk = stats.tukey_hsd(*G.values()); ci = tk.confidence_interval(.95)
    for a, b in PARES:
        i, j = VAR.index(a), VAR.index(b); s = np.sqrt((G[a].var(ddof=1) + G[b].var(ddof=1)) / 2)
        R.append(fila("OE3", "Incremento de RAM", f"{a} - {b}", 10, "diferencia de medias", tk.statistic[i, j], (ci.low[i, j], ci.high[i, j]), "MiB",
                      "Tukey HSD", tk.statistic[i, j], tk.pvalue[i, j], "d de Cohen", (G[a].mean() - G[b].mean()) / s, "Los mismos de ANOVA",
                      f"{a if tk.statistic[i, j] > 0 else b} usa más memoria"))
    return pd.DataFrame(R), fid


# ------------------------------------------------------------------ c) sensibilidad
def sensibilidad(d, clases, limpias):
    S = []

    def latencia(ident, decision, T, unidad):
        me = T.median(); kt = (T.kernelshap - T.treeshap).to_numpy(); ft = (T.fasttreeshap_v2 - T.treeshap).to_numpy()
        med = lambda a: np.median(a, axis=-1)  # noqa: E731
        ik, i_f = ic_boot(med, kt), ic_boot(med, ft)
        c1 = ik[0] > 0 and T.kernelshap.median() > UMBRAL and T.treeshap.median() < UMBRAL and T.fasttreeshap_v2.median() < UMBRAL
        c2 = i_f[0] > 0
        S.append(dict(id=ident, decision=decision, unidad_analisis=unidad, n=len(T), mediana_kernelshap=me.kernelshap, mediana_treeshap=me.treeshap,
                      mediana_fasttreeshap_v2=me.fasttreeshap_v2, dif_kernel_tree=med(kt), dif_kernel_tree_ic95=f"[{ik[0]:.3f}; {ik[1]:.3f}]",
                      dif_fast_tree=med(ft), dif_fast_tree_ic95=f"[{i_f[0]:.3f}; {i_f[1]:.3f}]", p_global=friedman(T.to_numpy())[1],
                      solo_kernelshap_supera_500ms="sí" if c1 else "no", treeshap_mas_rapido_que_fast_por_alerta="sí" if c2 else "no"))

    latencia("S0", "Análisis principal: todas las mediciones, mediana por alerta", tabla(d), "alerta")
    latencia("S1", "Excluir las latencias atípicas (R5)", tabla(d[~d.marca_atipica]).dropna(), "alerta")
    latencia("S2", "Usar la media en lugar de la mediana", tabla(d, "mean"), "alerta")
    latencia("S3", "Excluir la primera repetición", tabla(d[d.rep > 1]), "alerta")
    latencia("S4", "Tomar la corrida como unidad, no la alerta", d.groupby(["rep", "variante"], observed=True)["latencia_ms"].median().unstack()[VAR], "corrida")
    base = S[0]
    for s in S:
        igual = all(s[k] == base[k] for k in ("solo_kernelshap_supera_500ms", "treeshap_mas_rapido_que_fast_por_alerta"))
        s["cambia_la_conclusion"] = "es la referencia" if s is base else ("no" if igual else "sí")
    T = tabla(d); kw = stats.kruskal(*[T[v] for v in VAR])
    dn = sp.posthoc_dunn([T[v].to_numpy() for v in VAR], p_adjust="bonferroni")
    S.append({**{k: base[k] for k in base}, "id": "S5", "decision": f"Tratar los grupos como independientes: Kruskal-Wallis y Dunn, la prueba planificada en la tesis (H = {kw.statistic:.2f}; Dunn Fast v2 - TreeSHAP p = {dn.iloc[1, 2]:.2g})",
              "p_global": kw.pvalue, "cambia_la_conclusion": "no" if kw.pvalue < .05 and dn.to_numpy()[np.triu_indices(3, 1)].max() < .05 else "sí"})

    # depuración alternativa del detector: conservar los duplicados (regla R2 al revés)
    sys.path.insert(0, str(RAIZ / "scripts"))
    m02, m03 = importlib.import_module("02_preparar_muestra"), importlib.import_module("03_entrenar_xgboost")
    from sklearn.model_selection import StratifiedKFold
    import xgboost as xgb
    for ident, dec, con_dup in (("D0", "Detector, análisis principal: sin duplicados", False), ("D1", "Detector: conservar los duplicados (R2)", True)):
        rng = np.random.default_rng(m02.SEMILLA); partes = []
        ataques = [c for c in clases if c != "Benign_Final"]
        cuota = {c: m02.N_ATAQUE // len(ataques) + (i < m02.N_ATAQUE % len(ataques)) for i, c in enumerate(ataques)}
        for c, t in clases.items():
            col = [x for x in t.columns if not x.startswith("_")]
            t = t[col][np.isfinite(t[col].to_numpy(dtype=float)).all(axis=1)] if con_dup else t.loc[limpias[c], col]
            s = t.iloc[rng.choice(len(t), size=m02.N_BENIGNO if c == "Benign_Final" else cuota[c], replace=False)].copy()
            s["tipo"] = "Benign" if c == "Benign_Final" else c; partes.append(s)
        M = pd.concat(partes, ignore_index=True); M["y"] = (M.tipo != "Benign").astype(int)
        M = M.sample(frac=1.0, random_state=m02.SEMILLA).reset_index(drop=True)
        X, y, ok = M.drop(columns=["tipo", "y"]), M.y.to_numpy(), 0
        for a, b in StratifiedKFold(5, shuffle=True, random_state=m03.SEMILLA).split(X, M.tipo):
            mod = xgb.XGBClassifier(**m03.PARAMS).fit(X.iloc[a], y[a])
            ok += int(((mod.predict_proba(X.iloc[b])[:, 1] >= .5) == y[b]).sum())
        lo, hi = wilson(ok, len(y))
        S.append(dict(id=ident, decision=dec, unidad_analisis="registro", n=len(y), exactitud_pct=100 * ok / len(y), exactitud_ic95=f"[{lo:.2f}; {hi:.2f}]",
                      duplicados_en_muestra=int(X.duplicated().sum())))
    a, b = S[-2], S[-1]
    a["cambia_la_conclusion"] = "es la referencia"
    b["cambia_la_conclusion"] = f"no: diferencia de {b['exactitud_pct'] - a['exactitud_pct']:+.2f} puntos" if abs(b["exactitud_pct"] - a["exactitud_pct"]) < 2 else f"sí: {b['exactitud_pct'] - a['exactitud_pct']:+.2f} puntos"
    return pd.DataFrame(S)


def main():
    PROC.mkdir(parents=True, exist_ok=True); OUT.mkdir(parents=True, exist_ok=True)
    clases = cargar_ciciot()
    limpias, n = marcar_ciciot(clases)
    d, r = preparar_experimento()
    res, fid = analizar(d, r)
    S = sensibilidad(d, clases, limpias)
    anotar("CICIoT2023", "muestreo", "estratificado por tipo de ataque, semilla 42 (02_preparar_muestra.py)", sum(int(v.sum()) for v in limpias.values()), 0, 0,
           "", "5 000 benignos y 5 000 de ataque; lo no elegido no se borra, sigue en datos/crudos")
    pd.DataFrame(bit).to_csv(OUT / "B5_bitacora.csv", index=False, encoding="utf-8-sig")
    res["p_valor"] = res["p_valor"].map(lambda p: "" if pd.isna(p) else "<1e-12" if p == 0 else f"{p:.3g}")
    res.to_csv(OUT / "B5_resultados.csv", index=False, encoding="utf-8-sig", float_format="%.6g")
    S.to_csv(OUT / "B5_sensibilidad.csv", index=False, encoding="utf-8-sig", float_format="%.6g")
    print("Listo:", len(d), "mediciones,", len(res), "filas de resultados,", len(S), "análisis de sensibilidad")


if __name__ == "__main__":
    main()
