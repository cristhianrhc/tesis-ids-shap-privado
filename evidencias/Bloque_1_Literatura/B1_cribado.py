"""Cribado reproducible de las búsquedas exportadas (IEEE.csv y Science.ris) del bloque 1.

Uso: python B1_cribado.py   (en la carpeta del bloque 1). Imprime cuántos registros pasan cada filtro.
Filtro 1: el título o resumen menciona SHAP y algún aspecto de costo, tiempo o equipos limitados.
Filtro 2: el título o resumen compara métodos o variantes de explicación, o menciona su tiempo o costo.
Los candidatos del filtro 2 se leyeron completos (resumen) y se eligieron a mano según los criterios de la bitácora.
"""
import re
from pathlib import Path

import pandas as pd

AQUI = Path(__file__).resolve().parent
F1 = r"latenc|computational cost|inference time|explanation time|resource-constrained|edge|raspberry|lightweight|real-time"
F2 = (r"treeshap|kernelshap|kernel shap|tree shap|fast ?treeshap|explanation time|time to explain|explanation latency|"
      r"explanation overhead|computational (?:cost|overhead|complexity) of (?:shap|xai|explan)|explanation cost|"
      r"compar\w+ (?:of )?(?:shap|xai|explainab|explanation) (?:methods|techniques|variants)|lime and shap|shap and lime")


def leer_ris(p):
    filas = []
    for r in p.read_text(encoding="utf-8").split("ER  -"):
        g = lambda k: " ".join(l[6:].strip() for l in r.splitlines() if l.startswith(k + "  - "))  # noqa: E731
        if g("TY"):
            filas.append({"titulo": g("T1") or g("TI"), "resumen": g("AB")})
    return pd.DataFrame(filas)


ieee = pd.read_csv(AQUI / "IEEE.csv").rename(columns={"Document Title": "titulo", "Abstract": "resumen"})
for nombre, t in (("IEEE Xplore", ieee), ("ScienceDirect", leer_ris(AQUI / "Science.ris"))):
    tx = (t["titulo"].fillna("") + " " + t["resumen"].fillna("")).str.lower()
    f1 = tx.str.contains("shap") & tx.str.contains(F1)
    f2 = tx.str.contains(F2)
    print(f"{nombre}: {len(t)} exportados; filtro 1 (SHAP y costo o borde) = {int(f1.sum())}; filtro 2 (compara o mide el tiempo) = {int(f2.sum())}")
