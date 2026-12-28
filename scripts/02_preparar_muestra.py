"""Construye la muestra estratificada de 10 000 instancias de CICIoT2023.

5 000 instancias benignas + 5 000 de ataque repartidas equitativamente entre los 33 tipos de
ataque (muestreo estratificado por tipo de ataque, semilla 42).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
RAW = RAIZ / "datos" / "crudos" / "ciciot2023"
OUT = RAIZ / "datos" / "procesados"
N_BENIGNO = 5000
N_ATAQUE = 5000
SEMILLA = 42


def cargar_clase(carpeta: Path) -> pd.DataFrame:
    dfs = [pd.read_csv(f, low_memory=False) for f in sorted(carpeta.glob("*.csv"))]
    return pd.concat(dfs, ignore_index=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEMILLA)
    clases = sorted(p for p in RAW.iterdir() if p.is_dir())
    poblacion, partes = [], []
    ataques = [c for c in clases if c.name != "Benign_Final"]
    print(f"{len(ataques)} tipos de ataque")
    cuota = {c.name: N_ATAQUE // len(ataques) for c in ataques}
    for c in ataques[: N_ATAQUE % len(ataques)]:
        cuota[c.name] += 1
    for c in clases:
        df = cargar_clase(c)
        df = df.replace([np.inf, -np.inf], np.nan).dropna().drop_duplicates()
        n = N_BENIGNO if c.name == "Benign_Final" else cuota[c.name]
        poblacion.append({"clase": c.name, "instancias_disponibles": len(df), "muestreadas": min(n, len(df))})
        if len(df) < n:
            print(f"AVISO: {c.name} solo tiene {len(df)} filas", file=sys.stderr)
        idx = rng.choice(len(df), size=min(n, len(df)), replace=False)
        s = df.iloc[idx].copy()
        s["tipo"] = "Benign" if c.name == "Benign_Final" else c.name
        partes.append(s)
        print(f"{c.name:28s} disp={len(df):8d} muestra={len(s)}")
    m = pd.concat(partes, ignore_index=True)
    if "label" in m.columns:
        m = m.drop(columns=["label"])
    m["y"] = (m["tipo"] != "Benign").astype(int)
    m = m.sample(frac=1.0, random_state=SEMILLA).reset_index(drop=True)
    m.to_csv(OUT / "muestra_ciciot2023_10k.csv", index=False)
    pd.DataFrame(poblacion).to_csv(OUT / "distribucion_muestreo.csv", index=False)
    print("Muestra:", m.shape, m["y"].value_counts().to_dict())


if __name__ == "__main__":
    main()
