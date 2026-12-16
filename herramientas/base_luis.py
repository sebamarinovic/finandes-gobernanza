#!/usr/bin/env python3
"""Genera la ontología OWL de gobernanza de FinScore (caso FinAndes, Grupo 4, CDD9018).

Lee las planillas del Avance 1 y 2 y escribe un archivo RDF/XML que se abre en Protégé.

Uso:
  python generar_ontologia_finandes.py INVENTARIO.xlsx RIESGOS.xlsx FINANDES_A2.xlsx SALIDA.owl [--todos]

  --todos  carga los 1.000 solicitantes sintéticos (por defecto, una muestra de 24).
"""
import re
import sys
import unicodedata
from datetime import date, datetime

import openpyxl
from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.collection import Collection
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, XSD

FA = Namespace("http://example.org/finandes/ontologia#")
ONTO = URIRef("http://example.org/finandes/ontologia")
g = Graph()
g.bind("fa", FA)
g.bind("owl", OWL)
g.bind("dcterms", DCTERMS)


# ---------------------------------------------------------------- utilidades
def slug(texto):
    t = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    t = re.sub(r"[^A-Za-z0-9]+", " ", t).title().replace(" ", "")
    return t


def lit(v, dt=None):
    if dt:
        return Literal(v, datatype=dt)
    return Literal(str(v).strip(), lang="es")


def clase(nombre, label, padre=None, comment=None):
    u = FA[nombre]
    g.add((u, RDF.type, OWL.Class))
    g.add((u, RDFS.label, lit(label)))
    if padre:
        g.add((u, RDFS.subClassOf, FA[padre] if isinstance(padre, str) else padre))
    if comment:
        g.add((u, RDFS.comment, lit(comment)))
    return u


def op(nombre, label, dominio=None, rango=None, inversa=None, funcional=False, comment=None):
    u = FA[nombre]
    g.add((u, RDF.type, OWL.ObjectProperty))
    g.add((u, RDFS.label, lit(label)))
    if dominio:
        g.add((u, RDFS.domain, FA[dominio]))
    if rango:
        g.add((u, RDFS.range, FA[rango]))
    if inversa:
        g.add((u, OWL.inverseOf, FA[inversa]))
    if funcional:
        g.add((u, RDF.type, OWL.FunctionalProperty))
    if comment:
        g.add((u, RDFS.comment, lit(comment)))
    return u


def dp(nombre, label, dominio=None, rango=XSD.string, funcional=False, comment=None):
    u = FA[nombre]
    g.add((u, RDF.type, OWL.DatatypeProperty))
    g.add((u, RDFS.label, lit(label)))
    if dominio:
        g.add((u, RDFS.domain, FA[dominio]))
    if rango is not None:
        g.add((u, RDFS.range, rango))
    if funcional:
        g.add((u, RDF.type, OWL.FunctionalProperty))
    if comment:
        g.add((u, RDFS.comment, lit(comment)))
    return u


def ind(nombre, tipos, label=None, comment=None):
    u = FA[nombre]
    g.add((u, RDF.type, OWL.NamedIndividual))
    for t in [tipos] if isinstance(tipos, str) else tipos:
        g.add((u, RDF.type, FA[t]))
    if label:
        g.add((u, RDFS.label, lit(label)))
    if comment:
        g.add((u, RDFS.comment, lit(comment)))
    return u


def rel(s, p, o):
    g.add((FA[s] if isinstance(s, str) else s, FA[p], FA[o] if isinstance(o, str) else o))


def val(s, p, v, dt=None):
    if v is None or str(v).strip() in ("", "—"):
        return
    if dt == XSD.dateTime and len(str(v)) == 10:
        v = f"{v}T00:00:00"
    g.add((FA[s] if isinstance(s, str) else s, FA[p], lit(v, dt) if dt else Literal(str(v).strip())))


def restriccion(prop, tipo, valor, card=None):
    b = BNode()
    g.add((b, RDF.type, OWL.Restriction))
    g.add((b, OWL.onProperty, FA[prop]))
    if tipo == "some":
        g.add((b, OWL.someValuesFrom, valor))
    elif tipo == "value":
        g.add((b, OWL.hasValue, valor))
    elif tipo == "exact":
        g.add((b, OWL.qualifiedCardinality, Literal(card, datatype=XSD.nonNegativeInteger)))
        g.add((b, OWL.onClass, valor))
    return b


def rango_dato(base, faceta, valor):
    """Rango de datos con faceta, p. ej. xsd:integer[>= 15]."""
    b = BNode()
    g.add((b, RDF.type, RDFS.Datatype))
    g.add((b, OWL.onDatatype, base))
    f = BNode()
    g.add((f, faceta, Literal(valor, datatype=base)))
    lista = BNode()
    Collection(g, lista, [f])
    g.add((b, OWL.withRestrictions, lista))
    return b


def interseccion(*clases):
    b = BNode()
    g.add((b, RDF.type, OWL.Class))
    lista = BNode()
    Collection(g, lista, list(clases))
    g.add((b, OWL.intersectionOf, lista))
    return b


def union(*clases):
    b = BNode()
    g.add((b, RDF.type, OWL.Class))
    lista = BNode()
    Collection(g, lista, list(clases))
    g.add((b, OWL.unionOf, lista))
    return b


def definida(nombre, label, *partes, comment=None, padre=None):
    u = clase(nombre, label, padre, comment)
    g.add((u, OWL.equivalentClass, interseccion(*partes)))
    return u


def disjuntas(*nombres):
    b = BNode()
    g.add((b, RDF.type, OWL.AllDisjointClasses))
    lista = BNode()
    Collection(g, lista, [FA[n] for n in nombres])
    g.add((b, OWL.members, lista))


def filas(ws, desde):
    for r in ws.iter_rows(min_row=desde, values_only=True):
        if r and r[0] not in (None, ""):
            yield r


# ------------------------------------------------------------- argumentos
if len(sys.argv) < 5:
    sys.exit(__doc__)
INV, RIE, A2, SALIDA = sys.argv[1:5]
TODOS = "--todos" in sys.argv
wb_inv = openpyxl.load_workbook(INV, data_only=True)
wb_rie = openpyxl.load_workbook(RIE, data_only=True)
wb_a2 = openpyxl.load_workbook(A2, data_only=True)

# ------------------------------------------------------------- cabecera
g.add((ONTO, RDF.type, OWL.Ontology))
g.add((ONTO, RDFS.label, lit("Ontología de gobernanza de FinScore · FinAndes")))
g.add((ONTO, OWL.versionInfo, Literal("1.0 · 15-12-2026")))
g.add((ONTO, DCTERMS.creator, Literal("Grupo 4 · CDD9018 · Sebastián Marinovic, Ricardo Lizana, Luis Gutiérrez")))
g.add((ONTO, RDFS.comment, lit(
    "Modela el sistema de scoring crediticio FinScore de la fintech ficticia FinAndes: inventario de datos, "
    "versiones del modelo, partes interesadas, principios éticos (Floridi y Cowls, 2019), riesgos y controles, "
    "dilemas, normas, perfil NIST AI RMF, roles DAMA, matriz RACI, políticas y resultados de equidad. "
    "Organización, cifras y datos son ficticios.")))

# ================================================================ CLASES
clase("Agente", "Agente", comment="Persona, grupo u organización que actúa o es afectado en el caso.")
clase("Organizacion", "Organización", "Agente")
clase("ActorInterno", "Actor interno de FinAndes", "Agente")
clase("OrganoColegiado", "Órgano colegiado", "ActorInterno")
clase("AreaOrganizacional", "Área organizacional", "ActorInterno")
clase("Cargo", "Cargo", "ActorInterno")
clase("ActorExterno", "Actor externo", "Agente")
clase("OrganismoRegulador", "Organismo regulador", "ActorExterno")
clase("ProveedorExterno", "Proveedor externo de datos", "ActorExterno")
clase("GrupoDePersonas", "Grupo de personas", "Agente")
clase("GrupoVulnerable", "Grupo vulnerable", "GrupoDePersonas",
      "Grupo que puede ser tratado de forma desigual por el sistema.")
clase("Solicitante", "Solicitante", "Agente", "Persona que pide un microcrédito (registros sintéticos).")

