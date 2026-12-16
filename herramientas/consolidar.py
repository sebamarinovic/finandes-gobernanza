"""FinAndes 2.0 · ejecutar desde la raíz del repositorio."""
from pathlib import Path
import subprocess,sys,tempfile,json,openpyxl
from rdflib import Graph,Namespace,URIRef,Literal,BNode,RDF,RDFS,OWL,XSD
from rdflib.collection import Collection
from decimal import Decimal
root=Path(__file__).resolve().parents[1]
out=root/'entrega-3'/'v2'
out.mkdir(exist_ok=True)
excel=next((root/'entrega-2').glob('CDD*.xlsx'))
A=root/'entrega-1'
with tempfile.TemporaryDirectory() as t:
 base=Path(t)/'base.owl'
 subprocess.run([sys.executable,str(root/'herramientas/base_luis.py'),str(next(A.glob('*Inventario.xlsx'))),str(next(A.glob('*Riesgos.xlsx'))),str(excel),str(base),'--todos'],check=True)
 src=Graph().parse(base)
iri='https://sebamarinovic.github.io/finandes-gobernanza/ontology/finandes'
N=Namespace(iri+'#')
g=Graph()
g.bind('fa',N)
T=RDF.type
def conv(z):
 return URIRef(str(z).replace('http://example.org/finandes/ontologia',iri)) if isinstance(z,URIRef) else z
for s,p,o in src:g.add((conv(s),conv(p),conv(o)))
v1=Graph().parse(next(out.parent.glob('*v1_ontologia.ttl')))
for s,p,o in v1:
 if s==URIRef(iri) or s in (N.nivelRiesgo,N.tieneResponsable,N.provieneDe,N.impacto,N.probabilidad,N.identificador) or p in [RDFS.label,RDFS.comment] and (s,p,None) in g:continue
 g.add((s,p,o))
def add(s,p,o):g.add((N[s],N[p],N[o]))
def tag(s,k,label):
 g.add((N[s],T,k));g.add((N[s],RDFS.label,Literal(label,lang='es')))
def ind(s,k,label):tag(s,OWL.NamedIndividual,label);addtype(s,k)
def addtype(s,k):g.add((N[s],T,N[k]))
def prop(s,d,r,label):
 tag(s,OWL.ObjectProperty,label);g.add((N[s],RDFS.domain,N[d]));g.add((N[s],RDFS.range,N[r]))
def union(names):
 if ' ' not in names:return N[names]
 b=BNode();l=BNode();g.add((b,T,OWL.Class));g.add((b,OWL.unionOf,l));Collection(g,l,[N[x] for x in names.split()]);return b
for p,n in dict(tieneResponsable='Dato Control Politica SistemaIA Decision',tensionaPrincipio='Riesgo Dilema',evidencia='Control Politica DecisionCritica SubcategoriaNIST',responsableTexto='Control Politica SubcategoriaNIST',brecha='SubcategoriaNIST ObligacionRegulatoria',vigencia='Norma').items():g.add((N[p],RDFS.domain,union(n)))
for p in ['identificador','descripcion']:g.add((N[p],RDFS.domain,OWL.Thing))
g.add((N.tieneResponsable,RDFS.range,N.Agente))
tag('CategoriaInventario',OWL.Class,'Categoría del inventario')
g.add((N.tieneClasificacion,RDFS.range,N.CategoriaInventario))
for a,b in [('FuenteDeDatos','Fuente'),('ResultadoEquidad','Medicion'),('Evaluacion','ResultadoVersion'),('DecisionCritica','Decision'),('RolDAMA','Rol')]:g.add((N[a],RDFS.subClassOf,N[b]))
for a,b in [('mitiga','mitigaRiesgo'),('usaComoEntrada','utilizaDato'),('enVersion','evaluaVersion')]:g.add((N[a],RDFS.subPropertyOf,N[b]))
prop('presentadaPor','Solicitud','Solicitante','presentada por')
prop('requiereSoporte','DecisionCritica','Evidencia','requiere soporte documental')
prop('seSustentaEn','Medicion','Evidencia','se sustenta en')
prop('ejercidoPor','Acceso','Agente','acceso ejercido por')
prop('conFinalidad','Acceso','Finalidad','finalidad del acceso')
prop('permiteUso','Dato','Finalidad','finalidad prevista del dato')
prop('requiereRevisionDe','Solicitud','VersionModelo','decisión ausente que requiere revisión')
g.add((N.requiereSoporte,RDFS.subPropertyOf,N.requiereEvidencia))
g.add((N.rindeCuentas,RDFS.subPropertyOf,N.tieneResponsable))
for p in ['P01','P02','P03']:add('FinScore','aplicaPolitica',p)
for r,c in list(g.subject_objects(N.mitigadoPor)):
 for pol in g.objects(r,N.cubiertoPorPolitica):g.add((pol,N.estableceControl,c))
