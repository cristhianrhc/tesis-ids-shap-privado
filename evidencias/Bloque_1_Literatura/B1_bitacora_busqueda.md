# B1. Bitácora de búsqueda

**Proyecto:** evaluación de KernelSHAP, TreeSHAP y Fast TreeSHAP v2 en un detector de intrusiones para IoT con recursos limitados.
**Conceptos:** (1) explicabilidad con SHAP; (2) detección de intrusiones; (3) Internet de las Cosas.
**Lógica:** sinónimos de un mismo concepto unidos con OR y conceptos distintos unidos con AND.

## Búsquedas ejecutadas
La hora es la de creación de cada captura, guardada en la misma carpeta.

| N.° | Base | Fecha y hora | Ecuación exacta | Campo | Filtros | Resultados | Evidencia |
|---|---|---|---|---|---|---|---|
| 1 | IEEE Xplore | 20-12-2026, 15:50 | `("SHAP" OR "Shapley additive" OR "explainable artificial intelligence" OR "XAI") AND ("intrusion detection") AND ("IoT" OR "Internet of Things")` | Todos los metadatos (All) | Años 2021-2026 | **907**: 729 de congresos, 139 de revistas, 23 de libros, 9 de acceso anticipado y 7 de magazines | `busqueda_1_IEEE.png` |
| 2 | ScienceDirect | 20-12-2026, 15:51 | `(SHAP OR XAI) AND "intrusion detection" AND ("Internet of Things" OR IoT)` | Buscador general (todos los campos) | Años 2021-2026 | **1 167**: 730 artículos de investigación, 261 revisiones, 54 capítulos y 4 entradas de enciclopedia | `busqueda_2_ScienceDirect.png` |
| 3 | SciELO (regional) | 20-12-2026, 16:45 | `(explicabilidad OR "inteligencia artificial explicable" OR SHAP) AND ("detección de intrusiones" OR "intrusion detection")` | Todos los índices | Ninguno | **1**, sobre redes y blockchain: no trata el tema | `busqueda_3_SciELO.png` |

## Lectura de los resultados
- Las bases internacionales tienen cientos de trabajos que combinan explicabilidad y detección de intrusiones en IoT. Los primeros resultados de cada base proponen detectores explicables; ninguno compara variantes de SHAP ni mide su tiempo.
- En SciELO no hubo estudios sobre el tema. **Vacío regional:** no se hallaron trabajos latinoamericanos que evalúen la explicabilidad de detectores de intrusiones.

## Criterios de selección
- **Inclusión:** revisado por pares u organismo oficial; DOI o URL verificable; trata SHAP o XAI en detección de intrusiones, el conjunto CICIoT2023 o detección en equipos de bajo costo.
- **Exclusión:** sin revisión por pares, sin acceso al texto o sin relación con los tres conceptos.

## Cribado y selección
Los resultados se exportaron el 20-12-2026: `IEEE.csv` (los 907) y `Science.ris` (los 25 de la primera página, ordenados por relevancia). El cribado de títulos y resúmenes es reproducible con `B1_cribado.py`.

| Paso | IEEE Xplore | ScienceDirect | SciELO |
|---|---|---|---|
| Registros exportados o revisados | 907 | 25 | 1 |
| Filtro 1: SHAP y algún aspecto de costo, tiempo o equipo limitado | 198 | 6 | — |
| Filtro 2: compara métodos de explicación o mide su tiempo | 66 | 1 | — |
| Revisión a mano | Fragmentos de los 66; resumen completo de 7 | Título de los 25; resumen completo de 2 | Título y resumen |
| **Seleccionados** | **5** (4 nuevos y 1 ya citado en la tesis: Capuano et al., 2022) | **1** (Souto et al., 2026; elegido por su título, no lo detectó el filtro 2) | **0** |

**Resultado:** ninguno de los registros que pasaron el cribado compara KernelSHAP, TreeSHAP y Fast TreeSHAP v2 ni mide sus tiempos en equipos limitados.

La matriz (`B1_matriz_antecedentes.csv`) reúne **12 fuentes revisadas por pares**: 6 de esta búsqueda y otras 6 ya leídas para la tesis. Yang (2021), autor de Fast TreeSHAP, no se cuenta porque es un preprint de arXiv sin revisión por pares.

**Limitaciones:** de ScienceDirect se exportó solo la primera página. El filtro por palabras puede dejar fuera trabajos que no usen esos términos; por eso los títulos se revisaron también a mano.
