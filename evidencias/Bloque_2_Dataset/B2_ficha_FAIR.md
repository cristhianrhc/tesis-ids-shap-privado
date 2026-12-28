# B2. Ficha FAIR de los datos

El proyecto usa dos conjuntos: **A**, público y hecho por terceros; **B**, las mediciones propias.

| Metadato | A. CICIoT2023 (subconjunto) | B. Mediciones del experimento SHAP |
|---|---|---|
| **Identificador** | Artículo: https://doi.org/10.3390/s23135941. Página oficial: https://www.unb.ca/cic/datasets/iotdataset-2023.html. El conjunto no tiene un DOI propio en esas fuentes | **Pendiente:** aún no está publicado. Mientras tanto se identifica por sus SHA-256 (`B3_hashes_crudos.txt`) |
| **Licencia** | La página oficial pide citar el artículo, pero no muestra una licencia explícita. La réplica declara `cc`, sin indicar cuál. Consultado el 20-12-2026 | **Pendiente:** el autor debe elegirla (sugerida: CC BY 4.0 para datos y MIT para código) |
| **Formato abierto** | CSV | CSV, JSON y NPY (formato abierto de NumPy) |
| **Procedencia** | Canadian Institute for Cybersecurity, Universidad de New Brunswick (Neto et al., 2023). Descargado de https://huggingface.co/datasets/bencorn/CIC-IoT-2023 | `04b_ejecutar_experimento.py`, en la laptop y en una Raspberry Pi 5 |
| **Versión** | Revisión `dac6afc7c1f6242202abf6059932e4c4d166e662` de la réplica; descarga del 09-12-2026 | Laptop: 09-12-2026. Raspberry Pi 5: 18-12-2026 |
| **Tamaño** | 37 archivos, 3 473 372 registros, 39 variables | 60 corridas por equipo |

## Cómo cumple cada principio
| Principio | Estado | Detalle |
|---|---|---|
| Localizable | Parcial | A tiene enlaces públicos. B todavía no tiene un identificador público |
| Accesible | Parcial | A se descarga sin registro con `01_descargar_dataset.py`. B está en el repositorio local |
| Interoperable | Sí | Formatos abiertos y `B2_diccionario_datos.csv` con unidades y valores permitidos |
| Reutilizable | Parcial | Procedencia, versión y código documentados; falta la licencia de B |

## Referencias
Neto, E. C. P., Dadkhah, S., Ferreira, R., Zohourian, A., Lu, R., & Ghorbani, A. A. (2023). CICIoT2023: A real-time dataset and benchmark for large-scale attacks in IoT environment. *Sensors, 23*(13), 5941. https://doi.org/10.3390/s23135941

Wilkinson, M. D., Dumontier, M., Aalbersberg, I. J., et al. (2016). The FAIR Guiding Principles for scientific data management and stewardship. *Scientific Data, 3*, 160018. https://doi.org/10.1038/sdata.2016.18