for d in list(g.subjects(T,N.DecisionCritica)):
 for e in g.objects(d,N.evidencia):
  i='Requisito_'+d.split('#')[-1];ind(i,'Evidencia','Soporte requerido · '+str(e));g.add((d,N.requiereSoporte,N[i]))
ind('LoteA2','Lote','Datos sintéticos del Avance 2')
ind('ZonaCentral','Zona','Central');ind('ZonaPeriferica','Zona','Periférica')
ind('ParidadZona','Indicador','Razón de aprobación periférica / central')
ind('ControlZonaA2','InformeEquidad','Avance 2 · Control_zona')
g.add((N.ParidadZona,N.umbralMinimo,Literal(Decimal('0.80'))))
g.add((N.ParidadZona,N.unidadMedida,Literal('razón')))
rows=list(openpyxl.load_workbook(excel,read_only=True,data_only=True)['Datos_Sinteticos'].values)
records=[];select=set();seen=set()
for i,row in enumerate(rows[1:],2):
 key=(row[20],row[3]=='Chilena',row[6],row[15])
 if key not in seen or row[2]!=row[20] or not row[17] or not row[19]:select.add(i)
 seen.add(key)
for s in list(g.subjects(T,N.Solicitante)):
 i=int(g.value(s,N.filaOrigen));row=rows[i-1];q='Solicitud_'+str(i)
 assert row[0]==str(g.value(s,N.idOriginal)) and row[20]==str(g.value(s,N.grupoZona))
 ind(q,'Solicitud',row[0]+' · fila '+str(i));add(q,'perteneceALote','LoteA2');add(q,'tieneZona','ZonaCentral' if row[20]=='Central' else 'ZonaPeriferica')
 g.add((N[q],N.presentadaPor,s));g.add((N[q],N.zonaOriginal,Literal(row[2])))
 for e in g.objects(s,N.tieneEvaluacion):g.add((N[q],N.tieneResultado,e))
 for v,j in [('v2_3',17),('v2_4',19)]:
  if not row[j]:add(q,'requiereRevisionDe','FinScore_'+v)
 if i not in select:records.extend([s,N[q],*g.objects(s,N.tieneEvaluacion)])
for v,j in [('v2_3',17),('v2_4',19)]:
 m='Equidad_ZonaNormalizada_'+v;version='FinScore_'+v
 add(m,'mideIndicador','ParidadZona');add(m,'seSustentaEn','ControlZonaA2');add(version,'tieneMedicion',m);add(m,'evaluaVersion',version)
 x=g.value(N[m],N.razonImpactoDispar)
 def rate(z):
  a=[r for r in rows[1:] if r[20]==z];return sum(r[j]=='Aprobado' for r in a)/len(a)
 assert abs(float(x)-rate('Periférica')/rate('Central'))<.00051
 g.add((N[m],N.valorMedido,x));g.add((N[m],N.estadoCumplimiento,Literal('Bajo mínimo' if float(x)<.80 else 'Alcanza mínimo')))
 g.add((N[version],N.numeroVersion,Literal(v.replace('_','.'))))
def export(name):
 u=URIRef(iri);g.set((u,OWL.versionIRI,URIRef(iri+'/2.0/'+name)));g.set((u,OWL.versionInfo,Literal('2.0 · '+name)))
 g.set((u,RDFS.comment,Literal('FinAndes · Grupo 4. Datos sintéticos. Los indicadores agregados corresponden al lote completo, incluso en la muestra. Las evidencias requeridas no acreditan una actuación.',lang='es')))
 for k in [OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty]:
  for z in g.subjects(T,k):
   if isinstance(z,URIRef):
    assert any(l.language=='es' for l in g.objects(z,RDFS.label)),z
    if k!=OWL.Class:assert g.value(z,RDFS.domain) and g.value(z,RDFS.range),z
 print(name,len(g),len(set(g.subjects(T,N.Solicitante))),flush=True)
 g.serialize(out/('FinAndes_v2_'+name+'.ttl'),format='turtle')
export('completa')
for r in records:g.remove((r,None,None));g.remove((None,None,r))
export('aula')

