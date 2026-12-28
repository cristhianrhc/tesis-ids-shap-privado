# B1. Estado del arte

Los detectores de intrusiones para el Internet de las Cosas suelen evaluarse con CICIoT2023, con 33 ataques capturados en 105 dispositivos reales (Neto et al., 2023). SHAP es el método de explicación más adoptado en ciberseguridad y resulta más eficiente con modelos de árboles (Capuano et al., 2022); TreeSHAP obtiene valores exactos para esos modelos (Lundberg et al., 2020). Estudios recientes comparan la calidad de SHAP y LIME (Gaspar et al., 2024; Kalakoti et al., 2024) o miden el tiempo de explicar con un solo método (Nugraha et al., 2025). También se reporta que SHAP es demasiado costoso para el tiempo real (Kumar et al., 2026). En equipos de bajo costo hay detectores que funcionan en una Raspberry Pi sin explicaciones (Musthafa et al., 2025), o con una sola variante de SHAP y sin medir su tiempo (Kalutharage et al., 2023). Una revisión sistemática de 71 estudios confirma que falta cuantificar el costo de cómputo de la explicabilidad en entornos con recursos limitados (Souto et al., 2026). **Vacío que atiende esta investigación:** no se encontró un estudio que compare KernelSHAP, TreeSHAP y Fast TreeSHAP v2 sobre un mismo detector, midiendo latencia, fidelidad y memoria con hardware restringido.

## Referencias
Capuano, N., Fenza, G., Loia, V., & Stanzione, C. (2022). Explainable artificial intelligence in cybersecurity: A survey. *IEEE Access, 10*, 93575–93600. https://doi.org/10.1109/ACCESS.2022.3204171

Gaspar, D., Silva, P., & Silva, C. (2024). Explainable AI for intrusion detection systems: LIME and SHAP applicability on multi-layer perceptron. *IEEE Access, 12*, 30164–30175. https://doi.org/10.1109/ACCESS.2024.3368377

Kalakoti, R., Bahsi, H., & Nõmm, S. (2024). Improving IoT security with explainable AI: Quantitative evaluation of explainability for IoT botnet detection. *IEEE Internet of Things Journal, 11*(10), 18237–18254. https://doi.org/10.1109/JIOT.2024.3360626

Kalutharage, C. S., Liu, X., Chrysoulas, C., Pitropakis, N., & Papadopoulos, P. (2023). Explainable AI-based DDoS attack identification method for IoT networks. *Computers, 12*(2), 32. https://doi.org/10.3390/computers12020032

Kumar, V., Kumar, A., & Sharma, S. (2026). A hybrid explainable intrusion detection system for wireless sensor networks using lightweight surrogate models. En *2026 6th International Conference on Emerging VLSI and Semiconductor Technology for AI and Computing Applications (EVST)* (pp. 1–6). IEEE. https://doi.org/10.1109/EVST69093.2026.11660525

Lundberg, S. M., Erion, G., Chen, H., DeGrave, A., Prutkin, J. M., Nair, B., Katz, R., Himmelfarb, J., Bansal, N., & Lee, S.-I. (2020). From local explanations to global understanding with explainable AI for trees. *Nature Machine Intelligence, 2*(1), 56–67. https://doi.org/10.1038/s42256-019-0138-9

Musthafa, M. B., Huda, S., Nguyen, T. T., Kodera, Y., & Nogami, Y. (2025). Optimized ensemble deep learning for real-time intrusion detection on resource-constrained Raspberry Pi devices. *IEEE Access, 13*, 113544–113556. https://doi.org/10.1109/ACCESS.2025.3584373

Neto, E. C. P., Dadkhah, S., Ferreira, R., Zohourian, A., Lu, R., & Ghorbani, A. A. (2023). CICIoT2023: A real-time dataset and benchmark for large-scale attacks in IoT environment. *Sensors, 23*(13), 5941. https://doi.org/10.3390/s23135941

Nugraha, B., Jnanashree, A. V., & Bauschert, T. (2025). A versatile XAI-based framework for efficient and explainable intrusion detection systems. *Annals of Telecommunications, 80*(11), 1095–1120. https://doi.org/10.1007/s12243-025-01118-9

Souto, A. M., Sobrinho, A., Chaves e Silva, L., Dias da Silva, L., Ceccarelli, A., & Perkusich, A. (2026). Explainable intrusion detection for the internet of things: A systematic literature review. *Internet of Things, 40*, 102107. https://doi.org/10.1016/j.iot.2026.102107
