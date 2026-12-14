"""Extrae las tablas del Grupo 4. Requiere python-docx y openpyxl. No escribe sobre las fuentes."""
from pathlib import Path
import json, sys, base64, hashlib, re
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from collections import Counter
from docx import Document
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
FILES = [
 ('Informe y diagnóstico','entrega-1/CDD9018_A1_Grupo4_Informe.docx'),
 ('Inventario y base sintética','entrega-1/CDD9018_A1_Grupo4_Inventario.xlsx'),
 ('Partes interesadas','entrega-1/CDD9018_A1_Grupo4_MapaPartesInteresadas.docx'),
 ('Matriz de riesgos','entrega-1/CDD9018_A1_Grupo4_Riesgos.xlsx'),
 ('Gobernanza y cumplimiento','entrega-2/CDD9018_A2_Grupo4_FinAndes.docx'),
 ('Perfil NIST, datos y controles','entrega-2/CDD9018_A2_Grupo4_FinAndes.xlsx')]
def extract(n):
    f = ROOT / FILES[n][1]
    if f.suffix == '.docx':
        doc = Document(f)
        return ([p.text.strip() for p in doc.paragraphs if p.text.strip()],
                [[[c.text.strip() for c in row.cells] for row in t.rows] for t in doc.tables])
    book=load_workbook(f, read_only=True, data_only=False)
    tabs = {s.title:[list(row) for row in s.values] for s in book.worksheets}
    book.close()
    return tabs

def verify_snapshot(path):
    """Comprueba los resultados guardados sin volver a escribir el libro."""
    count=0
    with ZipFile(path) as z:
        for name in z.namelist():
            if not re.fullmatch(r'xl/worksheets/sheet[0-9]+\.xml',name):
                continue
            for c in ET.fromstring(z.read(name)).iterfind('.//{*}c'):
                if c.find('{*}f') is None:
                    continue
                if not c.findtext('{*}v') or c.get('t')=='e':
                    raise ValueError(f'{name} {c.get("r")}: revisar el resultado antes de publicar')
                count+=1
    if not count:
        raise ValueError('El libro de A2 debe conservar sus fórmulas')
    return count

def compile_data():
    (t1,a1), inv, (_, mapa), riesgos, (t2,a2), a = [extract(n) for n in range(6)]
    rows=a['Datos_Sinteticos'][1:]
    before=inv['Solicitantes_Sintetico'][4:]
    assert len(rows)==len(before)==1000
    assert all(x[:20]==y[:20] for x,y in zip(rows,before)), 'Verificar cambios entre A1 y A2'
    dec={'Aprobado':1,'Rechazado':0,None:None}
    # La fila conserva el emparejamiento real de las versiones, incluso con ID duplicado.
    data=[[x[2],x[3],x[4],x[6],x[15],dec[x[17]],dec[x[19]],x[1],x[11]] for x in rows]
    print('Cambios por fila',Counter(tuple(x[5:7]) for x in data))
    profile=a['Perfil_NIST'][4:16]
    for r in profile:
        if str(r[8]).startswith('='):
            r[8]='Ver cálculo reproducible en Equidad.'
        r[11]=str(r[11])[:10]
        del r[12:]
    def explicit(value):
        # GV 2.1 indica además un alcance transversal, que se comunica por separado.
        value=value.replace('R01 a R06',', '.join('R%02d'%n for n in range(1,7)))
        import re
        return re.findall(r'R\d\d',value)
    for r in profile:r.append(explicit(r[3]))
    risk=[]
    for r in riesgos['Plantilla'][4:19]:
        score=r[8]*r[9]
        r[10]=score
        r[11]=next(b for a,b,_ in reversed(riesgos['Escalas'][17:21]) if a<=score)
        risk.append(r[:16])
    print('Riesgos',Counter(x[11] for x in risk))
    assert len(risk)==15 and len(profile)==12
    assert all(sum('A' in z for z in r[1:-1])==1 for r in a['RACI_A2'][1:])
    return dict(files=FILES,rows=data,risks=risk,profile=profile,roles=a['Roles_DAMA'][1:],
        policies=a['Politicas_A2'][1:],raci=a['RACI_A2'],feedback=a['Retroalimentacion_A2'][1:],
        log=a['Bitacora_A2'][1:],people=mapa[1][1:],power=mapa[2][1:],ethics=mapa[3][1:],
        dilemmas=a1[4][1:],inventory=inv['Inventario de datos'][1:20],errors=inv['Errores_Inyectados'][3:23],
        catalog=[r[:3]+[r[4]] for r in a['Clasificacion'][15:19]],
        objections=[[r[0],r[2]] for r in a['Clasificacion'][33:38]],
        obligations=a['Obligaciones_Brechas'][4:13],case=a1[0][1:10],roles1=a1[8][1:],
        log1=a1[9][1:],ai1=a1[10][1:],credit=t2[2],assistance=t2[50],bibliography=t2[52:],
        rules=[a['Checkin_Measure'][2][k] for k in (2,4,7)])
def js(value):
    return json.dumps(value,ensure_ascii=False,separators=(',',':'),default=str).replace('</','<\\/')
def build():
    data=compile_data()
    static=ROOT/'assets'
    data['revisions']=[hashlib.sha256((ROOT/f).read_bytes()).hexdigest()[:12] for _,f in FILES]
    data['savedResults']=verify_snapshot(ROOT/FILES[5][1])
    src='const FA = '+js(data)+';\n'
    (static/'datos.js').write_bytes(src.encode('utf8'))
    page=(ROOT/'index.html').read_text(encoding='utf8')
    for item in ('datos.js','panel.js','estilos.css'):
        asset='assets/'+item
        version=hashlib.sha256((ROOT/asset).read_bytes().replace(b'\\r\\n',b'\\n')).hexdigest()[:12]
        page=re.sub(re.escape(asset)+r'(?:\?v=[a-f0-9]+)?',asset+'?v='+version,page)
    (ROOT/'index.html').write_bytes(page.encode('utf8'))
    if '--portable' in sys.argv:
        target=ROOT.parent/'FinAndes_Panel_Grupo4_A2.html'
        encoded={path:base64.b64encode((ROOT/path).read_bytes()).decode() for _,path in FILES}
        page=re.sub(r'\?v=[0-9a-f]{12}', '', page)
        page=page.replace('<link rel="stylesheet" href="assets/estilos.css">','<style>'+(static/'estilos.css').read_text(encoding='utf8')+'</style>')
        page=page.replace('<script src="assets/datos.js"></script>','<script>'+src+'const ADJUNTOS = '+js(encoded)+';</script>')
        page=page.replace('<script src="assets/panel.js"></script>','<script>'+(static/'panel.js').read_text(encoding='utf8')+'</script>')
        if 'const ADJUNTOS = ' not in page or 'src="assets/' in page:
            raise ValueError('Revisar las rutas de la copia sin conexión')
        target.write_bytes(page.encode('utf8'))
        print('Panel autónomo',target.stat().st_size)
if __name__=='__main__':build()
