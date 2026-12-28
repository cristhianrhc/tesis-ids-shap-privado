# B2. Validez, confiabilidad y control experimental

**Tipo de instrumento.** El proyecto usa un artefacto: un programa (`04_experimento_shap.py`) que explica las mismas 200 alertas con KernelSHAP, TreeSHAP y Fast TreeSHAP v2, y mide tiempo, fidelidad y memoria. Por eso se documenta el control experimental, y no un coeficiente como el alfa de Cronbach.

## 1. Qué mide y cómo se comprobó
| Concepto | Indicador | Comprobación realizada | Evidencia |
|---|---|---|---|
| Latencia (OE1) | Milisegundos por explicación, con `time.perf_counter` | Se cronometra solo la explicación: la carga del explicador y 3 explicaciones de calentamiento quedan fuera | `04_experimento_shap.py` |
| Fidelidad (OE2) | Estabilidad entre repeticiones (Spearman) | TreeSHAP, que es determinista, da exactamente 1, como debe ocurrir | `B5_resultados.csv` |
| Fidelidad (OE2) | Precisión descriptiva: caída del puntaje al sustituir las características principales | Se comparó con eliminar al azar: 3,80 (KernelSHAP) y 5,83 (las de árbol) frente a 0,81-0,82 | `precision_descriptiva_vs_azar.csv` |
| Fidelidad (OE2) | Error de aditividad | TreeSHAP: 0,0000013 log-odds. **Fast TreeSHAP v2: 0,0223 constante**, un defecto del valor base de la librería que no altera el orden ni el tamaño de las contribuciones | `desc_error_aditividad.csv` |
| Memoria (OE3) | Pico menos memoria inicial del proceso | Cada corrida es un proceso nuevo, para que una variante no herede la memoria de otra | `04b_ejecutar_experimento.py` |

**Criterio externo.** TreeSHAP calcula los valores de forma exacta y sirve de referencia. Fast TreeSHAP v2 coincide con ella: la diferencia máxima fue de 0,0000017 log-odds.

## 2. Confiabilidad
Variación entre las 10 repeticiones (coeficiente de variación):

| Medida | KernelSHAP | TreeSHAP | Fast TreeSHAP v2 |
|---|---|---|---|
| Latencia (mediana de cada corrida) | 2,75 % | 5,92 % | 5,76 % |
| Incremento de RAM | 0,51 % | 0,77 % | 1,12 % |

La variación es mucho menor que las diferencias principales: KernelSHAP tarda unas 262 veces más que TreeSHAP.

## 3. Qué controla el protocolo
| Factor | Control |
|---|---|
| Modelo y alertas | Un solo modelo y las mismas 200 alertas para las tres variantes |
| Orden de ejecución | Aleatorio en cada repetición, semilla 2026 |
| Azar de KernelSHAP | La semilla es el número de repetición |
| Procesador | 4 núcleos fijos y 4 hilos |
| Memoria | Tope de 4 096 MB impuesto por Windows |
| Software | Versiones exactas en `requirements.txt` |
| Arranque en frío | 3 explicaciones de calentamiento sin registrar |

## 4. Qué no controla y qué falta
- No fija la frecuencia ni la temperatura de la laptop, ni cierra los procesos del sistema. Se repitió 10 veces y se usó la mediana para reducir su efecto.
- La simulación no reproduce la arquitectura ARM. Por eso las 60 corridas se repitieron en una Raspberry Pi 5 de 8 GB.
- Usa un solo conjunto de datos y un solo modelo.
- **Pendiente:** no hay una lista de revisión por pares firmada (práctica de la semana 4).

## Referencia
Wohlin, C., Runeson, P., Höst, M., Ohlsson, M. C., Regnell, B., & Wesslén, A. (2012). *Experimentation in software engineering*. Springer. https://doi.org/10.1007/978-3-642-29044-2