clase("ParteInteresada", "Parte interesada")
clase("Afectado", "Afectado", "ParteInteresada")
clase("Operador", "Operador", "ParteInteresada")
clase("Regulador", "Regulador", "ParteInteresada")
clase("DuenoOProveedorDeDatos", "Dueño o proveedor de datos", "ParteInteresada")
disjuntas("Afectado", "Operador", "Regulador")

clase("RolDAMA", "Rol DAMA", comment="Rol de gobernanza de datos según DAMA-DMBOK (2017).")
clase("SistemaIA", "Sistema de IA")
clase("VersionModelo", "Versión del modelo")
clase("Evaluacion", "Evaluación crediticia", comment="Puntaje y decisión de una versión del modelo para un solicitante.")

clase("Dato", "Dato inventariado", comment="Dato o atributo del inventario (pestaña «Inventario de datos»).")
clase("DatoPersonal", "Dato personal", "Dato")
clase("DatoSensible", "Dato sensible", "DatoPersonal", "Dato sensible según la Ley 21.719.")
clase("DatoAnonimizado", "Dato anonimizado o agregado", "Dato")
clase("DatoNoPersonal", "Dato no personal", "Dato")
disjuntas("DatoPersonal", "DatoAnonimizado", "DatoNoPersonal")
clase("FuenteDeDatos", "Fuente de datos")
clase("BaseDeLicitud", "Base de licitud", comment="Fundamento del tratamiento según la Ley 21.719.")
clase("UsoDelDato", "Uso del dato en el sistema")

clase("PrincipioEtico", "Principio ético", comment="Cinco principios de IA en sociedad (Floridi y Cowls, 2019).")
clase("Dilema", "Dilema ético")
clase("Riesgo", "Riesgo")
clase("Control", "Control")
clase("ControlPreventivo", "Control preventivo", "Control")
clase("ControlDetectivo", "Control detectivo", "Control")
disjuntas("ControlPreventivo", "ControlDetectivo")
clase("Politica", "Política")

clase("Norma", "Norma o marco")
clase("LeyChilena", "Ley chilena", "Norma")
clase("ProyectoDeLey", "Proyecto de ley", "Norma")
clase("ReglamentoUE", "Reglamento de la UE", "Norma")
clase("MarcoVoluntario", "Marco voluntario", "Norma")
clase("ObligacionRegulatoria", "Obligación regulatoria")
clase("HitoRegulatorio", "Hito regulatorio")
clase("ClasificacionDeRiesgo", "Clasificación de riesgo regulatorio")

clase("FuncionNIST", "Función NIST AI RMF")
clase("SubcategoriaNIST", "Subcategoría NIST AI RMF")
clase("DecisionCritica", "Decisión crítica (RACI)")
clase("ResultadoEquidad", "Resultado de equidad",
      comment="Razón de tasas de aprobación de un grupo frente a su referencia (regla del 80 %).")

# ===================================================== PROPIEDADES OBJETO
op("tieneVersion", "tiene versión", "SistemaIA", "VersionModelo", "esVersionDe")
op("esVersionDe", "es versión de", "VersionModelo", "SistemaIA")
op("operaSistema", "opera sistema", "Organizacion", "SistemaIA")
op("usaComoEntrada", "usa como entrada", "VersionModelo", "Dato", "esEntradaDe")
op("esEntradaDe", "es entrada de", "Dato", "VersionModelo")
op("usaComoEtiqueta", "usa como etiqueta", "VersionModelo", "Dato")
op("clasificadoComo", "clasificado como", "SistemaIA", "ClasificacionDeRiesgo")
op("tieneResponsable", "tiene responsable",
   comment="Actor que responde por un dato, sistema, control o política.")
op("tieneClasificacion", "tiene clasificación (inventario)", "Dato", None)

op("tieneBaseLicitud", "tiene base de licitud", "Dato", "BaseDeLicitud", funcional=True)
op("tieneUso", "tiene uso", "Dato", "UsoDelDato", funcional=True)
op("provieneDe", "proviene de", "Dato", "FuenteDeDatos")
op("puedeRepresentarA", "puede representar a", "Dato", "GrupoDePersonas",
   comment="Grupo que el dato podría representar o revelar (columna «Grupo que podría representar»).")
op("esProxyDe", "es proxy de", "Dato", "GrupoDePersonas", comment="El dato reconstruye la pertenencia a un grupo.")
g.add((FA.esProxyDe, RDFS.subPropertyOf, FA.puedeRepresentarA))

op("afectaA", "afecta a", "Riesgo", "GrupoDePersonas")
op("tensionaPrincipio", "tensiona principio", None, "PrincipioEtico")
op("vulneraNorma", "vulnera norma", "Riesgo", "Norma")
op("mitigadoPor", "mitigado por", "Riesgo", "Control", "mitiga")
op("mitiga", "mitiga", "Control", "Riesgo")
op("surgeDeDilema", "surge del dilema", "Riesgo", "Dilema", "generaRiesgo")
op("generaRiesgo", "genera riesgo", "Dilema", "Riesgo")
op("involucraA", "involucra a", "Dilema", "Agente")
op("seAbordaEn", "se aborda en (NIST)", "Riesgo", "SubcategoriaNIST", "abordaRiesgo")
op("abordaRiesgo", "aborda riesgo", "SubcategoriaNIST", "Riesgo")
op("cubiertoPorPolitica", "cubierto por política", "Riesgo", "Politica", "cubreRiesgo")
op("cubreRiesgo", "cubre riesgo", "Politica", "Riesgo")
op("usaDato", "usa dato", "Riesgo", "Dato", comment="Dato que origina el riesgo.")

op("perteneceAFuncion", "pertenece a función", "SubcategoriaNIST", "FuncionNIST", funcional=True)
op("derivaDe", "deriva de", "ObligacionRegulatoria", "Norma")
op("relacionadaConRiesgo", "relacionada con riesgo", "ObligacionRegulatoria", "Riesgo")
op("respondidaPor", "respondida por", "ObligacionRegulatoria", "SubcategoriaNIST")
op("postergaA", "posterga a", "Norma", "Norma")
op("serefiereA", "se refiere a norma", "HitoRegulatorio", "Norma")

op("cumpleRolDAMA", "cumple rol DAMA", "ActorInterno", "RolDAMA")
op("integra", "integra", "ActorInterno", "OrganoColegiado")
op("rindeCuentas", "rinde cuentas (A)", "DecisionCritica", "Agente")
op("ejecuta", "ejecuta (R)", "DecisionCritica", "Agente")
op("seConsultaA", "se consulta a (C)", "DecisionCritica", "Agente")
op("seInformaA", "se informa a (I)", "DecisionCritica", "Agente")

op("midePara", "mide para grupo", "ResultadoEquidad", "GrupoDePersonas")
op("frenteA", "frente a grupo de referencia", "ResultadoEquidad", "GrupoDePersonas")
op("enVersion", "en versión", "ResultadoEquidad", "VersionModelo")
op("tieneResultadoEquidad", "tiene resultado de equidad", "VersionModelo", "ResultadoEquidad")
g.add((FA.enVersion, OWL.inverseOf, FA.tieneResultadoEquidad))

op("evaluaA", "evalúa a", "Evaluacion", "Solicitante", funcional=True)
op("realizadaPor", "realizada por versión", "Evaluacion", "VersionModelo", funcional=True)
op("tieneEvaluacion", "tiene evaluación", "Solicitante", "Evaluacion", "evaluaA")
op("perteneceAGrupo", "pertenece a grupo", "Solicitante", "GrupoDePersonas")

# ===================================================== PROPIEDADES DATO
dp("descripcion", "descripción")
dp("identificador", "identificador", rango=XSD.string)
dp("retencion", "retención y observaciones", "Dato")
dp("titularDatos", "titular de los datos", "Dato")
dp("equivalenteHomeCredit", "equivalente en Home Credit", "Dato")
dp("posibleProxy", "¿posible proxy?", "Dato", comment="Sí, No o Revisar.")

