# B3. Plan de gestión y protección de datos

| Control | Respuesta |
|---|---|
| **Finalidad** | Entrenar un detector de intrusiones y comparar tres métodos de explicación |
| **Datos personales** | **No contiene.** Las 39 variables son estadísticas de paquetes: tamaños, tiempos, protocolos y banderas. No hay nombres, direcciones IP o MAC ni contenido de mensajes |
| **Origen del tráfico** | Red de laboratorio con 105 dispositivos IoT, con ataques ejecutados por los autores del conjunto (Neto et al., 2023). No es tráfico de la universidad ni de usuarios de Puno |
| **Anonimización** | No fue necesaria: los CSV ya venían sin identificadores. No se usaron las capturas originales (pcap), que sí podrían incluir direcciones |
| **Consentimiento** | No aplica: no participaron personas y los datos son públicos. Se cita la fuente, como pide su página oficial |
| **Mediciones propias** | Solo tiempos, memoria, temperatura y modelo del equipo. Los archivos no contienen usuarios, contraseñas ni direcciones de red |
| **Acceso** | El investigador. Las mediciones serán públicas cuando se publique el repositorio |
| **Conservación** | Hasta la sustentación y la publicación; después, en el repositorio público |

## Riesgo de reidentificación
Muy bajo: cada fila resume entre 1 y 100 paquetes de dispositivos de laboratorio y no permite llegar a una persona.

## Copia de respaldo
| Datos | Copia principal | Respaldo |
|---|---|---|
| CICIoT2023 (37 CSV) | Laptop, `datos/crudos/ciciot2023/` | Réplica pública en internet; se recupera con `01_descargar_dataset.py` |
| Mediciones propias (360 archivos, 9 MB) | Laptop, `datos/crudos/experimento*/` | **Pendiente:** las copias actuales están en el mismo disco. Falta una fuera de la laptop |

## Si en el futuro se usa tráfico real de la universidad
Ese tráfico sí podría contener datos personales. Se necesitaría autorización de la institución, eliminar direcciones IP y MAC antes de guardar, y cumplir la Ley N.° 29733 y su reglamento (D. S. N.° 016-2024-JUS).

## Referencia
Neto, E. C. P., Dadkhah, S., Ferreira, R., Zohourian, A., Lu, R., & Ghorbani, A. A. (2023). CICIoT2023: A real-time dataset and benchmark for large-scale attacks in IoT environment. *Sensors, 23*(13), 5941. https://doi.org/10.3390/s23135941
