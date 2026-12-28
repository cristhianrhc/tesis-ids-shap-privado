# B3. Ficha de recolección

**1. Datos públicos.** El 09-12-2026, Cristhian Rodrigo Halanoca Condori descargó, con `01_descargar_dataset.py`, 37 archivos CSV de CICIoT2023 desde la réplica `bencorn/CIC-IoT-2023`, revisión `dac6afc7`: 4 de tráfico benigno y 1 por cada uno de los 33 ataques (el más pequeño de cada tipo). Los generó el Canadian Institute for Cybersecurity (Neto et al., 2023).

**2. Mediciones en la laptop.** El 09-12-2026, entre las 13:02 y las 14:08, `04b_ejecutar_experimento.py` hizo 60 corridas: 3 variantes × 10 repeticiones × 2 modos.

**3. Mediciones en la Raspberry Pi 5.** El 18-12-2026 se repitieron las mismas 60 corridas en una placa de 8 GB.

## Integridad
- `B3_hashes_crudos.txt` tiene el SHA-256 de los **398 archivos** de `datos/crudos/`: 37 CSV, 1 manifiesto de descarga y 360 archivos de mediciones.
- Los 37 CSV se compararon el 20-12-2026 con los identificadores que publica la réplica: **los 37 coinciden** (20 por SHA-256 y 17 por SHA-1 de git, el que usa la réplica para archivos pequeños).
- Para comprobarlo: `python scripts/B3_calcular_hashes.py --verificar --origen`, o `sha256sum -c` desde la raíz del repositorio.

## Observaciones declaradas
- El registro de la primera descarga dice 35 archivos; el conjunto final tiene 37, todos con fecha del 09-12-2026 y verificados contra el origen. El script y el manifiesto se corrigieron después a 37.
- Los hashes se calcularon el 20-12-2026, no el día de la recolección. En los CSV, la comparación con el origen demuestra que no cambiaron. En las mediciones propias, los hashes garantizan la integridad solo desde esa fecha.