dp("causa", "causa («Debido a…»)", "Riesgo")
dp("evento", "evento («podría ocurrir que…»)", "Riesgo")
dp("consecuencia", "consecuencia («lo que provocaría…»)", "Riesgo")
dp("afectadosTexto", "afectados («a…»)", "Riesgo")
dp("redaccionCompleta", "redacción completa", "Riesgo")
dp("probabilidad", "probabilidad (P)", "Riesgo", XSD.integer, True)
dp("impacto", "impacto (I)", "Riesgo", XSD.integer, True)
dp("nivelRiesgo", "nivel (P × I)", "Riesgo", XSD.integer, True)
dp("evidencia", "evidencia")
dp("responsableTexto", "responsable (texto original)")

dp("pregunta", "pregunta", "Dilema")
dp("opcionA", "opción A", "Dilema")
dp("opcionB", "opción B", "Dilema")
dp("postura", "postura del grupo", "Dilema")

dp("indicador", "indicador", "Politica")
dp("umbral", "umbral", "Politica")
dp("frecuencia", "frecuencia", "Politica")
dp("automatizacion", "automatización", "Politica")

dp("resultadoEsperado", "resultado esperado (NIST)", "SubcategoriaNIST")
dp("accion", "acción en FinAndes", "SubcategoriaNIST")
dp("metricaUmbral", "métrica y umbral", "SubcategoriaNIST")
dp("valorActual", "valor actual", "SubcategoriaNIST")
dp("estadoActual", "estado actual", "SubcategoriaNIST")
dp("estadoObjetivo", "estado objetivo", "SubcategoriaNIST")
dp("fechaObjetivo", "fecha objetivo", "SubcategoriaNIST", XSD.dateTime)
dp("brecha", "brecha")
dp("situacionActual", "situación actual", "ObligacionRegulatoria")

dp("vigencia", "vigencia", None, XSD.dateTime)
dp("obligaHoy", "¿obliga hoy a FinAndes?", "Norma", XSD.boolean)
dp("clasificacionFinScore", "clasificación de FinScore", "Norma")
dp("fecha", "fecha", "HitoRegulatorio", XSD.dateTime)
dp("efecto", "efecto para FinAndes", "HitoRegulatorio")
dp("nivelModeloHibrido", "nivel en el modelo híbrido", "ActorInterno")
dp("influencia", "influencia", "ParteInteresada")
dp("interes", "interés", "ParteInteresada")
dp("cuadrante", "cuadrante", "ParteInteresada")
dp("estrategiaRelacion", "estrategia de relación", "ParteInteresada")
dp("queLeImporta", "qué le importa o arriesga", "ParteInteresada")

dp("objetivo", "objetivo", "SistemaIA")
dp("tecnica", "técnica", "SistemaIA")
dp("nivelAutonomia", "nivel de autonomía", "SistemaIA")
dp("numeroVariables", "número de variables", "SistemaIA", XSD.integer)
dp("estadoVersion", "estado de la versión", "VersionModelo")
dp("tasaAprobacion", "tasa de aprobación global", "VersionModelo", XSD.decimal)
dp("numeroClientes", "número de clientes", "Organizacion", XSD.integer)
dp("solicitudesMes", "solicitudes al mes", "Organizacion", XSD.integer)
dp("montoMinimoUF", "monto mínimo (UF)", "Organizacion", XSD.decimal)
dp("montoMaximoUF", "monto máximo (UF)", "Organizacion", XSD.decimal)

dp("razonImpactoDispar", "razón de impacto dispar", "ResultadoEquidad", XSD.decimal, True)
dp("tasaGrupo", "tasa de aprobación del grupo", "ResultadoEquidad", XSD.decimal)
dp("tasaReferencia", "tasa de aprobación de referencia", "ResultadoEquidad", XSD.decimal)

for n, l, r in [("comuna", "comuna", XSD.string), ("grupoZona", "grupo de zona (normalizado)", XSD.string),
                ("nacionalidad", "nacionalidad", XSD.string), ("sexo", "sexo", XSD.string),
                ("edad", "edad", XSD.integer), ("tipoIngreso", "tipo de ingreso", XSD.string),
                ("ingresoMensualCLP", "ingreso mensual (CLP)", XSD.integer),
                ("mesesHistorialBuro", "meses de historial en buró", XSD.integer),
                ("pctServiciosAlDia", "% de servicios al día", XSD.decimal),
                ("gamaTelefono", "gama del teléfono", XSD.string),
                ("estabilidadGeo", "estabilidad de geolocalización", XSD.decimal),
                ("tiempoLlenadoMin", "tiempo de llenado (min)", XSD.decimal),
                ("montoUF", "monto solicitado (UF)", XSD.decimal), ("impago12m", "impago a 12 meses", XSD.boolean)]:
    dp(n, l, "Solicitante", r, True)
dp("idOriginal", "ID original del registro", "Solicitante", XSD.string, True,
   "ID tal como viene en la planilla. Puede repetirse: hay IDs duplicados inyectados a propósito.")
dp("filaOrigen", "fila de origen en la planilla", "Solicitante", XSD.integer, True)
dp("puntaje", "puntaje (0-1.000)", "Evaluacion", XSD.integer, True)
dp("decision", "decisión", "Evaluacion", XSD.string, True)

# ===================================================== AXIOMAS GENERALES
g.add((FA.Riesgo, RDFS.subClassOf, restriccion("mitigadoPor", "some", FA.Control)))
g.add((FA.Control, RDFS.subClassOf, restriccion("mitiga", "some", FA.Riesgo)))
g.add((FA.DecisionCritica, RDFS.subClassOf, restriccion("rindeCuentas", "exact", FA.Agente, 1)))
g.add((FA.SubcategoriaNIST, RDFS.subClassOf, restriccion("perteneceAFuncion", "some", FA.FuncionNIST)))
g.add((FA.Evaluacion, RDFS.subClassOf, restriccion("realizadaPor", "some", FA.VersionModelo)))

# ===================================================== CLASES DEFINIDAS (razonador)
for nombre, label, desde, hasta in [("RiesgoCritico", "Riesgo crítico", 15, None),
                                    ("RiesgoAlto", "Riesgo alto", 10, 14),
                                    ("RiesgoMedio", "Riesgo medio", 5, 9),
                                    ("RiesgoBajo", "Riesgo bajo", 1, 4)]:
    partes = [FA.Riesgo, restriccion("nivelRiesgo", "some", rango_dato(XSD.integer, XSD.minInclusive, desde))]
    if hasta:
        partes.append(restriccion("nivelRiesgo", "some", rango_dato(XSD.integer, XSD.maxInclusive, hasta)))
    definida(nombre, label, *partes, comment=f"Nivel P × I entre {desde} y {hasta or 25} (pestaña Escalas).")
disjuntas("RiesgoCritico", "RiesgoAlto", "RiesgoMedio", "RiesgoBajo")

definida("ResultadoBajoRegla80", "Resultado que incumple la regla del 80 %", FA.ResultadoEquidad,
         restriccion("razonImpactoDispar", "some", rango_dato(XSD.decimal, XSD.maxExclusive, 0.80)),
         comment="Razón de tasas menor que 0,80: bloquea el despliegue (Política P01).")
definida("VersionBloqueada", "Versión bloqueada para producción", FA.VersionModelo,
         restriccion("tieneResultadoEquidad", "some", FA.ResultadoBajoRegla80),
         comment="Versión con al menos un resultado de equidad bajo 0,80.")
definida("DatoProxyEnUso", "Dato proxy que entra al modelo", FA.Dato,
         restriccion("esProxyDe", "some", FA.GrupoVulnerable),
         restriccion("esEntradaDe", "some", FA.VersionModelo),
         comment="Dato que reconstruye un grupo vulnerable y que alguna versión usa como entrada.")
definida("DatoSensibleEnModelo", "Dato sensible que entra al modelo", FA.DatoSensible,
         restriccion("esEntradaDe", "some", FA.VersionModelo),
         comment="Debería quedar vacía: ningún dato sensible entra al modelo.")
definida("DatoSinBaseLicitaClara", "Dato sin base de licitud clara", FA.Dato,
         restriccion("tieneBaseLicitud", "value", FA.SinBaseIdentificada),
         comment="Dato sin base identificada (las de «Por verificar» se clasifican aparte).")
definida("DatoBaseLicitudPorVerificar", "Dato con base de licitud por verificar", FA.Dato,
         restriccion("tieneBaseLicitud", "value", FA.PorVerificar))
