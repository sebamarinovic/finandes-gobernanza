const [preguntas,etiquetas,relaciones,datos,jerarquia] = [
 [
  [
   "P02 · Calidad",
   "¿Qué solicitudes recuperamos al normalizar la zona?",
   "Solicitud, Zona, Lote",
   "zonaOriginal, tieneZona, perteneceALote",
   "S-0488, S-0572 y S-0976. Comparar texto original y zona normalizada por ID. Conciliar 997 + 3 = 1.000."
  ],
  [
   "P01 · R01",
   "¿Qué versiones quedan bajo el mínimo de paridad territorial?",
   "VersionModelo, Medicion, Indicador",
   "tieneMedicion, mideIndicador, valorMedido, umbralMinimo",
   "v2.3 y v2.4. Filtrar por paridad territorial y comparar 0,434 y 0,706 con 0,80 en Control_zona."
  ],
  [
   "P01 · Gobierno",
   "¿Qué rol responde por la decisión de despliegue de cada versión y qué evidencia la respalda?",
   "DecisionDespliegue, VersionModelo, Rol, Evidencia",
   "decideSobreVersion, tieneResponsable, requiereEvidencia",
   "Comité de IA. Contrastar versión, acta e informe de equidad con la RACI. Verificar la existencia de cada documento requerido."
  ],
  [
   "P01 · R04",
   "¿Qué solicitudes tienen una revisión humana registrada y en qué fecha?",
   "RevisionHumana, Solicitud",
   "revisaSolicitud, fechaRevision, identificador",
   "Listar ID y fecha. Contrastar con los tickets de revisión. Para medir el plazo de cinco días también hace falta la fecha de ingreso."
  ],
  [
   "P02 · Integridad",
   "¿Qué solicitudes tienen menos de dos resultados registrados para la comparación de v2.3 y v2.4?",
   "Solicitud, ResultadoVersion",
   "tieneResultado, identificador",
   "Contar resultados distintos por ID, incluidos los ceros. Excel registra dos faltantes en v2.3. Atribuirlos en OWL exige vincular cada resultado a su versión."
  ],
  [
   "P02 · Calidad",
   "¿Qué lotes cuentan con una revisión de calidad registrada y cuándo se efectuó?",
   "Lote, RevisionCalidad",
   "tieneRevision, fechaRevision",
   "Listar lote y fecha. Cotejar con la bitácora de calidad. Para acreditar el 98 % válido se requieren además los conteos del lote."
  ],
  [
   "P01 · R01",
   "¿Qué mediciones superan la brecha territorial máxima de aprobación entre buenos pagadores?",
   "Medicion, Indicador, VersionModelo",
   "evaluaVersion, mideIndicador, valorMedido, umbralMaximo",
   "Checkin_Measure, serie original. Comparar con el máximo de 5 puntos porcentuales. v2.3 registra 33,7 y v2.4 registra 13,7. Ambas lo exceden."
  ],
  [
   "P03 · R10",
   "¿De qué fuentes proceden los datos utilizados por cada versión?",
   "VersionModelo, Dato, Fuente",
   "utilizaDato, provieneDe",
   "Devolver versión, dato y fuente. Verificar el origen contra el inventario del Avance 1 y revisar los datos sin procedencia registrada."
  ],
  [
   "P03 · R14",
   "¿Qué fuentes utilizadas tienen una finalidad documentada y cuáles carecen de ese registro?",
   "VersionModelo, Dato, Fuente, Finalidad",
   "utilizaDato, provieneDe, tieneFinalidad",
   "Comparar las fuentes usadas con las que tienen finalidad registrada. Revisar cada omisión en el inventario. La base de licitud se verifica aparte."
  ],
  [
   "P03 · R07",
   "¿Qué accesos registrados afectaron a cada dato financiero seleccionado del inventario?",
   "Acceso, Dato",
   "afectaDato, identificador",
   "Cruzar los ID del inventario con los accesos y contrastar con la bitácora. Para verificar autorización hacen falta permisos y roles vinculados al acceso."
  ]
 ],
 {
  "afectaDato": "afecta al dato",
  "aplicaPolitica": "aplica la política",
  "decideSobreVersion": "decide sobre la versión",
  "estableceControl": "establece el control",
  "evaluaVersion": "evalúa la versión",
  "generaEvidencia": "genera evidencia",
  "mideIndicador": "mide el indicador",
  "mitigaRiesgo": "mitiga el riesgo",
  "perteneceALote": "pertenece al lote",
  "provieneDe": "proviene de",
  "requiereEvidencia": "requiere evidencia",
  "revisaSolicitud": "revisa la solicitud",
  "tieneFinalidad": "tiene finalidad",
  "tieneMedicion": "tiene medición",
  "tieneResponsable": "tiene como responsable",
  "tieneResultado": "tiene resultado",
  "tieneRevision": "tiene revisión de calidad",
  "tieneVersion": "tiene versión",
  "tieneZona": "tiene zona",
  "utilizaDato": "utiliza el dato",
  "estadoCumplimiento": "estado de cumplimiento",
  "estadoDespliegue": "estado de despliegue",
  "fechaEvaluacion": "fecha de evaluación",
  "fechaRevision": "fecha de revisión",
  "identificador": "identificador",
  "impacto": "impacto",
  "nivelRiesgo": "nivel de riesgo",
  "nombre": "nombre",
  "numeroVersion": "número de versión",
  "probabilidad": "probabilidad",
  "umbralMaximo": "umbral máximo",
  "umbralMinimo": "umbral mínimo",
  "unidadMedida": "unidad de medida",
  "valorMedido": "valor medido",
  "zonaOriginal": "zona original",
  "Acceso": "Acceso a datos",
  "Acta": "Acta",
  "Control": "Control",
  "Dato": "Dato",
  "Decision": "Decisión",
  "DecisionDespliegue": "Decisión de despliegue",
  "Evidencia": "Evidencia",
  "Finalidad": "Finalidad del tratamiento",
  "Fuente": "Fuente de datos",
  "Indicador": "Indicador",
  "InformeEquidad": "Informe de equidad",
  "Lote": "Lote de solicitudes",
  "Medicion": "Medición",
  "Politica": "Política",
  "RegistroAcceso": "Registro de acceso",
  "ResultadoVersion": "Resultado por versión",
  "Revision": "Revisión",
  "RevisionCalidad": "Revisión de calidad",
  "RevisionHumana": "Revisión humana",
  "Riesgo": "Riesgo",
  "Rol": "Rol",
  "SistemaIA": "Sistema de inteligencia artificial",
  "Solicitud": "Solicitud de crédito",
  "VersionModelo": "Versión del modelo",
  "Zona": "Zona geográfica"
 },
 [
  [
   "afectaDato",
   "Acceso",
   "Dato"
  ],
  [
   "aplicaPolitica",
   "SistemaIA",
   "Politica"
  ],
  [
   "decideSobreVersion",
   "DecisionDespliegue",
   "VersionModelo"
  ],
  [
   "estableceControl",
   "Politica",
   "Control"
  ],
  [
   "evaluaVersion",
   "Medicion",
   "VersionModelo"
  ],
  [
   "generaEvidencia",
   "Control",
   "Evidencia"
  ],
  [
   "mideIndicador",
   "Medicion",
   "Indicador"
  ],
  [
   "mitigaRiesgo",
   "Control",
   "Riesgo"
  ],
  [
   "perteneceALote",
   "Solicitud",
   "Lote"
  ],
  [
   "provieneDe",
   "Dato",
   "Fuente"
  ],
  [
   "requiereEvidencia",
   "Decision",
   "Evidencia"
  ],
  [
   "revisaSolicitud",
   "RevisionHumana",
   "Solicitud"
  ],
  [
   "tieneFinalidad",
   "Fuente",
   "Finalidad"
  ],
  [
   "tieneMedicion",
   "VersionModelo",
   "Medicion"
  ],
  [
   "tieneResponsable",
   "Decision",
   "Rol"
  ],
  [
   "tieneResultado",
   "Solicitud",
   "ResultadoVersion"
  ],
  [
   "tieneRevision",
   "Lote",
   "RevisionCalidad"
  ],
  [
   "tieneVersion",
   "SistemaIA",
   "VersionModelo"
  ],
  [
   "tieneZona",
   "Solicitud",
   "Zona"
  ],
  [
   "utilizaDato",
   "VersionModelo",
   "Dato"
  ]
 ],
 [
  [
   "estadoCumplimiento",
   ":Medicion",
   "string"
  ],
  [
   "estadoDespliegue",
   ":DecisionDespliegue",
   "string"
  ],
  [
   "fechaEvaluacion",
   ":Medicion",
   "dateTime"
  ],
  [
   "fechaRevision",
   ":Revision",
   "dateTime"
  ],
  [
   "identificador",
   "owl:Thing",
   "string"
  ],
  [
   "impacto",
   ":Riesgo",
   "integer"
  ],
  [
   "nivelRiesgo",
   ":Riesgo",
   "string"
  ],
  [
   "nombre",
   "owl:Thing",
   "string"
  ],
  [
   "numeroVersion",
   ":VersionModelo",
   "string"
  ],
  [
   "probabilidad",
   ":Riesgo",
   "integer"
  ],
  [
   "umbralMaximo",
   ":Indicador",
   "decimal"
  ],
  [
   "umbralMinimo",
   ":Indicador",
   "decimal"
  ],
  [
   "unidadMedida",
   ":Indicador",
   "string"
  ],
  [
   "valorMedido",
   ":Medicion",
   "decimal"
  ],
  [
   "zonaOriginal",
   ":Solicitud",
   "string"
  ]
 ],
 [
  [
   "Acta",
   "Evidencia"
  ],
  [
   "DecisionDespliegue",
   "Decision"
  ],
  [
   "InformeEquidad",
   "Evidencia"
  ],
  [
   "RegistroAcceso",
   "Evidencia"
  ],
  [
   "RevisionCalidad",
   "Revision"
  ],
  [
   "RevisionHumana",
   "Revision"
  ]
 ]
];