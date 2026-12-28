# B9. Sustentación de cinco minutos

| Parte | Tiempo | Apoyo |
|---|---|---|
| 1. Problema | 0:00-1:00 | — |
| 2. Método | 1:00-2:15 | `B4_diseno_experimental.md` |
| 3. Resultado principal con incertidumbre | 2:15-3:30 | `B6_fig1.png` y `B6_fig2.png` |
| 4. Limitación principal | 3:30-4:15 | `B7_discusion_conclusiones.md` |
| 5. Siguiente paso y cierre | 4:15-5:00 | — |

## 1. Problema (1 minuto)
«Un detector de intrusiones avisa que hay un ataque, pero no dice por qué. Los métodos de explicación como SHAP lo dicen, pero tardan. Si el detector corre en un equipo barato, como una Raspberry, la explicación puede llegar tarde. Una revisión de 71 estudios de 2026 dice que casi nadie mide ese costo. Mi pregunta es: ¿cuál de tres variantes de SHAP explica a tiempo, de forma fiel y con poca memoria?»

## 2. Método (1 minuto y 15 segundos)
«Tomé 10 000 registros de CICIoT2023, un conjunto público con 33 ataques, y verifiqué con hashes que son idénticos a los publicados. Entrené un solo detector XGBoost, con 88,7 % de exactitud. Limité la laptop a 4 núcleos y 4 GB, como una Raspberry Pi 5 de 4 GB, y cada variante explicó las mismas 200 alertas diez veces. Como las alertas son las mismas, usé pruebas pareadas: Friedman y Wilcoxon, con intervalos de confianza por remuestreo. Todo se regenera con un solo comando, y lo comprobé en una copia limpia del repositorio.»

## 3. Resultado principal con su incertidumbre (1 minuto y 15 segundos)
«KernelSHAP tardó 697,9 milisegundos por alerta, con un intervalo de confianza del 95 % de 696,0 a 701,6. Ninguna alerta bajó de 500 milisegundos. TreeSHAP tardó 2,66 milisegundos y Fast TreeSHAP v2, 3,99: las dos cumplen en el 100 % de las alertas. Además, las variantes de árbol dan siempre la misma explicación y usan la mitad de memoria. Repetí el análisis con seis decisiones distintas y la conclusión no cambió.»

## 4. Limitación principal (45 segundos)
«La simulación limita núcleos y memoria, pero no imita el procesador ARM de una Raspberry. Por eso los milisegundos exactos valen para este entorno. Lo comprobé en una Raspberry Pi 5 real: KernelSHAP siguió sin cumplir, pero allí Fast TreeSHAP v2 fue la más rápida. Entre las dos variantes de árbol, el orden depende del equipo.»

## 5. Siguiente paso (45 segundos)
«Probar en equipos menos potentes y con tráfico real de la universidad, para saber cuál es el equipo mínimo que cumple. Mi conclusión: para explicar alertas en tiempo real en un equipo barato hay que usar una variante de árbol; KernelSHAP no sirve para eso.»

## Tres preguntas difíciles
**1. «¿Por qué 500 ms? ¿No es un número inventado?»**
Es un criterio que adopté y declaro como tal. Se basa en que más de un segundo interrumpe el trabajo del operador (Nielsen); tomé la mitad y reservé el resto para capturar, detectar y mostrar la alerta. Además, el resultado no depende del umbral: KernelSHAP tardó más de 660 ms en todas las alertas y las de árbol menos de 5 ms, así que cualquier umbral entre esos valores da la misma conclusión.

**2. «Si la tesis usa Kruskal-Wallis, ¿por qué aquí usa Friedman?»**
Porque las tres variantes explican las mismas 200 alertas: los datos son pareados y Friedman es la prueba que corresponde. Kruskal-Wallis supone grupos independientes. Repetí el análisis con Kruskal-Wallis y la conclusión es la misma (`B5_sensibilidad.csv`, fila S5), pero la prueba correcta es la pareada.

**3. «¿Cuánto de esto hizo usted y cuánto la inteligencia artificial?»**
Usé Claude como asistente y lo declaré detalladamente en el Anexo 01 y en `B8_declaracion_IA.md`. La IA apoyó en la elaboración de scripts para ejecutar las pruebas experimentales y en parte de la programación, así como en la revisión ortográfica y de estilo, el Abstract en inglés y el formato APA 7 de las referencias. Yo planteé el problema y los objetivos, preparé la Raspberry, hice las búsquedas y verificaciones, redacté el borrador, revisé los resultados y tomé todas las decisiones. Puedo explicar y volver a ejecutar cada parte: todo se regenera con un solo comando.