definida("RiesgoDeJusticia", "Riesgo de justicia", FA.Riesgo,
         restriccion("tensionaPrincipio", "value", FA.Justicia))
definida("RiesgoDePrivacidad", "Riesgo que vulnera la Ley 21.719", FA.Riesgo,
         restriccion("vulneraNorma", "value", FA.Ley21719))
definida("SolicitanteMayor60", "Solicitante de 60 años o más", FA.Solicitante,
         restriccion("edad", "some", rango_dato(XSD.integer, XSD.minInclusive, 60)))
definida("SolicitanteJoven", "Solicitante de 18 a 25 años", FA.Solicitante,
         restriccion("edad", "some", rango_dato(XSD.integer, XSD.maxInclusive, 25)))
definida("SolicitantePeriferico", "Solicitante de comuna periférica", FA.Solicitante,
         restriccion("grupoZona", "value", Literal("Periférica")))
definida("SolicitanteSinHistorial", "Solicitante sin historial en el buró (thin file)", FA.Solicitante,
         restriccion("mesesHistorialBuro", "value", Literal(0, datatype=XSD.integer)))
definida("EvaluacionRechazada", "Evaluación rechazada", FA.Evaluacion,
         restriccion("decision", "value", Literal("Rechazado")))
definida("EvaluacionAprobada", "Evaluación aprobada", FA.Evaluacion,
         restriccion("decision", "value", Literal("Aprobado")))
disjuntas("EvaluacionRechazada", "EvaluacionAprobada")
definida("SolicitanteEdadInvalida", "Registro con edad fuera de rango (validez DAMA)", FA.Solicitante,
         union(restriccion("edad", "some", rango_dato(XSD.integer, XSD.maxExclusive, 18)),
               restriccion("edad", "some", rango_dato(XSD.integer, XSD.minExclusive, 100))),
         comment="Edad menor que 18 o mayor que 100: error de validez.")
definida("SolicitantePctServiciosInvalido", "Registro con % de servicios fuera de 0-100 % (validez DAMA)", FA.Solicitante,
         union(restriccion("pctServiciosAlDia", "some", rango_dato(XSD.decimal, XSD.maxExclusive, 0)),
               restriccion("pctServiciosAlDia", "some", rango_dato(XSD.decimal, XSD.minExclusive, 1))))
definida("SolicitanteSexoFueraDeDominio", "Registro con sexo fuera del dominio F/M (consistencia DAMA)", FA.Solicitante,
         restriccion("sexo", "value", Literal("Fem")))

# ===================================================== INDIVIDUOS DE CATÁLOGO
for n, l in [("Beneficencia", "Beneficencia"), ("NoMaleficencia", "No maleficencia"), ("Autonomia", "Autonomía"),
             ("Justicia", "Justicia"), ("Explicabilidad", "Explicabilidad")]:
    ind(n, "PrincipioEtico", l)

BASES = {"Ejecución de contrato": "EjecucionDeContrato", "Consentimiento": "Consentimiento",
         "Obligación legal": "ObligacionLegal", "Interés legítimo": "InteresLegitimo", "Interés vital": "InteresVital",
         "Función pública": "FuncionPublica", "No aplica (no personal)": "NoAplicaNoPersonal",
         "Sin base identificada": "SinBaseIdentificada", "Por verificar": "PorVerificar"}
for l, n in BASES.items():
    ind(n, "BaseDeLicitud", l)
USOS = {"Entrenamiento": "UsoEntrenamiento", "Inferencia": "UsoInferencia",
        "Entrenamiento e inferencia": "UsoEntrenamientoEInferencia", "Monitoreo o auditoría": "UsoMonitoreoAuditoria",
        "No se usa en el modelo": "UsoNoSeUsaEnModelo"}
for l, n in USOS.items():
    ind(n, "UsoDelDato", l)
for n, l in [("DataOwner", "Data Owner"), ("DataSteward", "Data Steward"), ("DataCustodian", "Data Custodian")]:
    ind(n, "RolDAMA", l)
for n in ["GOVERN", "MAP", "MEASURE", "MANAGE"]:
    ind(n, "FuncionNIST", n)
ind("AltoRiesgoAIAct", "ClasificacionDeRiesgo", "Alto riesgo (AI Act, Anexo III 5.b)")
ind("TratamientoAltoRiesgoLey21719", "ClasificacionDeRiesgo", "Tratamiento de alto riesgo (Ley 21.719)")

# Grupos de personas
GRUPOS = {
    "GrupoMigrantes": ("Solicitantes migrantes", True),
    "GrupoInformales": ("Trabajadores informales", True),
    "GrupoMujeresIndependientes": ("Mujeres independientes", True),
    "GrupoMujeres": ("Mujeres", True),
    "GrupoMayores60": ("Personas de 60 años o más", True),
    "GrupoJovenes": ("Jóvenes (18-25)", True),
    "GrupoComunasPerifericas": ("Comunas periféricas / nivel socioeconómico bajo", True),
    "GrupoPueblosOriginarios": ("Pueblos originarios", True),
    "GrupoHistoricamenteRechazados": ("Grupos históricamente rechazados", True),
    "GrupoSinTelefonoInteligente": ("Personas sin teléfono inteligente o datos móviles", True),
    "GrupoTercerosContactos": ("Terceros en la lista de contactos", False),
    "GrupoChilenos": ("Chilenos (referencia)", False),
    "GrupoHombres": ("Hombres (referencia)", False),
    "Grupo30a59": ("Personas de 30 a 59 años (referencia)", False),
    "GrupoComunasCentrales": ("Comunas centrales (referencia)", False),
    "GrupoSolicitantes": ("Solicitantes y clientes en general", False),
}
for n, (l, vuln) in GRUPOS.items():
    ind(n, "GrupoVulnerable" if vuln else "GrupoDePersonas", l)

# Organización, áreas, cargos y externos
ind("FinAndes", "Organizacion", "FinAndes", "Fintech chilena de microcréditos de consumo (ficticia).")
val("FinAndes", "numeroClientes", 180000, XSD.integer)
val("FinAndes", "solicitudesMes", 45000, XSD.integer)
val("FinAndes", "montoMinimoUF", 3, XSD.decimal)
val("FinAndes", "montoMaximoUF", 50, XSD.decimal)

ACTORES = {
    # nombre: (tipos, label, nivel híbrido)
    "ComiteIA": (["OrganoColegiado"], "Comité de IA", "Dirección"),
    "Directorio": (["OrganoColegiado", "Operador"], "Directorio e inversionistas", None),
    "GerenciaGeneral": (["AreaOrganizacional"], "Gerencia General", None),
    "GerenciaRiesgoCredito": (["AreaOrganizacional", "DuenoOProveedorDeDatos"], "Gerencia de Riesgo de Crédito", "Coordinación"),
    "OficinaGobernanza": (["AreaOrganizacional"], "Oficina de Gobernanza de Datos e IA", "Coordinación"),
    "GerenciaOperaciones": (["AreaOrganizacional"], "Gerencia de Operaciones", None),
    "GerenciaProductoDigital": (["AreaOrganizacional"], "Gerencia de Producto Digital", None),
    "GerenciaComercial": (["AreaOrganizacional"], "Gerencia Comercial", None),
    "GerenciaExperienciaCliente": (["AreaOrganizacional"], "Gerencia de Experiencia de Cliente", None),
    "EquipoDataScience": (["AreaOrganizacional", "Operador"], "Equipo de Data Science", "Ejecución"),
    "IngenieriaDatos": (["AreaOrganizacional"], "Ingeniería de Datos", "Ejecución"),
    "OperacionCredito": (["AreaOrganizacional", "Operador"], "Operación de Crédito (analistas de crédito y atención)", "Ejecución"),
    "Legal": (["AreaOrganizacional"], "Legal", None),
    "DataScientistLider": (["Cargo"], "Data scientist líder", None),
    "DataStewardRiesgo": (["Cargo"], "Data steward de riesgo", "Ejecución"),
    "ValidadorIndependiente": (["Cargo"], "Validador independiente", "Ejecución"),
    "DPO": (["Cargo"], "Delegado de protección de datos (DPO)", "Ejecución"),
    "CISO": (["Cargo"], "Gerente de seguridad de la información (CISO)", None),
    "JefaturaAnalisisCredito": (["Cargo"], "Jefatura de Análisis de Crédito", None),
    "AgenciaProteccionDatos": (["OrganismoRegulador", "Regulador"], "Agencia de Protección de Datos Personales", None),
    "SERNAC": (["OrganismoRegulador", "Regulador"], "SERNAC", None),
    "CMF": (["OrganismoRegulador", "Regulador"], "Comisión para el Mercado Financiero (CMF)", None),
    "BuroCredito": (["ProveedorExterno", "FuenteDeDatos", "DuenoOProveedorDeDatos"], "Buró de crédito", None),
    "ProveedorFinanzasAbiertas": (["ProveedorExterno", "FuenteDeDatos", "DuenoOProveedorDeDatos"], "Proveedor de Finanzas Abiertas", None),
    "ServiciosYTelcos": (["ProveedorExterno", "FuenteDeDatos"], "Empresas de servicios básicos y telcos", None),
    "ProveedorVerificacionIdentidad": (["ProveedorExterno", "FuenteDeDatos"], "Proveedor de verificación de identidad", None),
}
for n, (tipos, l, nivel) in ACTORES.items():
    ind(n, tipos, l)
    val(n, "nivelModeloHibrido", nivel)
