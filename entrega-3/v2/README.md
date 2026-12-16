# FinAndes · Ontología 2.0

[Panel interactivo](https://sebamarinovic.github.io/finandes-gobernanza/entrega-3/) · [Archivos de la sesión 9](https://sebamarinovic.github.io/finandes-gobernanza/entrega-3/sesion9.html)

Grupo 4 · CDD9018 · Semana 5 · Versión formativa del 16 de diciembre de 2026.

## Cómo presentar el caso

1. Abrir [FinAndes_v2_aula.ttl](FinAndes_v2_aula.ttl) en Protégé Desktop. Ejecutar **Reasoner → HermiT → Start reasoner**. En DL Query, consultar `VersionBloqueada` con Instances. Se esperan FinScore_v2_3 y FinScore_v2_4. También se puede consultar `RiesgoCritico` y contrastar con los seis riesgos de PC07.
2. Mostrar PC01. Tres etiquetas dejaban fuera solicitudes al comparar textos literalmente. S-0488 conservaba un espacio final. S-0572 y S-0976 carecían de tilde. Cada solicitud mantiene el texto de origen y la relación con la zona conciliada.
3. Mostrar PC02. La razón territorial sube de 0,434 a 0,706. Ambas versiones permanecen por debajo del mínimo interno de 0,80. Las versiones se clasifican con razones precalculadas. HermiT no calcula tasas. El criterio identifica una alerta para investigar, sin determinar por sí solo su causa.
4. Mostrar PC03. La Oficina de Gobernanza ejecuta el proceso y el Comité de IA rinde cuentas. Se exigen acta y ficha de versión. El esquema documenta requisitos y responsabilidades. No se ha incorporado un acta real de autorización o bloqueo.
5. Cerrar la muestra y abrir [FinAndes_v2_completa.ttl](FinAndes_v2_completa.ttl) para reproducir las consultas. Seleccionar una pregunta en el panel, desplegar el código y descargar el archivo .rq. Para SHACL, usar [controles.ttl](controles.ttl) como grafo de formas separado. Evitar combinar ambas versiones en el mismo grafo.

## Alcance y comprobaciones

| Archivo | Registros sintéticos | Evaluaciones | Individuos | Tripletas |
|---|---:|---:|---:|---:|
| Aula | 28 | 54 | 317 | 4.548 |
| Completa | 1.000 | 1.998 | 4.205 | 47.926 |

Ambas contienen 89 clases nombradas, 71 propiedades de objeto y 86 de datos. La muestra incluye perfiles distintos y las cinco filas con problemas de zona o decisión. Las tasas almacenadas son las del lote de 1.000. No se deben inferir tasas poblacionales desde la muestra.

La prueba de consistencia de HermiT por línea de comandos dio resultado satisfactorio en los dos archivos. Las diez consultas SPARQL se ejecutaron con RDFLib sobre la versión completa sin inferencia. El panel utiliza sus resultados guardados. No procesa archivos del visitante.

SHACL devolvió cuatro incumplimientos sobre el lote completo. Dos mediciones territoriales quedan bajo el mínimo. Dos solicitudes carecen de una segunda evaluación, S-0513 y S-0677, ambas en v2.3. PC05 comprueba además la versión faltante. PC06 identifica tres IDs repetidos, S-0148, S-0243 y S-0626. Una fila es un registro sintético y no necesariamente una persona distinta. Las verificaciones no cubren todos los errores posibles.

Al filtrar por impago a 12 meses igual a cero y normalizar zonas, v2.4 registra 193 aprobaciones de 539 en periferia y 181 de 364 en centro. La diferencia es 13,9 puntos porcentuales. El cálculo anterior por textos exactos incluía 538 y 363 registros y daba 13,7 puntos. Ambos superan el límite de 5 puntos. Los registros sin decisión permanecen en el denominador de las tasas globales por zona.

## Integración y límites

Se conserva el identificador del grupo y se distinguen las versiones mediante IRI de versión. Se incorporan las clases definidas, la RACI, las políticas y el inventario de Luis. Se mantiene el nivel P × I entero y se amplía el dominio de responsabilidad mediante una unión. Las evaluaciones se vinculan a las solicitudes y a la versión que las produjo. Los soportes requeridos se distinguen de las actuaciones probadas. Las hipótesis de variables indirectas y las asignaciones del modelo base requieren revisión del grupo.

La matriz de preguntas se actualizó respecto de la sesión 9. PC01 y PC02 mantienen el hilo de la presentación. El análisis de buenos pagadores sigue disponible en el selector del panel. Las preguntas sobre permisos efectivos, plazos y revisiones individuales requieren bitácoras adicionales. Se conservan las clases para incorporar esos registros. La ontología núcleo de la docente deberá cotejarse cuando se disponga de ella. La carga se generó con Python, sin ejecutar una importación en Cellfie.

## Regeneración desde la raíz del repositorio

Usar un entorno virtual con Python 3.9 o compatible. Conservar las celdas calculadas de los Excel y su estructura. Algunas correspondencias, etiquetas y resultados históricos del generador base son valores explícitos del caso que deben revisarse si cambian las planillas.

```sh
python -m pip install openpyxl rdflib==7.1.4 pyshacl==0.30.1 owlrl==7.1.4
python herramientas/consolidar.py
python herramientas/verificar.py
```

El primer script llama a herramientas/base_luis.py y lee los libros de los avances 1 y 2 y la ontología v1. El segundo regenera resultados.js. Revisar también la interpretación editorial del panel si cambian los resultados.

**Autoría y uso de IA.** El grupo aporta los avances, la ontología inicial y el generador de Luis, cuya documentación declara apoyo de Claude. Se utilizó ChatGPT/Codex para integrar los modelos, preparar consultas y controles, comprobar resultados y desarrollar el panel. La revisión académica final corresponde al grupo.
