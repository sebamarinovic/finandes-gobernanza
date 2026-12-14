# FinAndes · Gobernanza del crédito

**[Abrir el panel interactivo](https://sebamarinovic.github.io/finandes-gobernanza/)**　·　[Avance 1](https://sebamarinovic.github.io/finandes-gobernanza/#avance-1)　·　[Avance 2](https://sebamarinovic.github.io/finandes-gobernanza/#avance-2)　·　[Mesa de discusión](https://sebamarinovic.github.io/finandes-gobernanza/#comite)

Grupo 4 · CDD9018 · Taller de Ética, Compliance y Gobernanza de Datos  
Magíster en Data Science · Universidad de Las Américas · 13 de diciembre de 2026  
Luis Gutiérrez González, Sebastián Marinovic Leiva y Ricardo Lizana

## [Avance 3 · Gobernanza semántica](https://sebamarinovic.github.io/finandes-gobernanza/entrega-3/)

**Semana 5 · Versión formativa del 14 de diciembre de 2026.** El [explorador](https://sebamarinovic.github.io/finandes-gobernanza/entrega-3/) relaciona diez preguntas de auditoría con las políticas P01, P02 y P03. Para el check-in, abrir PC01 y PC02. El selector de clases muestra las relaciones de entrada y salida, las subclases y los atributos.

[Ontología Turtle](entrega-3/CDD9018_A3_Grupo4_FinAndes_v1_ontologia.ttl) · [Modelo conceptual](entrega-3/FinAndes_Modelo_Conceptual.png) · [Preguntas, validación y guion de la sesión 9](entrega-3/FinAndes_Sesion9_Grupo4.pdf)

En Protégé, abrir el archivo con **File → Open** y ejecutar **Reasoner → HermiT → Start reasoner**. La versión 1.0 tiene 25 clases propias, 20 propiedades de objeto, 15 de datos y 239 axiomas. HermiT se ejecutó sin alertas de inconsistencia. El archivo todavía no contiene individuos. Los valores de ejemplo proceden del libro del Avance 2. Para controlar la paridad se utiliza la hoja `Control_zona` con 1.000 registros sintéticos conciliados.

Queda por incorporar la población de datos y validar las consultas. Cada resultado individual necesita una relación con su versión y cada acceso requiere información de autorización para comprobar los permisos. El archivo `entrega-3/modelo.js` contiene una instantánea del esquema y la matriz de preguntas. Actualizarlo al modificar el esquema. Las descargas de esta sección se sirven desde GitHub Pages y requieren conexión.

## ¿Qué cambia al retirar tres señales del modelo?

FinAndes es una fintech ficticia. FinScore evalúa microcréditos de 3 a 50 UF. La versión candidata excluye la gama del teléfono, la geolocalización y el tiempo de llenado. El grupo recomienda **mantener la v2.4 en validación**. Aun con la mejora, la razón territorial normalizada queda bajo el mínimo interno de 0,80.

| Indicador en la simulación | v2.3 | v2.4 |
|---|---:|---:|
| Aprobaciones en 1.000 solicitudes | 380 | 383 |
| Razón periférica / central con etiquetas originales | 0,436 | 0,710 |
| Razón con zonas normalizadas | 0,434 | 0,706 |
| Brecha sin impago con etiquetas originales | 33,7 pp | 13,7 pp |
| Impagos simulados entre aprobaciones | 14 de 380 | 9 de 383 |
| Sin decisión registrada | 2 | 0 |

**El saldo de tres aprobaciones adicionales oculta 187 cambios de decisión.** En 998 filas comparables, 94 pasan de rechazo a aprobación, 93 en sentido inverso, 287 conservan la aprobación y 524 el rechazo. Las otras dos filas están aprobadas en v2.4 y carecen de decisión previa.

## Archivos del curso

El libro del Avance 2 contiene los resultados guardados de sus 1.132 fórmulas. Para verificar la copia descargada, en **Resumen_Perfil** la fila 9 muestra 10 prácticas inexistentes, 2 parciales y 0 implementadas. En **Control_zona**, C8 muestra la razón territorial normalizada de 0,706 y C9 indica «Bloquea».

### Avance 2 · Marco de gobernanza y cumplimiento

[Informe de gobernanza](entrega-2/CDD9018_A2_Grupo4_FinAndes.docx) · [Libro de análisis y controles](entrega-2/CDD9018_A2_Grupo4_FinAndes.xlsx)

### Avance 1 · Diagnóstico ético y matriz de riesgos

[Informe](entrega-1/CDD9018_A1_Grupo4_Informe.docx) · [Inventario y datos](entrega-1/CDD9018_A1_Grupo4_Inventario.xlsx) · [Mapa de partes interesadas](entrega-1/CDD9018_A1_Grupo4_MapaPartesInteresadas.docx) · [Matriz de riesgos](entrega-1/CDD9018_A1_Grupo4_Riesgos.xlsx)


Los documentos originales corresponden a los dos hitos. El Avance 2 precisa el redondeo del Avance 1 y agrega una columna auxiliar de zona. Se retiró de la copia pública del inventario la ruta local del equipo que lo editó. Las celdas y fórmulas se conservaron.

## Cómo presentar y discutir el caso

1. Usa **Presentar** para recorrer seis paradas con las flechas del teclado. Presiona Esc para salir.
2. En **Dictamen**, cambia de zona y abre los movimientos para identificar quién gana o pierde una aprobación.
3. En **Equidad**, compara etiquetas y grupos. Modifica la razón objetivo de los tres escenarios. La prueba permite discutir cómo una razón puede mejorar aun cuando se otorguen menos créditos.
4. En **Riesgos**, sigue R01 y abre sus acciones NIST o políticas asociadas. Explora la diferencia entre menciones explícitas y cobertura transversal en R08 y R13.
5. En **Gobernanza**, revisa la RACI y selecciona una decisión para conocer el responsable y la evidencia exigida.
6. En **Comité**, deja una postura por tema y descarga la minuta. Las anotaciones usan el almacenamiento local del navegador y no se sincronizan entre usuarios.

## Fuentes, cálculos y límites

- Las primeras 20 columnas de las 1.000 filas coinciden en los libros de ambos avances. Los movimientos comparan las dos decisiones de la misma fila. Hay tres ID duplicados.
- Las tasas de aprobación utilizan todas las filas del grupo. Los faltantes de v2.3 no se cuentan como rechazos. Las etiquetas territoriales exactas cubren 997 filas. Al eliminar espacios finales y armonizar tildes se obtienen 595 registros de periferia y 405 del centro.
- La brecha sin impago es la diferencia absoluta, en puntos porcentuales, entre tasas de aprobación donde `Impago_12m = 0`. La razón de aprobación es una medida distinta.
- Los tres escenarios mantienen los tamaños de grupo y alteran solo los conteos con aritmética entera. No proyectan la mora ni identifican solicitudes que deban recibir crédito. La base es sintética y las conclusiones no se trasladan a una cartera real.
- Las acciones de gobernanza, los umbrales y las decisiones son propuestas académicas. La regulación europea se usa como referencia comparativa. El estado institucional corresponde a la fecha del ejercicio.
- Los informes y las planillas documentan las referencias y el uso de IA. ChatGPT apoyó la implementación del panel y la comprobación de los cálculos adicionales.

## Estructura y reproducción

El sitio es estático, sin dependencias externas de ejecución. GitHub Pages publica desde la raíz de `main`. Al descargar el repositorio completo, se puede abrir `index.html` sin instalar software adicional. Conserva las carpetas contiguas para descargar los archivos.

| Ruta | Contenido |
|---|---|
| `entrega-1/` y `entrega-2/` | Informes y planillas |
| `assets/datos.js` | Tablas extraídas de los documentos |
| `assets/panel.js` | Cálculos, gráficos y sesión local de comité |
| `assets/estilos.css` | Presentación adaptable a escritorio, móvil e impresión |
| `herramientas/compilar.py` | Extracción y consolidación de las seis fuentes |

Para reconstruir los datos con la estructura actual de los archivos, usa Python 3.9 o superior desde la raíz del proyecto.

```sh
python -m pip install python-docx openpyxl
python herramientas/compilar.py --portable
```

La compilación comprueba que las fórmulas del libro A2 tengan resultados guardados sin errores y actualiza los enlaces de descarga cuando cambia el contenido de un archivo. El comando también produce una copia HTML autónoma en la carpeta superior con los seis documentos integrados. Si cambian las hojas, la muestra o las políticas, corresponde revisar la interpretación de los textos del panel antes de publicar de nuevo.
