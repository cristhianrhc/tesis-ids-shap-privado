"""Descarga un subconjunto representativo de CICIoT2023 (CSV originales por clase).

Fuente: espejo público en Hugging Face (bencorn/CIC-IoT-2023) de la carpeta CSV
oficial del Canadian Institute for Cybersecurity (Neto et al., 2023).
Se descargan los 4 archivos de tráfico benigno y, por cada uno de los 33 tipos de ataque, su archivo
de captura más pequeño (cada uno contiene miles de flujos, muy por encima de la cuota de ~152).
"""
import json
import sys
import urllib.request
from collections import defaultdict
from pathlib import Path

REPO = "bencorn/CIC-IoT-2023"
BASE = f"https://huggingface.co/datasets/{REPO}/resolve/main/"
N_BENIGNO = 4
DEST = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "datos" / "crudos" / "ciciot2023"


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    api = f"https://huggingface.co/api/datasets/{REPO}/tree/main/CSV/CSV?recursive=true"
    files = json.load(urllib.request.urlopen(api, timeout=120))
    por_clase = defaultdict(list)
    for f in files:
        if f["type"] == "file" and f["path"].endswith(".csv"):
            por_clase[f["path"].split("/")[2]].append(f)
    manifiesto = []
    for clase, lista in sorted(por_clase.items()):
        if clase == "Benign_Final":
            lista = sorted(lista, key=lambda x: x["path"])[:N_BENIGNO]
        else:
            # archivo de captura más pequeño de cada tipo de ataque (suficiente para la cuota de muestreo)
            lista = sorted(lista, key=lambda x: x["size"])[:1]
        acumulado = 0
        for f in lista:
            out = DEST / clase / Path(f["path"]).name
            out.parent.mkdir(parents=True, exist_ok=True)
            if not out.exists() or out.stat().st_size != f["size"]:
                print(f"descargando {f['path']} ({f['size']/1e6:.1f} MB)", flush=True)
                urllib.request.urlretrieve(BASE + f["path"], out)
            acumulado += f["size"]
            manifiesto.append({"clase": clase, "archivo": f["path"], "bytes": f["size"]})
    (DEST / "manifiesto_descarga.json").write_text(json.dumps(manifiesto, indent=1), encoding="utf-8")
    print("OK", len(manifiesto), "archivos")


if __name__ == "__main__":
    main()
