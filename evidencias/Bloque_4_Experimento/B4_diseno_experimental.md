# B4. Diseño experimental

**Tipo:** experimento comparativo (*benchmarking*) de tres métodos sobre el mismo modelo y los mismos datos. Las tres variantes explican las mismas alertas, así que las mediciones son **pareadas**.

## Hipótesis
- **HG:** Fast TreeSHAP v2 logra el mejor equilibrio entre latencia y fidelidad sin afectar la detección.
- **HE1:** Fast TreeSHAP v2 tiene menor latencia que KernelSHAP y TreeSHAP, y explica cada alerta en menos de 500 ms.
- **HE2:** la fidelidad de Fast TreeSHAP v2 no difiere de la de TreeSHAP, y ambas superan a KernelSHAP.
- **HE3:** las variantes de árbol consumen menos RAM que KernelSHAP.

## Variables
| Tipo | Variable | Medida |
|---|---|---|
| Independiente | Variante de SHAP | KernelSHAP, TreeSHAP, Fast TreeSHAP v2 |
| Dependiente (OE1) | Latencia por alerta | ms; % de alertas bajo 500 ms |
| Dependiente (OE2) | Fidelidad | Estabilidad (Spearman), precisión descriptiva (log-odds) |
| Dependiente (OE3) | Memoria | Incremento de RAM (MiB) |
| Controladas | Modelo, alertas, hardware, software, semillas | Fijas (ver la ficha B2) |

## Condiciones comparadas
3 variantes × 2 modos (una alerta a la vez y las 200 juntas) × 10 repeticiones = **60 corridas**, cada una en un proceso nuevo. Las mismas 60 corridas se repitieron en una Raspberry Pi 5.

## Repeticiones y por qué
- **200 alertas:** KernelSHAP tarda cerca de 0,7 s por alerta. Con 200 alertas y 10 repeticiones, cada corrida dura unos 2-4 minutos, y aun así las diferencias fueron significativas con efectos muy grandes (W de Kendall = 1).
- **10 repeticiones:** permiten medir la estabilidad con 45 parejas por alerta y estimar la variación entre corridas; el coeficiente de variación de la latencia quedó entre 2,8 % y 5,9 %.
- **10 corridas para la memoria:** cada una es una observación independiente; bastaron para cumplir los supuestos de ANOVA.

## Amenazas a la validez
| Tipo | Amenaza | Control o declaración |
|---|---|---|
| **Interna** | Un factor distinto de la variante (calor, otros programas, orden de ejecución) cambia los tiempos | Orden de variantes sorteado en cada repetición; proceso nuevo por corrida; 3 explicaciones de calentamiento; mediana de 10 repeticiones. **No controlado:** procesos del sistema y temperatura de la laptop |
| **Interna** | Que cada variante explique un modelo distinto | Un solo modelo; se comprobó que TreeSHAP y Fast TreeSHAP v2 dan las mismas atribuciones (diferencia máxima de 1,7 × 10⁻⁶) |
| **Externa** | Los resultados no se trasladan a otro equipo, red o modelo | Repetido en una Raspberry Pi 5 real. **Declarado:** un solo conjunto de datos de laboratorio, un solo modelo y clasificación binaria |
| **De constructo** | La simulación no representa un equipo de borde; la «fidelidad» no equivale a la utilidad para un analista | Se limitaron núcleos, hilos y memoria, y se declara que no se reproduce la arquitectura ARM. La fidelidad se mide con métricas publicadas (Arreche et al., 2024), sin evaluación con usuarios |
| **De conclusión** | Usar una prueba que no corresponde, o declarar diferencias por azar | Pruebas pareadas (Friedman y Wilcoxon) con corrección de Holm, intervalos de confianza y tamaño del efecto; seis análisis de sensibilidad; la prueba de grupos independientes que usa la tesis da la misma conclusión |
| **De conclusión** | Pocas corridas para detectar diferencias pequeñas por lotes | **Declarado:** con 10 corridas, la diferencia por lotes entre las variantes de árbol no fue significativa y su orden cambió en la repetición |

## Referencia
Arreche, O., Guntur, T. R., Roberts, J. W., & Abdallah, M. (2024). E-XAI: Evaluating black-box explainable AI frameworks for network intrusion detection. *IEEE Access, 12*, 23954–23988. https://doi.org/10.1109/ACCESS.2024.3365140