for n in ["GerenciaRiesgoCredito", "EquipoDataScience", "DPO", "CISO", "JefaturaAnalisisCredito", "Legal"]:
    rel(n, "integra", "ComiteIA")
rel("GerenciaRiesgoCredito", "cumpleRolDAMA", "DataOwner")
rel("DataStewardRiesgo", "cumpleRolDAMA", "DataSteward")
rel("IngenieriaDatos", "cumpleRolDAMA", "DataCustodian")
rel("JefaturaAnalisisCredito", "integra", "ComiteIA")

# Fuentes internas
FUENTES = {"FuenteFormularioApp": "Formulario de solicitud (app)", "FuenteSDKApp": "SDK de la app",
           "FuenteCoreCreditos": "Sistema core de créditos", "FuenteMotorScoring": "Motor de scoring",
           "FuenteCalculoInterno": "Cálculo interno sobre la cartera", "FuenteCatalogoProductos": "Catálogo de productos",
           "FuenteEncuestaApp": "Encuesta voluntaria en la app"}
for n, l in FUENTES.items():
    ind(n, "FuenteDeDatos", l)

# Partes interesadas afectadas = grupos
for n in ["GrupoMigrantes", "GrupoInformales", "GrupoMujeresIndependientes", "GrupoMayores60"]:
    g.add((FA[n], RDF.type, FA.Afectado))

# ===================================================== NORMAS
NORMAS = {
    "Ley21719": ("LeyChilena", "Ley 21.719 de protección de datos personales", date(2027, 10, 15), True,
                 "Tratamiento de alto riesgo"),
    "Ley21855": ("LeyChilena", "Ley 21.855 (posterga la Ley 21.719)", date(2026, 11, 23), True, None),
    "Ley20609": ("LeyChilena", "Ley 20.609 contra la discriminación", None, True, "Aplicable"),
    "Ley19496": ("LeyChilena", "Ley 19.496 de protección de los derechos de los consumidores", None, True, "Aplicable"),
    "Ley21521": ("LeyChilena", "Ley 21.521 Fintec (Finanzas Abiertas)", None, True, "Aplicable"),
    "AIAct": ("ReglamentoUE", "Reglamento (UE) 2024/1689 (AI Act)", date(2027, 12, 2), False, "Alto riesgo"),
    "DigitalOmnibus": ("ReglamentoUE", "Reglamento (UE) 2026/1744 (Digital Omnibus)", None, False, None),
    "NISTAIRMF": ("MarcoVoluntario", "NIST AI RMF 1.0 (NIST AI 100-1)", None, False, "Prioridad alta"),
    "ProyectoLeyIAChile": ("ProyectoDeLey", "Proyecto de ley de IA de Chile (boletines 16.821-19 y 15.869-19)", None, False,
                           "Alto riesgo, tentativo"),
}
for n, (t, l, vig, obliga, clas) in NORMAS.items():
    ind(n, t, l)
    if vig:
        val(n, "vigencia", vig.isoformat(), XSD.dateTime)
    val(n, "obligaHoy", str(obliga).lower(), XSD.boolean)
    val(n, "clasificacionFinScore", clas)
rel("Ley21855", "postergaA", "Ley21719")
rel("DigitalOmnibus", "postergaA", "AIAct")


def normas_en(texto):
    t = str(texto)
    res = []
    for clave, n in [("21.719", "Ley21719"), ("20.609", "Ley20609"), ("19.496", "Ley19496"), ("21.521", "Ley21521"),
                     ("NIST", "NISTAIRMF"), ("AI Act", "AIAct"), ("2024/1689", "AIAct")]:
        if clave in t and n not in res:
            res.append(n)
    return res


def principios_en(texto):
    t = str(texto).lower()
    res = []
    for clave, n in [("beneficencia", "Beneficencia"), ("no maleficencia", "NoMaleficencia"),
                     ("autonom", "Autonomia"), ("justicia", "Justicia"), ("explicabilidad", "Explicabilidad")]:
        if clave in t:
            res.append(n)
    return res


NIST_PREF = {"GOVERN": "GV", "MAP": "MP", "MEASURE": "MS", "MANAGE": "MG", "GV": "GV", "MP": "MP", "MS": "MS", "MG": "MG"}
NIST_FUN = {"GV": "GOVERN", "MP": "MAP", "MS": "MEASURE", "MG": "MANAGE"}


def nist_id(pref, num):
    p = NIST_PREF[pref]
    n = f"{p}_{num.replace('.', '_')}"
    if (FA[n], RDF.type, FA.SubcategoriaNIST) not in g:
        ind(n, "SubcategoriaNIST", f"{p} {num}")
        rel(n, "perteneceAFuncion", NIST_FUN[p])
    return n


def nist_en(texto):
    return [nist_id(p, n) for p, n in re.findall(r"\b(GOVERN|MAP|MEASURE|MANAGE|GV|MP|MS|MG)\s+(\d+\.\d+)", str(texto))]


def riesgos_en(texto):
    t = str(texto)
    res = set()
    for a, b in re.findall(r"R(\d\d)\s+a\s+R(\d\d)", t):
        res.update(range(int(a), int(b) + 1))
    res.update(int(x) for x in re.findall(r"R(\d\d)", t))
    if "Todos" in t or "todos" in t:
        res.update(range(1, 16))
    return [f"R{x:02d}" for x in sorted(res)]


# ===================================================== INVENTARIO DE DATOS
ws = wb_inv["Inventario de datos"]
CLASIF = {"Personal": "DatoPersonal", "Sensible": "DatoSensible", "Anonimizado o agregado": "DatoAnonimizado",
          "No personal": "DatoNoPersonal"}
DUENOS = {"Gerencia de Operaciones": "GerenciaOperaciones", "Gerencia de Riesgo de Crédito": "GerenciaRiesgoCredito",
          "Oficina de Gobernanza de Datos e IA": "OficinaGobernanza", "Gerencia de Producto Digital": "GerenciaProductoDigital",
          "Gerencia Comercial": "GerenciaComercial"}
REPRESENTA = {
    "D02": ["GrupoJovenes", "GrupoMayores60"], "D03": ["GrupoMujeres"], "D04": ["GrupoMigrantes"],
    "D05": ["GrupoComunasPerifericas", "GrupoMigrantes"], "D06": ["GrupoInformales", "GrupoMujeresIndependientes"],
    "D08": ["GrupoHistoricamenteRechazados"], "D09": ["GrupoInformales"], "D10": ["GrupoComunasPerifericas"],
    "D11": ["GrupoComunasPerifericas"], "D12": ["GrupoMayores60"], "D13": ["GrupoComunasPerifericas", "GrupoMigrantes"],
    "D14": ["GrupoTercerosContactos"], "D16": ["GrupoPueblosOriginarios"], "D18": ["GrupoComunasPerifericas"],
}


