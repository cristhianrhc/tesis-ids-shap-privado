# B7. Discusión, conclusiones y trabajo futuro

## Discusión
Kumar et al. (2026) concluyen que SHAP tiene un costo de cómputo demasiado alto para la detección en tiempo real. Este estudio confirma esa conclusión solo para KernelSHAP: su mediana fue de 697,9 ms y ninguna alerta bajó de 500 ms. En cambio, TreeSHAP necesitó 2,66 ms y Fast TreeSHAP v2, 3,99 ms. KernelSHAP aproxima los valores por muestreo, mientras que las variantes de árbol los calculan de forma exacta (Lundberg et al., 2020). Por tanto, el problema no es SHAP en general, sino la variante elegida.

Nugraha et al. (2025) midieron el tiempo de explicación con un solo método y lo redujeron quitando características. Aquí se comparó el método, con modelo y datos fijos, y la diferencia superó las 260 veces. El resultado coincide con Kalakoti et al. (2024), quienes hallaron explicaciones fieles y consistentes al aplicar SHAP sobre XGBoost: las variantes de árbol dieron explicaciones idénticas en todas las repeticiones, con una caída del margen de 5,83 log-odds frente a 3,80 de KernelSHAP.

Kalutharage et al. (2023) ejecutaron KernelSHAP en una Raspberry Pi sin reportar su tiempo. En este estudio, KernelSHAP tardó casi lo mismo en la laptop limitada y en la Raspberry Pi 5 (697,1 ms), pero el orden entre TreeSHAP y Fast TreeSHAP v2 se invirtió. Las diferencias de pocos milisegundos dependen, por tanto, del procesador y de la compilación de cada librería. La revisión de Souto et al. (2026) señala que pocos estudios cuantifican el costo de la explicabilidad en entornos limitados; este trabajo aporta esa medición para tres variantes, con intervalos de confianza y análisis de sensibilidad.

**Limitaciones.**
1. **Representatividad del equipo.** La simulación limita núcleos y memoria, pero no reproduce la frecuencia ni la arquitectura ARM, y la prueba física se hizo en una sola placa de 8 GB. Los tiempos absolutos no se pueden trasladar a otros dispositivos.
2. **Alcance de los datos y del modelo.** Se usó un conjunto de laboratorio, un solo modelo XGBoost de profundidad seis, clasificación binaria y 200 alertas. Con tráfico real, otros modelos o más clases, los tiempos pueden cambiar.
3. **Dependencia de la implementación.** Fast TreeSHAP v2 se usó mediante una librería sin mantenimiento activo (fasttreeshap 0.1.6) que presenta un desfase en el valor base y requirió adaptar el formato del modelo. Su ventaja o desventaja frente a TreeSHAP puede deberse a la implementación y no al algoritmo.

## Conclusiones
1. **Latencia (OE1).** Solo las variantes de SHAP basadas en árboles permiten explicar cada alerta dentro del tiempo operativo fijado; KernelSHAP no es apto para la explicación en tiempo real en un entorno con recursos limitados.
2. **Fidelidad (OE2).** TreeSHAP y Fast TreeSHAP v2 producen explicaciones equivalentes, completamente repetibles y más fieles al comportamiento del modelo que las de KernelSHAP, cuyas explicaciones varían entre ejecuciones.
3. **Memoria (OE3).** Las tres variantes caben con amplio margen en un dispositivo de borde básico; las basadas en árboles requieren bastante menos memoria, y Fast TreeSHAP v2 es la más ligera.

## Trabajo futuro
1. **De la limitación 1:** repetir el protocolo en dispositivos de borde menos potentes y en la red real de la universidad, para establecer el equipo mínimo en el que cada variante cumple el umbral.
2. **De las limitaciones 2 y 3:** extender la comparación a otros modelos y conjuntos de datos, a la clasificación por tipo de ataque y a implementaciones mantenidas de Fast TreeSHAP, para separar el efecto del algoritmo del de su implementación.

## Referencias
Kalakoti, R., Bahsi, H., & Nõmm, S. (2024). Improving IoT security with explainable AI: Quantitative evaluation of explainability for IoT botnet detection. *IEEE Internet of Things Journal, 11*(10), 18237–18254. https://doi.org/10.1109/JIOT.2024.3360626

Kalutharage, C. S., Liu, X., Chrysoulas, C., Pitropakis, N., & Papadopoulos, P. (2023). Explainable AI-based DDoS attack identification method for IoT networks. *Computers, 12*(2), 32. https://doi.org/10.3390/computers12020032

Kumar, V., Kumar, A., & Sharma, S. (2026). A hybrid explainable intrusion detection system for wireless sensor networks using lightweight surrogate models. En *2026 6th International Conference on Emerging VLSI and Semiconductor Technology for AI and Computing Applications (EVST)* (pp. 1–6). IEEE. https://doi.org/10.1109/EVST69093.2026.11660525

Lundberg, S. M., Erion, G., Chen, H., DeGrave, A., Prutkin, J. M., Nair, B., Katz, R., Himmelfarb, J., Bansal, N., & Lee, S.-I. (2020). From local explanations to global understanding with explainable AI for trees. *Nature Machine Intelligence, 2*(1), 56–67. https://doi.org/10.1038/s42256-019-0138-9

Nugraha, B., Jnanashree, A. V., & Bauschert, T. (2025). A versatile XAI-based framework for efficient and explainable intrusion detection systems. *Annals of Telecommunications, 80*(11), 1095–1120. https://doi.org/10.1007/s12243-025-01118-9

Souto, A. M., Sobrinho, A., Chaves e Silva, L., Dias da Silva, L., Ceccarelli, A., & Perkusich, A. (2026). Explainable intrusion detection for the internet of things: A systematic literature review. *Internet of Things, 40*, 102107. https://doi.org/10.1016/j.iot.2026.102107
