# Explicabilidad en detección de intrusiones para IoT con recursos limitados

**Objetivo.** Comparar tres variantes de SHAP (KernelSHAP, TreeSHAP y Fast TreeSHAP v2) aplicadas a un mismo detector de intrusiones XGBoost, y determinar cuál ofrece el mejor equilibrio entre **latencia de explicación**, **fidelidad** y **consumo de memoria** en un entorno limitado a 4 núcleos y 4 GB de RAM.

Tesis de Ingeniería de Sistemas, Universidad Nacional del Altiplano (Puno, Perú), 2026. Autor: Cristhian Rodrigo Halanoca Condori.

## Resultado principal
| Variante | Latencia por alerta (mediana e IC 95 %) | Alertas bajo 500 ms | Estabilidad (Spearman) | Incremento de RAM |
|---|---|---|---|---|
| KernelSHAP | 697,9 ms (696,0 a 701,6) | 0 % | 0,975 | 138,4 MiB |
| TreeSHAP | 2,66 ms (2,64 a 2,68) | 100 % | 1,000 | 68,9 MiB |
| Fast TreeSHAP v2 | 3,99 ms (3,97 a 4,02) | 100 % | 1,000 | 60,9 MiB |

Fuente: `resultados/examen/B5_resultados.csv`. En una Raspberry Pi 5, Fast TreeSHAP v2 fue la más rápida (`datos/crudos/experimento_pi5`).

## Estructura
| Carpeta o archivo | Contenido |
|---|---|
| `datos/crudos/ciciot2023/` | 37 CSV públicos de CICIoT2023. **No se incluyen** (664 MB): se descargan solos |
| `datos/crudos/experimento/` | Mediciones originales de las 60 corridas en la laptop (09-12-2026). **No se editan** |
| `datos/crudos/experimento_pi5/` | Las mismas 60 corridas en una Raspberry Pi 5 (18-12-2026) |
| `datos/procesados/` | Muestra de 10 000 registros, datos ordenados (tidy) y marcas de anomalías |
| `scripts/` | Código en orden: `01` a `06` (experimento de la tesis) y `B2` a `B6` (análisis del examen) |
| `resultados/` | Modelo, estadística, figuras (`resultados/examen/` para el examen) |
| `notebooks/` | Cuaderno que recorre todo el proceso con sus salidas |
| `reproducir.py` | **Un solo comando** que regenera resultados y figuras |
| `environment.yml` | Entorno exacto (conda-forge) |

## Cómo ejecutarlo en un entorno limpio
Requisitos: Miniconda o Anaconda y conexión a internet para la primera descarga.

```
git clone <url-del-repositorio> ids-shap
cd ids-shap
conda env create -f environment.yml
conda activate ids-shap-examen
python reproducir.py
```

- `python reproducir.py` descarga CICIoT2023 si falta, comprueba los SHA-256 de los 398 archivos crudos y regenera muestra, modelo, análisis y figuras en unos 5 minutos.
- `python reproducir.py --experimento resultados/reejecucion/corridas` además repite las 60 corridas (cerca de 1 hora). Las mediciones nuevas se guardan aparte: los datos crudos originales nunca se sobrescriben.
- Las semillas están fijas (42 y 2026); la muestra, el modelo y las figuras salen idénticos byte a byte. Los tiempos varían según el equipo.
- **No uses** `pip install -r requirements.txt` en Windows: `fasttreeshap` no tiene paquete precompilado para Python 3.12 y pide un compilador de C++. `requirements.txt` solo documenta las versiones.

Comprobado el 20-12-2026 en un clon limpio con Windows 11 (`resultados/examen/registro_reproduccion.csv`).

## Datos
CICIoT2023, Canadian Institute for Cybersecurity, Universidad de New Brunswick (Neto et al., 2023, https://doi.org/10.3390/s23135941). Página oficial: https://www.unb.ca/cic/datasets/iotdataset-2023.html. Se descarga de la réplica https://huggingface.co/datasets/bencorn/CIC-IoT-2023, revisión `dac6afc7`. No contiene datos personales.

## Licencia
- **Código:** MIT (`LICENSE`).
- **Mediciones, resultados y figuras propias:** CC BY 4.0 (`LICENSE-DATOS.md`).
- **CICIoT2023:** conserva las condiciones de sus autores.

## Uso de inteligencia artificial
Parte de los scripts de prueba y programación, así como la revisión de estilo y el formato de referencias, se realizaron con apoyo de Claude (Anthropic). La redacción principal, las decisiones metodológicas y la validación son del autor. El detalle completo está en la declaración de uso de IA entregada con el examen SIS233 (`B8_declaracion_IA.md`, fuera de este repositorio).

## Cómo citar
Halanoca Condori, C. R. (2026). *Evaluación de métodos de explicabilidad en detección de intrusiones para redes de Internet de las Cosas en instituciones con recursos computacionales limitados* [Tesis de pregrado]. Universidad Nacional del Altiplano.
