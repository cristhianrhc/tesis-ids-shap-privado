# B4. Ejecución en entorno limpio

**Fecha:** 20-12-2026, de 17:59 a 19:13.
**Equipo:** laptop Lenovo LOQ, Intel Core i7-13650HX, 16 GB de RAM, Windows 11 Pro.
**Repositorio:** `examen/repositorio`, clonado en la carpeta nueva `examen/prueba_limpia`.
**Commit ejecutado:** `8ec37d8ea8da8dc66f8ba431487da3aa08355f1b`.
**Semillas fijas:** 42 (muestra, modelo y remuestreo), 2026 (orden de las variantes) y número de repetición (KernelSHAP).
**Comando:** `python reproducir.py --experimento resultados/reejecucion/corridas`.

## Qué corrió
| Paso | Resultado | Tiempo |
|---|---|---|
| Descargar los 37 CSV de CICIoT2023 (664 MB) | OK | 59 s |
| Verificar el SHA-256 de los 398 archivos de `datos/crudos/` | OK: 0 diferencias | 9 s |
| 02 Muestra estratificada | OK: 10 000 registros (5 000 y 5 000) | 44 s |
| 03 Entrenar y validar XGBoost | OK: exactitud final 88,95 %, igual que en la tesis | 15 s |
| 03b Detección por tipo de ataque | OK | 10 s |
| 04b Repetir las 60 corridas | OK, en dos tramos (ver la falla 4) | 59 min en total |
| 05, 06, B2, B5 y B6 | OK | 3 min |

Detalle de cada paso: `registro_reproduccion.csv` y `ejecucion_limpia.log`.

## Qué falló y cómo se resolvió
| N.° | Falla | Causa | Solución | Evidencia |
|---|---|---|---|---|
| 1 | `pip install -r requirements.txt` no instaló `fasttreeshap` | No hay paquete precompilado para Python 3.12 en Windows, y compilarlo exige Microsoft C++ Build Tools | Se creó `environment.yml` con conda-forge y las mismas versiones de la tesis; el entorno se instaló en 4 minutos | `entorno_intento1_pip.log`, `entorno_intento2_conda.log` |
| 2 | `conda env create` rechazó la opción `--override-channels` | Esa opción no existe para ese comando | Se quitó; el canal ya está fijado dentro de `environment.yml` | `entorno_intento2_conda.log` |
| 3 | La verificación de SHA-256 falló en 120 archivos del clon | Git en Windows (`core.autocrlf=true`) cambió los finales de línea de los archivos de la Raspberry Pi, escritos en Linux | Se agregó `.gitattributes` (`* -text`) en el commit `8ec37d8` y se clonó de nuevo: 0 diferencias | `ejecucion_limpia_intento1.log` |
| 4 | A las 18:47 se detuvo la ejecución con 36 de 60 corridas | Memoria del sistema casi llena por navegadores abiertos en la misma laptop; Claude Code detuvo el proceso | Se reanudó: `04b_ejecutar_experimento.py` omite las corridas ya guardadas | `ejecucion_limpia.log` (sección REANUDACIÓN) |

## Comparación con la ejecución original (09-12-2026)
| Medida (mediana de las 10 corridas) | Original | Repetición | ¿Se mantiene la conclusión? |
|---|---|---|---|
| Latencia por alerta, KernelSHAP | 699,4 ms | 712,0 ms | Sí: 0 % de alertas bajo 500 ms en ambas |
| Latencia por alerta, TreeSHAP | 2,68 ms | 2,44 ms | Sí: 100 % bajo 500 ms |
| Latencia por alerta, Fast TreeSHAP v2 | 4,07 ms | 4,26 ms | Sí: 100 % bajo 500 ms; TreeSHAP más rápida en el 100 % de las alertas, como antes |
| Por lotes, TreeSHAP / Fast TreeSHAP v2 | 0,450 / 0,351 ms | 0,308 / 0,354 ms | **Cambió el orden**, pero en ambas ejecuciones la diferencia no es significativa (p = 0,121 y 0,989) |
| Incremento de RAM (media) | 138,4 / 68,9 / 60,9 MiB | 138,5 / 68,6 / 61,4 MiB | Sí |

## Qué salió idéntico y qué no
- **Idénticos byte a byte:** la muestra, el modelo, las 200 alertas, los resultados de detección, los de fidelidad, `B5_resultados.csv`, `B5_sensibilidad.csv` y las dos figuras. Solo cambiaron archivos que guardan su fecha de creación (`B5_bitacora.csv` y `descriptivos.xlsx`), con el mismo contenido.
- **Explicaciones de TreeSHAP y Fast TreeSHAP v2:** idénticas a las originales (diferencia máxima 0).
- **Explicaciones de KernelSHAP:** difieren hasta en 0,078 log-odds, aunque se usó la misma semilla. Es coherente con su naturaleza aleatoria; la causa exacta no se investigó.
- **Tiempos:** cambian entre ejecuciones, como es normal en mediciones de tiempo.

## Limitación de esta repetición
Las 30 corridas de modo alerta se hicieron mientras había navegadores abiertos, y una interrupción partió la ejecución en dos tramos. Por eso esta repetición confirma las conclusiones, pero **no reemplaza** a las mediciones originales: los análisis del examen usan `datos/crudos/experimento`.
