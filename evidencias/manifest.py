"""Genera el manifiesto de evidencias del examen SIS233.

Uso:
    python -I manifest.py evidencias              # crea evidencias/MANIFIESTO.csv
    python -I manifest.py evidencias --verificar  # comprueba que nada cambió

El manifiesto lista cada archivo con su ruta relativa, tamaño en bytes y
huella SHA-256. Si un archivo se modifica después, su huella deja de coincidir.
"""
import argparse
import csv
import hashlib
import sys
from pathlib import Path

NOMBRE = "MANIFIESTO.csv"


def sha256(ruta: Path) -> str:
    h = hashlib.sha256()
    with ruta.open("rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def archivos(carpeta: Path):
    for ruta in sorted(carpeta.rglob("*"), key=lambda p: p.as_posix()):
        if ruta.is_file() and ruta.name != NOMBRE:
            yield ruta


def generar(carpeta: Path) -> int:
    filas = []
    for ruta in archivos(carpeta):
        rel = ruta.relative_to(carpeta).as_posix()
        filas.append((rel, ruta.stat().st_size, sha256(ruta)))
    with (carpeta / NOMBRE).open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["ruta", "bytes", "sha256"])
        w.writerows(filas)
    total = sum(b for _, b, _ in filas)
    print(f"{len(filas)} archivos, {total:,} bytes -> {carpeta / NOMBRE}")
    return 0


def verificar(carpeta: Path) -> int:
    with (carpeta / NOMBRE).open(encoding="utf-8") as f:
        esperado = {r["ruta"]: r["sha256"] for r in csv.DictReader(f)}
    actual = {r.relative_to(carpeta).as_posix(): r for r in archivos(carpeta)}
    errores = 0
    for rel, huella in esperado.items():
        if rel not in actual:
            print(f"FALTA      {rel}")
            errores += 1
        elif sha256(actual[rel]) != huella:
            print(f"CAMBIADO   {rel}")
            errores += 1
    for rel in sorted(set(actual) - set(esperado)):
        print(f"NO LISTADO {rel}")
        errores += 1
    print("OK: todo coincide" if errores == 0 else f"{errores} diferencias")
    return 1 if errores else 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("carpeta", type=Path)
    p.add_argument("--verificar", action="store_true")
    a = p.parse_args()
    if not a.carpeta.is_dir():
        print(f"No existe la carpeta {a.carpeta}", file=sys.stderr)
        return 2
    return verificar(a.carpeta) if a.verificar else generar(a.carpeta)


if __name__ == "__main__":
    sys.exit(main())
