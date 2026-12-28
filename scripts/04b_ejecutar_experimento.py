"""Orquesta todas las corridas del experimento: 3 variantes x R repeticiones x 2 modos.

Cada corrida se lanza en un proceso independiente (medición de RAM limpia). El orden de las
variantes se aleatoriza dentro de cada repetición para evitar sesgos por deriva térmica o de carga.
"""
import random
import subprocess
import sys
import time
from pathlib import Path

R = 10
VARIANTES = ["kernelshap", "treeshap", "fasttreeshap_v2"]
AQUI = Path(__file__).resolve().parent
COR = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else AQUI.parent / "datos" / "crudos" / "experimento"


def main():
    rnd = random.Random(2026)
    for modo in ["alerta", "lote"]:
        for rep in range(1, R + 1):
            orden = VARIANTES[:]
            rnd.shuffle(orden)
            for v in orden:
                if (COR / f"res_{v}_{modo}_r{rep:02d}.json").exists():
                    continue
                t = time.time()
                r = subprocess.run([sys.executable, str(AQUI / "04_experimento_shap.py"), "--variante", v,
                                    "--rep", str(rep), "--modo", modo, "--salida", str(COR)], capture_output=True, text=True)
                estado = "OK" if r.returncode == 0 else "ERROR " + r.stderr[-300:]
                print(f"{modo} rep={rep:02d} {v:16s} {time.time() - t:6.1f}s {estado}", flush=True)


if __name__ == "__main__":
    main()
