# B6. Interpretación de las figuras

## Figura 1 (`B6_fig1.png`): comparación principal con su incertidumbre
**Lo observado:** la mediana de KernelSHAP es de 697,9 ms por alerta (IC 95 %: 696,0 a 701,6), por encima del umbral de 500 ms. TreeSHAP necesita 2,66 ms (IC 95 %: 2,64 a 2,68) y Fast TreeSHAP v2, 3,99 ms (IC 95 %: 3,97 a 4,02). Los intervalos no se tocan.

**Lo inferido:** con estas 200 alertas y en el entorno simulado, la diferencia entre variantes no se explica por azar (Friedman, p < 0,001; las tres comparaciones por pares, p < 0,001 con corrección de Holm). Solo las variantes de árbol pueden explicar alertas en tiempo real. Los intervalos reflejan la variación entre alertas, no entre equipos: los tiempos absolutos valen para este entorno, no para cualquier dispositivo.

## Figura 2 (`B6_fig2.png`): distribución de los datos
**Lo observado:** las 200 alertas de KernelSHAP están entre 662,0 y 757,8 ms; las de TreeSHAP, entre 2,4 y 3,5 ms; y las de Fast TreeSHAP v2, entre 3,8 y 4,6 ms. Ninguna alerta de KernelSHAP baja de 500 ms y ninguna de las variantes de árbol sube de 5 ms. Los tres rangos no se solapan.

**Lo inferido:** el resultado no depende de unas pocas alertas extremas: se cumple en todas. La dispersión es pequeña frente a la diferencia entre variantes, lo que sugiere, sin haberlo probado, que el tipo de ataque explicado influye poco en la latencia. Que no haya solapamiento entre TreeSHAP y Fast TreeSHAP v2 contradice, en este entorno, la expectativa de que Fast TreeSHAP v2 sea la más rápida al explicar alertas una por una.