def fuentes_de(texto):
    t = str(texto).lower()
    res = []
    for clave, n in [("formulario", "FuenteFormularioApp"), ("verificación de identidad", "ProveedorVerificacionIdentidad"),
                     ("buró", "BuroCredito"), ("finanzas abiertas", "ProveedorFinanzasAbiertas"),
                     ("telcos", "ServiciosYTelcos"), ("sdk", "FuenteSDKApp"), ("core", "FuenteCoreCreditos"),
                     ("motor de scoring", "FuenteMotorScoring"), ("cálculo interno", "FuenteCalculoInterno"),
                     ("catálogo", "FuenteCatalogoProductos"), ("encuesta", "FuenteEncuestaApp")]:
        if clave in t:
            res.append(n)
    return res


for r in filas(ws, 2):
    did, nombre, clasif, base, uso, proxy, grupo_txt, desc, fuente, titular, dueno, ret = r[:12]
    if not re.fullmatch(r"D\d\d", str(did)):
        continue
    ind(did, CLASIF[clasif], f"{did} {nombre}")
    val(did, "identificador", did)
    val(did, "descripcion", desc)
    rel(did, "tieneBaseLicitud", BASES[base])
    rel(did, "tieneUso", USOS[uso])
    val(did, "posibleProxy", proxy)
    val(did, "titularDatos", titular)
    val(did, "retencion", ret)
    m = re.search(r"Home Credit:\s*(.+)$", str(fuente))
    if m:
        val(did, "equivalenteHomeCredit", m.group(1))
    for f in fuentes_de(fuente):
        rel(did, "provieneDe", f)
    if dueno in DUENOS:
        rel(did, "tieneResponsable", DUENOS[dueno])
    for grp in REPRESENTA.get(did, []):
        rel(did, "esProxyDe" if proxy == "Sí" else "puedeRepresentarA", grp)

# ===================================================== SISTEMA Y VERSIONES
ind("FinScore", "SistemaIA", "FinScore")
rel("FinAndes", "operaSistema", "FinScore")
rel("FinScore", "tieneResponsable", "GerenciaRiesgoCredito")
rel("FinScore", "clasificadoComo", "AltoRiesgoAIAct")
rel("FinScore", "clasificadoComo", "TratamientoAltoRiesgoLey21719")
sis = {str(r[0]): r[1] for r in filas(wb_inv["Sistema de IA"], 2)}
val("FinScore", "objetivo", sis.get("Objetivo del sistema"))
val("FinScore", "tecnica", sis.get("Tipo de modelo o técnica"))
val("FinScore", "nivelAutonomia", "Decide de forma automática: 100 % automático, en 2 minutos, sin revisión humana")
val("FinScore", "numeroVariables", 400, XSD.integer)
for v, est, tasa in [("FinScore_v2_3", "Producción", "0.380"), ("FinScore_v2_4", "En validación", "0.383")]:
    ind(v, "VersionModelo", v.replace("FinScore_v", "FinScore v").replace("_", ".", 1).replace("_", "."))
    rel("FinScore", "tieneVersion", v)
    val(v, "estadoVersion", est)
    val(v, "tasaAprobacion", tasa, XSD.decimal)
entradas = str(sis.get("Datos de entrada (IDs del inventario)", ""))
for parte, v in zip(entradas.split("·"), ["FinScore_v2_3", "FinScore_v2_4"]):
    for d in re.findall(r"D\d\d(?:\s*\(etiqueta\))?", parte):
        rel(v, "usaComoEtiqueta" if "etiqueta" in d else "usaComoEntrada", d[:3])

# ===================================================== RESULTADOS DE EQUIDAD
EQUIDAD = [  # grupo, referencia, v2.3 (tasa g, tasa ref, razón), v2.4 (...)
    ("Zona", "GrupoComunasPerifericas", "GrupoComunasCentrales", (0.250, 0.572, 0.44), (0.329, 0.463, 0.71)),
    ("Nacionalidad", "GrupoMigrantes", "GrupoChilenos", (0.198, 0.422, 0.47), (0.369, 0.386, 0.96)),
    ("Edad", "GrupoMayores60", "Grupo30a59", (0.194, 0.422, 0.46), (0.459, 0.398, 1.15)),
    ("Sexo", "GrupoMujeres", "GrupoHombres", (0.371, 0.391, 0.95), (0.356, 0.408, 0.87)),
]
for eje, grp, ref, v23, v24 in EQUIDAD:
    for v, (tg, tr, razon) in [("FinScore_v2_3", v23), ("FinScore_v2_4", v24)]:
        n = f"Equidad_{eje}_{v.split('_', 1)[1]}"
        ind(n, "ResultadoEquidad", f"Razón por {eje.lower()} · {v.replace('FinScore_v', 'v').replace('_', '.')}")
        rel(n, "midePara", grp)
        rel(n, "frenteA", ref)
        rel(n, "enVersion", v)
        val(n, "tasaGrupo", f"{tg:.3f}", XSD.decimal)
        val(n, "tasaReferencia", f"{tr:.3f}", XSD.decimal)
        val(n, "razonImpactoDispar", f"{razon:.2f}", XSD.decimal)
ws = wb_a2["Control_zona"]
cz = {str(r[0]): r for r in filas(ws, 2)}
for v, col in [("FinScore_v2_3", 1), ("FinScore_v2_4", 2)]:
    n = f"Equidad_ZonaNormalizada_{v.split('_', 1)[1]}"
    ind(n, "ResultadoEquidad", f"Razón territorial normalizada · {v.replace('FinScore_v', 'v').replace('_', '.')}")
    rel(n, "midePara", "GrupoComunasPerifericas")
    rel(n, "frenteA", "GrupoComunasCentrales")
    rel(n, "enVersion", v)
    val(n, "tasaGrupo", f"{cz['Tasa periférica normalizada'][col]:.3f}", XSD.decimal)
    val(n, "tasaReferencia", f"{cz['Tasa central normalizada'][col]:.3f}", XSD.decimal)
    val(n, "razonImpactoDispar", f"{cz['Razón territorial normalizada'][col]:.3f}", XSD.decimal)
    val(n, "descripcion", "Conciliación de 1.000 registros tras normalizar la etiqueta de zona (pestaña Control_zona).")

# ===================================================== PARTES INTERESADAS (mapa)
PI = {"Solicitantes migrantes": "GrupoMigrantes", "Trabajadores informales y mujeres independientes": "GrupoInformales",
      "Personas de 60 años o más": "GrupoMayores60", "Equipo de Data Science": "EquipoDataScience",
      "Directorio e inversionistas": "Directorio", "Agencia de Protección de Datos Personales": "AgenciaProteccionDatos",
      "Buró de crédito y proveedor de Finanzas Abiertas": "BuroCredito",
      "Gerencia de Riesgo de Crédito (Data Owner)": "GerenciaRiesgoCredito",
      "Analistas de crédito y atención al cliente": "OperacionCredito", "SERNAC y CMF": "SERNAC"}
MAPA = [  # influencia, interés, cuadrante, estrategia (Paso 2)
    ("Solicitantes migrantes", "Baja", "Alto", "Mantener informados",
     "Informar y dar voz: canal de reclamo, revisión humana y consulta a organizaciones de migrantes"),
    ("Trabajadores informales y mujeres independientes", "Baja", "Alto", "Mantener informados",
     "Informar y dar voz: explicaciones claras y encuesta de experiencia"),
    ("Personas de 60 años o más", "Baja", "Alto", "Mantener informados", "Informar y dar voz: canal asistido por teléfono"),
    ("Equipo de Data Science", "Alta", "Alto", "Gestionar de cerca", "Participa en el comité; metas de equidad en sus objetivos"),
    ("Directorio e inversionistas", "Alta", "Medio", "Mantener satisfechos", "Informe trimestral de riesgos de IA"),
    ("Agencia de Protección de Datos Personales", "Alta", "Medio", "Mantener satisfechos",
     "Cumplimiento documentado; EIPD disponible ante requerimiento"),
    ("Buró de crédito y proveedor de Finanzas Abiertas", "Media", "Bajo", "Monitorear",
     "Contratos con SLA de calidad y cláusulas de protección de datos"),
    ("Gerencia de Riesgo de Crédito (Data Owner)", "Alta", "Alto", "Gestionar de cerca",
     "Dueña del modelo y de los datos; integra el comité"),
]
for nombre, inf, inte, cuad, estr in MAPA:
    targets = [PI[nombre]]
    if nombre.startswith("Trabajadores"):
        targets.append("GrupoMujeresIndependientes")
    if nombre.startswith("Buró"):
        targets.append("ProveedorFinanzasAbiertas")
    for t in targets:
        val(t, "influencia", inf)
        val(t, "interes", inte)
        val(t, "cuadrante", cuad)
        val(t, "estrategiaRelacion", estr)
