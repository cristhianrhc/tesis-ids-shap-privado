# B8. Métodos (versión de manuscrito)

**Datos.** Se descargaron 37 archivos CSV de CICIoT2023 (Neto et al., 2023) desde la réplica pública `bencorn/CIC-IoT-2023`, revisión `dac6afc7`: cuatro de tráfico benigno y el más pequeño de cada uno de los 33 ataques. Sus hashes SHA-256 coinciden con los publicados. Se marcaron los registros con valores infinitos (118) y los duplicados dentro de cada clase (479 381), que no entraron en la muestra. Con la semilla 42 se tomaron 5 000 registros benignos y 5 000 de ataque, repartidos por igual entre los tipos.

**Detector.** Se usó XGBoost 2.1.4 con 200 árboles, profundidad 6, tasa de aprendizaje de 0,1 y submuestreo de 0,8, validado con cinco pliegues estratificados. Un modelo final, entrenado con el 80 % de los datos, generó las alertas del 20 % restante, de las que se sortearon 200.

**Experimento.** KernelSHAP (shap 0.45.0, 50 centroides de fondo), TreeSHAP (shap 0.45.0) y Fast TreeSHAP v2 (fasttreeshap 0.1.6) explicaron las mismas 200 alertas en diez repeticiones, de forma individual y por lotes. Cada corrida fue un proceso nuevo, limitado a cuatro núcleos, cuatro hilos y 4 096 MB. El orden de las variantes se sorteó en cada repetición y se descartaron tres explicaciones de calentamiento. Se midieron la latencia, la estabilidad entre repeticiones (correlación de Spearman), la precisión descriptiva y el incremento de memoria.

**Análisis.** Como las alertas son las mismas, se usaron la prueba de Friedman y comparaciones de Wilcoxon pareadas con corrección de Holm. Para la memoria se aplicaron ANOVA y Tukey, tras comprobar la normalidad y la homogeneidad de varianzas. Los intervalos del 95 % se obtuvieron por remuestreo de alertas (10 000 réplicas). Se repitió el análisis con seis decisiones alternativas.

**Reproducción.** Python 3.12 y `requirements.txt`; el código y los datos están en el repositorio del proyecto.

## Referencia
Neto, E. C. P., Dadkhah, S., Ferreira, R., Zohourian, A., Lu, R., & Ghorbani, A. A. (2023). CICIoT2023: A real-time dataset and benchmark for large-scale attacks in IoT environment. *Sensors, 23*(13), 5941. https://doi.org/10.3390/s23135941
