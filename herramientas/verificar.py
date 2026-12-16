from pathlib import Path
from rdflib import *
from pyshacl import validate
from rdflib.namespace import SH
import json
out=Path(__file__).resolve().parents[1]/'entrega-3/v2'
ns='https://sebamarinovic.github.io/finandes-gobernanza/ontology/finandes#'
n=Namespace(ns)
def show(x):return str(x).replace(ns,'')
queries=[
('P02','¿Qué registros cambian al normalizar la zona?', 'SELECT ?id ?original ?zona WHERE { ?q fa:zonaOriginal ?original ; fa:presentadaPor ?s . ?s fa:idOriginal ?id ; fa:grupoZona ?zona . FILTER(STR(?original)!=STR(?zona)) } ORDER BY ?id'),
('P01 · R01','¿Qué versiones quedan bajo el mínimo territorial?', 'SELECT ?version ?razon ?minimo WHERE { ?m fa:mideIndicador ?i ; fa:valorMedido ?razon ; fa:evaluaVersion ?version . ?i fa:umbralMinimo ?minimo . FILTER(?razon < ?minimo) } ORDER BY ?version'),
('P01','¿Quién responde por el paso a producción y qué respaldo se exige?', 'SELECT ?responsable ?ejecutor ?soporte WHERE { fa:Decision5 fa:rindeCuentas ?responsable ; fa:ejecuta ?ejecutor ; fa:evidencia ?soporte }'),
('P01 · R03','¿Quién ejecuta la revisión humana y quién rinde cuentas?', 'SELECT ?ejecutor ?responsable ?evidencia WHERE { fa:Decision7 fa:ejecuta ?ejecutor ; fa:rindeCuentas ?responsable ; fa:evidencia ?evidencia }'),
('P02','¿Qué solicitudes no tienen decisión registrada para una versión?', 'SELECT ?id ?version WHERE { ?q fa:presentadaPor ?s ; fa:requiereRevisionDe ?version . ?s fa:idOriginal ?id . FILTER NOT EXISTS { ?s fa:tieneEvaluacion ?e . ?e fa:realizadaPor ?version ; fa:decision ?d } } ORDER BY ?id'),
('P02','¿Qué identificadores se repiten en el lote?', 'SELECT ?id (COUNT(?s) AS ?filas) WHERE { ?s fa:idOriginal ?id } GROUP BY ?id HAVING(COUNT(?s)>1) ORDER BY ?id'),
('P01 · R01','¿Qué riesgos críticos requieren control y qué evidencia se pide?', 'SELECT ?riesgo ?nivel ?control ?evidencia WHERE { ?riesgo fa:nivelRiesgo ?nivel ; fa:mitigadoPor ?control . OPTIONAL { ?control fa:evidencia ?evidencia } FILTER(?nivel>=15) } ORDER BY DESC(?nivel) ?riesgo'),
('P03','¿Qué fuentes y bases de licitud figuran para los datos de entrada?', 'SELECT DISTINCT ?dato ?fuente ?base WHERE { ?v fa:usaComoEntrada ?dato . OPTIONAL { ?dato fa:provieneDe ?fuente } OPTIONAL { ?dato fa:tieneBaseLicitud ?base } } ORDER BY ?dato'),
('P01 · R01','¿Qué entradas podrían representar indirectamente a un grupo?', 'SELECT ?version ?dato ?grupo WHERE { ?version fa:usaComoEntrada ?dato . ?dato fa:esProxyDe ?grupo } ORDER BY ?version ?dato ?grupo'),
('P03','¿Quién autoriza el tratamiento y los accesos para auditoría?', 'SELECT ?responsable ?ejecutor ?soporte WHERE { fa:Decision3 fa:rindeCuentas ?responsable ; fa:ejecuta ?ejecutor ; fa:evidencia ?soporte }')]
def read(name):
 g=Graph().parse(out/('FinAndes_v2_'+name+'.ttl'))
 counts=[len({s for s in g.subjects(RDF.type,c) if str(s).startswith(ns)}) for c in [OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty,OWL.NamedIndividual,n.Solicitante,n.Evaluacion]]
 print(name,counts,len(g),flush=True)
 return g,counts
a,ca=read('aula')
g,c=read('completa')
assert c[-2:]==[1000,1998]
assert sorted((s,v) for s in g.subjects(RDF.type,n.Solicitante) for v in g.subjects(RDF.type,n.VersionModelo) if not any((e,n.realizadaPor,v) in g and g.value(e,n.decision) for e in g.objects(s,n.tieneEvaluacion)))==sorted((g.value(q,n.presentadaPor),v) for q,v in g.subject_objects(n.requiereRevisionDe))
data=dict(counts=c,aula=ca,questions=[],issues=[],edges=[],stats=[])
for j,(pol,title,q) in enumerate(queries,1):
 q='PREFIX fa: <'+ns+'>\n'+q
 res=g.query(q);rows=[[show(x) if x!=None else 'Sin registro' for x in row] for row in res]
 print(j,len(rows),rows[:1],flush=True)
 data['questions'].append([pol,title,q,list(map(str,res.vars)),rows])
for p in sorted(g.subjects(RDF.type,OWL.ObjectProperty)):
 d,r=g.value(p,RDFS.domain),g.value(p,RDFS.range)
 def label(t):return show(t) if isinstance(t,URIRef) else ' / '.join(map(show,g.items(g.value(t,OWL.unionOf))))
 data['edges'].append([label(d),show(p),label(r)])
for v in sorted(g.subjects(RDF.type,n.VersionModelo)):
 z=[]
 for zone in ['Periférica','Central']:
  ss=[s for s in g.subjects(RDF.type,n.Solicitante) if str(g.value(s,n.grupoZona))==zone]
  good=[s for s in ss if g.value(s,n.impago12m).toPython()==False]
  def ok(ls):return sum(str(g.value(e,n.decision))=='Aprobado' for s in ls for e in g.objects(s,n.tieneEvaluacion) if (e,n.realizadaPor,v) in g)
  z.append([len(ss),ok(ss),len(good),ok(good)])
 data['stats'].append(z)
print(data['stats'],flush=True)
conforms,rep,_=validate(g,shacl_graph=Graph().parse(out/'controles.ttl'),inference='none',inplace=False)
for i in rep.subjects(RDF.type,SH.ValidationResult):
 s=rep.value(i,SH.focusNode);p=rep.value(i,SH.resultPath)
 data['issues'].append([show(s),show(p),str(rep.value(i,SH.resultMessage))])
data['issues'].sort()
print(data['issues'][:7],len(data['issues']),flush=True)
(out/'resultados.js').write_text('const FA='+json.dumps(data,ensure_ascii=False,indent=1)+';\n',encoding='utf8')