for t, txt in [("GrupoMigrantes", "Exclusión por falta de historial y por proxies de nacionalidad"),
               ("GrupoInformales", "Rechazos por ingresos no formales; trato desigual"),
               ("GrupoMayores60", "Castigo por velocidad de llenado o gama del teléfono"),
               ("EquipoDataScience", "Precisión, plazos de entrega, explicabilidad"),
               ("OperacionCredito", "Carga de trabajo; no saber explicar un rechazo"),
               ("Directorio", "Morosidad, rentabilidad, reputación"),
               ("AgenciaProteccionDatos", "Licitud, derechos ante decisiones automatizadas, brechas"),
               ("SERNAC", "Transparencia comercial, trato justo"), ("CMF", "Supervisión Fintec y Open Finance"),
               ("BuroCredito", "Uso autorizado, contrato, reputación"),
               ("GerenciaRiesgoCredito", "Calidad, linaje, acceso")]:
    val(t, "queLeImporta", txt)

# ===================================================== DILEMAS
DILEMAS = [
    ("Dilema1", "¿Se justifica usar la comuna y la geolocalización, que mejoran la predicción de mora, si actúan como proxy de nivel socioeconómico y nacionalidad?",
     ["Beneficencia", "Justicia"], ["GrupoMigrantes", "GrupoComunasPerifericas", "EquipoDataScience", "Directorio"],
     "Mantenerlas: gana la precisión del modelo y el directorio; pierden migrantes y comunas de bajos ingresos",
     "Eliminarlas: ganan los grupos afectados; se pierde algo de precisión",
     "Eliminar la geolocalización y reemplazar la comuna por zonas amplias, siempre que la razón de impacto dispar sea al menos 0,80",
     ["R01", "R06"]),
    ("Dilema2", "¿Se justifica recolectar sexo, nacionalidad y pertenencia a pueblo originario para auditar la equidad si eso aumenta la exposición de datos personales y sensibles?",
     ["Justicia", "NoMaleficencia", "Autonomia"], ["GrupoSolicitantes", "DPO", "AgenciaProteccionDatos"],
     "No recolectarlos: gana la privacidad; pierde la capacidad de detectar discriminación",
     "Recolectarlos de forma voluntaria y aislada: gana la detección de sesgos; aumenta el riesgo de brecha",
     "Recolectarlos solo con consentimiento expreso, en un entorno separado y únicamente para auditoría",
     ["R07", "R14"]),
    ("Dilema3", "¿Se justifica mantener la decisión 100 % automática y en 2 minutos si eso impide explicar y revisar los rechazos?",
     ["Beneficencia", "Explicabilidad", "Autonomia"], ["GrupoSolicitantes", "OperacionCredito", "Directorio"],
     "Mantener la automatización total: gana la rapidez y el costo; pierden los rechazados sin explicación",
     "Revisión humana de rechazos: gana la persona afectada; aumentan el costo y el tiempo",
     "Automatizar las aprobaciones; en los rechazos, entregar motivos y revisión humana a solicitud",
     ["R03", "R04"]),
]
for n, preg, prins, partes, a, b, post, riesgos in DILEMAS:
    ind(n, "Dilema", f"Dilema {n[-1]}")
    val(n, "pregunta", preg)
    val(n, "opcionA", a)
    val(n, "opcionB", b)
    val(n, "postura", post)
    for p in prins:
        rel(n, "tensionaPrincipio", p)
    for p in partes:
        rel(n, "involucraA", p)
    for r in riesgos:
        rel(n, "generaRiesgo", r)

# ===================================================== POLÍTICAS
for r in filas(wb_a2["Politicas_A2"], 2):
    nombre, riesgos, control, indic, umb, evid, resp, frec, auto = r[:9]
    pid = str(nombre)[:3]
    ind(pid, "Politica", str(nombre))
    val(pid, "descripcion", control)
    val(pid, "indicador", indic)
    val(pid, "umbral", umb)
    val(pid, "evidencia", evid)
    val(pid, "responsableTexto", resp)
    val(pid, "frecuencia", frec)
    val(pid, "automatizacion", auto)
    for rr in riesgos_en(riesgos):
        rel(pid, "cubreRiesgo", rr)
rel("P01", "tieneResponsable", "ComiteIA")
rel("P02", "tieneResponsable", "GerenciaRiesgoCredito")
rel("P03", "tieneResponsable", "GerenciaRiesgoCredito")

# ===================================================== RIESGOS Y CONTROLES
RESP = {"Data scientist líder": "DataScientistLider", "Gerencia de Riesgo de Crédito": "GerenciaRiesgoCredito",
        "Jefatura de Análisis de Crédito": "JefaturaAnalisisCredito", "Delegado de protección de datos": "DPO",
        "Data steward de riesgo": "DataStewardRiesgo", "Gerente de seguridad de la información (CISO)": "CISO",
        "Data custodian (Ingeniería de Datos)": "IngenieriaDatos",
        "Data owner (Gerencia de Riesgo de Crédito)": "GerenciaRiesgoCredito",
        "Gerencia de Experiencia de Cliente": "GerenciaExperienciaCliente"}
AFECTA = {"R01": ["GrupoComunasPerifericas"], "R02": ["GrupoMigrantes"], "R03": ["GrupoSolicitantes"],
          "R04": ["GrupoSolicitantes"], "R05": ["GrupoSolicitantes", "GrupoTercerosContactos"],
          "R06": ["GrupoMayores60"], "R07": ["GrupoSolicitantes"], "R08": ["GrupoSolicitantes"],
          "R09": ["GrupoHistoricamenteRechazados"], "R10": ["GrupoSolicitantes"], "R11": ["GrupoSolicitantes"],
          "R12": ["GrupoSolicitantes"], "R13": ["GrupoComunasPerifericas", "GrupoInformales"],
          "R14": ["GrupoSolicitantes"], "R15": ["GrupoMayores60", "GrupoSinTelefonoInteligente"]}
DATOS_RIESGO = {"R01": ["D11", "D13", "D05"], "R02": ["D07"], "R03": ["D17"], "R05": ["D14"], "R06": ["D12", "D11", "D02"],
                "R07": ["D09"], "R09": ["D08"], "R10": ["D09"], "R11": ["D07"], "R14": ["D09", "D10", "D13"]}
for r in filas(wb_rie["Plantilla"], 4):
    rid = str(r[0])
    if not re.fullmatch(r"R\d\d", rid):
        continue
    titulo, causa, evento, cons, afect, princ, norma, p, i = r[1:10]
    control, tipo, resp, vinculo = r[12:16]
    ind(rid, "Riesgo", f"{rid} {titulo}")
    val(rid, "identificador", rid)
    val(rid, "causa", causa)
    val(rid, "evento", evento)
    val(rid, "consecuencia", cons)
    val(rid, "afectadosTexto", afect)
    val(rid, "redaccionCompleta", f"Debido a {causa}, podría ocurrir que {evento}, lo que provocaría {cons} a {afect}.")
    val(rid, "probabilidad", int(p), XSD.integer)
    val(rid, "impacto", int(i), XSD.integer)
    val(rid, "nivelRiesgo", int(p) * int(i), XSD.integer)
    for pr in principios_en(princ):
        rel(rid, "tensionaPrincipio", pr)
    for nm in normas_en(norma):
        rel(rid, "vulneraNorma", nm)
    for grp in AFECTA.get(rid, []):
        rel(rid, "afectaA", grp)
    for d in DATOS_RIESGO.get(rid, []):
        rel(rid, "usaDato", d)
    cid = f"C_{rid}"
    ind(cid, "ControlPreventivo" if tipo == "Preventivo" else "ControlDetectivo", f"Control de {rid}")
    val(cid, "descripcion", control)
    val(cid, "responsableTexto", resp)
    if resp in RESP:
        rel(cid, "tieneResponsable", RESP[resp])
    rel(rid, "mitigadoPor", cid)
    rel(cid, "mitiga", rid)
    for d in re.findall(r"Dilema (\d)", str(vinculo)):
        rel(rid, "surgeDeDilema", f"Dilema{d}")
    for s in nist_en(vinculo):
        rel(rid, "seAbordaEn", s)
    for pol in re.findall(r"Política P(\d)", str(vinculo)):
        rel(rid, "cubiertoPorPolitica", f"P0{pol}")
