const el=id=>document.getElementById(id),titulos=['Normalización de zona','Paridad territorial','Decisión y evidencia','Revisión humana','Resultados faltantes','Calidad por lote','Brecha entre buenos pagadores','Origen de los datos','Finalidad documentada','Accesos a datos financieros'],filtros=['Todas','P01 · IA responsable','P02 · Calidad','P03 · Privacidad'],pc=i=>'PC'+String(i+1).padStart(2,'0');
const clases=Object.keys(etiquetas).filter(x=>/^[A-Z]/.test(x)).sort(),boton=x=>'<button data-clase="'+x+'">'+x+'</button>';
el('node').innerHTML=clases.map(x=>'<option value="'+x+'">'+etiquetas[x]+'</option>').join('');
function mapa(x){
 el('node').value=x;
 const padre=jerarquia.find(j=>j[0]===x)?.[1],hijos=jerarquia.filter(j=>j[1]===x).map(j=>j[0]),match=v=>v===x||v===padre;
 const enlaces=relaciones.filter(([,a,b])=>match(a)||match(b)||hijos.includes(a)||hijos.includes(b)).map(([r,a,b])=>'<div class="edge">'+boton(a)+'<span title="'+etiquetas[r]+'">'+r+'</span>'+boton(b)+'</div>');
 el('network').innerHTML='<b>'+x+' · '+etiquetas[x]+'</b>'+enlaces.join('')+'<div class="chips">'+(padre?'Subclase de '+boton(padre):'')+(hijos.length?'Subclases '+hijos.map(boton).join(''):'')+'</div>';
 el('attributes').innerHTML='<small>Atributos aplicables</small><div class="chips">'+datos.filter(([,a])=>a==='owl:Thing'||match(a.slice(1))).map(([p,,t])=>'<span>'+p+' · xsd:'+t+'</span>').join('')+'</div>';
}
let filtro=0;
function ver(i){
 let [origen,p,c,r,a]=preguntas[i];
 el('filters').innerHTML=filtros.map((v,j)=>'<button data-filter="'+j+'" aria-pressed="'+(j===filtro)+'">'+v+'</button>').join('');
 el('list').innerHTML=preguntas.map(([o],j)=>filtro&&!o.startsWith(filtros[filtro].slice(0,3))?'':'<button data-index="'+j+'" aria-pressed="'+(i===j)+'"><b>'+pc(j)+'</b>'+titulos[j]+'</button>').join('');
 const visual=i===0?'<div class="stat">997 originales + 3 recuperadas → <b>1.000</b></div><p>Un espacio final en «Central» y dos tildes omitidas en «Periférica» impedían clasificar tres filas.</p>':i===1?[[3,43.4],[4,70.6]].map(([v,n])=>'<div class="bar">v2.'+v+'<div class="rail"><i style="width:'+n+'%"></i></div><b>'+('0,'+Math.round(n*10))+'</b></div>').join('')+'<p class="note">Razón de aprobación periférica / central · Línea naranja en 0,80. Ambas versiones quedan bloqueadas según P01.</p>':'';
 el('detail').innerHTML='<small>'+pc(i)+'　 /　 '+origen+(i<2?'　 /　 Check-in':'')+'</small><h2>'+p+'</h2>'+visual+'<div class="answer"><b>Respuesta esperada y validación</b><br>'+a+'</div><small>Explorar clases</small><div class="chips">'+c.split(', ').map(boton).join('')+'</div><small>Propiedades</small><div class="chips">'+r.split(', ').map(x=>'<span>'+x+'</span>').join('')+'</div><p class="note">Caso sintético · '+(i<2?'Excel A2, Datos_Sinteticos y Control_zona. ':'')+'La ontología aún no contiene individuos.</p><a href="#mapa">Explorar el mapa ↓</a>';
 mapa(c.split(', ')[0]);
}
el('node').onchange=e=>mapa(e.target.value);
document.addEventListener('click',e=>{
 let b=e.target.closest('button');if(!b)return;
 const d=b.dataset;
 if(d.clase){mapa(d.clase);el('mapa').scrollIntoView()}
 if(d.index!==undefined){ver(+d.index);el('list').querySelector('[aria-pressed=true]').scrollIntoView({block:'nearest',inline:'nearest'})}
 if(d.filter!==undefined){filtro=+d.filter;ver(filtro?preguntas.findIndex(([o])=>o.startsWith(filtros[filtro].slice(0,3))):0)}
});
ver(0);
