"""Calcula el SHA-256 de cada archivo de datos/crudos/ y contrasta los de CICIoT2023 con los publicados por la réplica.

Uso: python scripts/B3_calcular_hashes.py            escribe resultados/examen/B3_hashes_crudos.txt
     python scripts/B3_calcular_hashes.py --verificar compara el disco con ese archivo
     agregar --origen para contrastar también con la API de Hugging Face (necesita internet)
"""
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
CRUDOS = RAIZ / "datos" / "crudos"
SALIDA = RAIZ / "resultados" / "examen" / "B3_hashes_crudos.txt"
API = "https://huggingface.co/api/datasets/bencorn/CIC-IoT-2023/tree/main/CSV/CSV?recursive=true"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while b := f.read(1 << 20):
            h.update(b)
    return h.hexdigest()


def sha1_git(p):
    """Identificador con el que la réplica publica los archivos pequeños (los que no usan LFS)."""
    b = p.read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()


def main():
    actual = {p.relative_to(RAIZ).as_posix(): sha(p) for p in sorted(CRUDOS.rglob("*")) if p.is_file()}
    if "--verificar" in sys.argv:
        previo = dict(reversed(x.split("  ", 1)) for x in SALIDA.read_text(encoding="utf-8").splitlines())
        malos = [k for k in previo if actual.get(k) != previo[k]] + [k for k in actual if k not in previo]
        print(f"{len(previo)} registrados, {len(malos)} con diferencias", malos[:5])
        fallo = bool(malos)
    else:
        SALIDA.parent.mkdir(parents=True, exist_ok=True)
        SALIDA.write_text("".join(f"{h}  {k}\n" for k, h in actual.items()), encoding="utf-8", newline="\n")
        print(len(actual), "archivos en", SALIDA)
        fallo = False
    if "--origen" in sys.argv:
        remoto = {f["path"].split("CSV/CSV/")[1]: f for f in json.load(urllib.request.urlopen(API, timeout=120))
                  if f["type"] == "file"}
        n256 = n1 = mal = 0
        for k, h in actual.items():
            if not k.endswith(".pcap.csv"):
                continue
            r = remoto[k.split("ciciot2023/")[1]]
            if "lfs" in r:
                ok = r["lfs"]["oid"] == h; n256 += ok
            else:
                ok = r["oid"] == sha1_git(RAIZ / k); n1 += ok
            mal += not ok
        print(f"origen: {n256} coinciden por SHA-256 y {n1} por SHA-1 de git; {mal} no coinciden")
        fallo = fallo or bool(mal)
    sys.exit(fallo)


if __name__ == "__main__":
    main()