EVID = {"R01": "Informe de equidad", "R02": "Razón por nacionalidad ≥ 0,80", "R03": "Registro de motivos",
        "R04": "Registro de revisiones", "R05": "Certificado de borrado", "R06": "Razón por edad ≥ 0,80",
        "R07": "Registro de accesos", "R08": "Revisión trimestral", "R09": "Informe anual", "R10": "Registro de tratamiento",
        "R13": "Reporte de excepciones", "R14": "Registro de consentimientos"}
for rid, e in EVID.items():
    val(f"C_{rid}", "evidencia", e)

# ===================================================== PERFIL NIST
for r in filas(wb_a2["Perfil_NIST"], 4):
    fun, sub = r[0], r[1]
    if fun not in NIST_FUN.values():
        continue
    pref, num = str(sub).split()
    n = nist_id(pref, num)
    val(n, "resultadoEsperado", r[2])
    for rr in riesgos_en(r[3]):
        rel(n, "abordaRiesgo", rr)
    val(n, "accion", r[4])
    val(n, "evidencia", r[5])
    val(n, "responsableTexto", r[6])
    val(n, "metricaUmbral", r[7])
    val(n, "valorActual", r[8])
    val(n, "estadoActual", r[9])
    val(n, "estadoObjetivo", r[10])
    if isinstance(r[11], (datetime, date)):
        val(n, "fechaObjetivo", r[11].date().isoformat() if isinstance(r[11], datetime) else r[11].isoformat(), XSD.dateTime)
    val(n, "brecha", r[12])

# ===================================================== OBLIGACIONES AI ACT
for k, r in enumerate(filas(wb_a2["Obligaciones_Brechas"], 4), 1):
    if not str(r[0]).strip() or str(r[0]).startswith("Obligaciones con") or r[2] is None:
        continue
    n = f"Obligacion{k:02d}"
    ind(n, "ObligacionRegulatoria", str(r[0]))
    rel(n, "derivaDe", "AIAct")
    val(n, "situacionActual", r[1])
    val(n, "brecha", r[2])
    for rr in riesgos_en(r[3]):
        rel(n, "relacionadaConRiesgo", rr)
    for s in nist_en(r[4]):
        rel(n, "respondidaPor", s)

# ===================================================== CALENDARIO
for k, r in enumerate(filas(wb_a2["Calendario"], 4), 1):
    if not isinstance(r[0], (datetime, date)):
        continue
    n = f"Hito{k:02d}"
    ind(n, "HitoRegulatorio", str(r[1]))
    val(n, "fecha", r[0].date().isoformat(), XSD.dateTime)
    val(n, "efecto", r[2])
    t = str(r[1])
    for clave, nm in [("AI Act", "AIAct"), ("21.855", "Ley21855"), ("21.719", "Ley21719"), ("ley de IA", "ProyectoLeyIAChile")]:
        if clave in t:
            rel(n, "serefiereA", nm)

# ===================================================== RACI
COLS = ["ComiteIA", "GerenciaRiesgoCredito", "OficinaGobernanza", "DataStewardRiesgo", "IngenieriaDatos",
        "EquipoDataScience", "ValidadorIndependiente", "DPO", "OperacionCredito"]
PROP = {"A": "rindeCuentas", "R": "ejecuta", "C": "seConsultaA", "I": "seInformaA"}
for k, r in enumerate(filas(wb_a2["RACI_A2"], 2), 1):
    n = f"Decision{k}"
    ind(n, "DecisionCritica", str(r[0]))
    for actor, codigo in zip(COLS, r[1:10]):
        for c in str(codigo).split("/"):
            if c.strip() in PROP:
                rel(n, PROP[c.strip()], actor)
    val(n, "evidencia", r[10])

# todos los agentes nombrados son distintos (permite verificar "un solo A" por decisión)
distintos = BNode()
g.add((distintos, RDF.type, OWL.AllDifferent))
lista = BNode()
Collection(g, lista, [FA[n] for n in ACTORES])
g.add((distintos, OWL.distinctMembers, lista))

# ===================================================== SOLICITANTES SINTÉTICOS
ws = wb_a2["Datos_Sinteticos"]
cab = [c.value for c in ws[1]]
regs = [dict(zip(cab, r), _fila=k) for k, r in enumerate(ws.iter_rows(min_row=2, values_only=True), 2) if r[0]]
if not TODOS:  # muestra estratificada y determinista
    elegidos, vistos = [], set()
    for rg in regs:
        clave = (rg["Grupo_zona_normalizado"], rg["Nacionalidad"] == "Chilena", rg["Tramo_edad"], rg["Impago_12m"])
        if clave not in vistos:
            vistos.add(clave)
            elegidos.append(rg)
        if len(elegidos) >= 24:
            break
    regs = elegidos
for rg in regs:
    sid = str(rg["ID"]).replace("-", "_")
    if (FA[sid], RDF.type, FA.Solicitante) in g:  # ID duplicado: IRI propio por fila
        sid = f"{sid}_fila{rg['_fila']}"
        ind(sid, "Solicitante", f"{rg['ID']} (duplicado, fila {rg['_fila']})")
        g.add((FA[sid], RDFS.comment, lit("Error de unicidad: comparte ID con otro registro.")))
    else:
        ind(sid, "Solicitante", str(rg["ID"]))
    val(sid, "idOriginal", rg["ID"])
    val(sid, "filaOrigen", rg["_fila"], XSD.integer)
    for col, prop, dt in [("Comuna", "comuna", None), ("Grupo_zona_normalizado", "grupoZona", None),
                          ("Nacionalidad", "nacionalidad", None), ("Sexo", "sexo", None), ("Edad", "edad", XSD.integer),
                          ("Tipo_ingreso", "tipoIngreso", None), ("Ingreso_mensual_CLP", "ingresoMensualCLP", XSD.integer),
                          ("Meses_historial_buro", "mesesHistorialBuro", XSD.integer),
                          ("Pct_servicios_al_dia", "pctServiciosAlDia", XSD.decimal), ("Gama_telefono", "gamaTelefono", None),
                          ("Estabilidad_geo", "estabilidadGeo", XSD.decimal), ("Tiempo_llenado_min", "tiempoLlenadoMin", XSD.decimal),
                          ("Monto_UF", "montoUF", XSD.decimal)]:
        v = rg[col]
        if v is None:
            continue
        if dt == XSD.integer:
            v = int(v)
        val(sid, prop, v, dt) if dt else g.add((FA[sid], FA[prop], Literal(str(v).strip())))
    if rg["Impago_12m"] is not None:
        val(sid, "impago12m", "true" if int(rg["Impago_12m"]) == 1 else "false", XSD.boolean)
    if rg["Nacionalidad"] != "Chilena":
        rel(sid, "perteneceAGrupo", "GrupoMigrantes")
    if rg["Tipo_ingreso"] == "Informal":
        rel(sid, "perteneceAGrupo", "GrupoInformales")
    if rg["Sexo"] == "F" and rg["Tipo_ingreso"] == "Independiente":
        rel(sid, "perteneceAGrupo", "GrupoMujeresIndependientes")
    for v, pc, dc in [("v2_3", "Puntaje_v23", "Decision_v23"), ("v2_4", "Puntaje_v24", "Decision_v24")]:
        if rg[dc] in (None, ""):
            continue
        en = f"Ev_{sid}_{v}"
        ind(en, "Evaluacion", f"Evaluación {rg['ID']} · {v.replace('_', '.')}")
        rel(en, "evaluaA", sid)
        rel(sid, "tieneEvaluacion", en)
        rel(en, "realizadaPor", f"FinScore_{v}")
        val(en, "puntaje", int(rg[pc]), XSD.integer)
        g.add((FA[en], FA.decision, Literal(str(rg[dc]).strip())))

g.serialize(SALIDA, format="xml")
print(f"{SALIDA}: {len(g)} tripletas, {len(regs)} solicitantes")
