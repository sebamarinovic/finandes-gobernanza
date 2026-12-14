
'use strict';
const $=id=>document.getElementById(id), D=FA, all=D.rows;
const [block,alertLimit,goal]=D.rules;
const repo='https://github.com/sebamarinovic/finandes-gobernanza';
const num=(n,d=0)=>n==null||!Number.isFinite(n)?'—':n.toFixed(d).replace('.',',').replace(/\B(?=(\d{3})+(?!\d))/g,'.');
const rate=(n,d=1)=>n==null?'—':num(100*n,d)+' %';
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const norm=s=>String(s).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim();
const sum=(rows,k)=>rows.filter(r=>r[k]===1).length;
const appr=(rows,k)=>rows.length?sum(rows,k)/rows.length:null;
const area=r=>norm(r[0])==='periferica'?'Periférica':norm(r[0])==='central'?'Central':'Sin zona';
const zone=(r,raw)=>raw?r[0]:area(r);
const info=(label,txt)=>`<div class="info"><dt>${label}</dt><dd>${esc(txt)}</dd></div>`;
const code=s=>`<span class="code">${esc(s)}</span>`;
const tag=(s,color='')=>`<span class="tag ${color}">${esc(s)}</span>`;
const fmtDate=s=>s.split('-').reverse().join('/');
const paths={
 arrow:'M4 12h16m-7-7 7 7-7 7',download:'M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5',
 close:'M5 5l14 14M19 5 5 19',book:'M12 6Q8 3 2 5v14q6-2 10 1 4-3 10-1V5q-6-2-10 1v14',
 chart:'M3 20h18M5 16v-5m7 5V4m7 12V8',grid:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
 home:'M4 17a9 9 0 1 1 16 0H4Zm8-4 4-6M6 12h1m10 0h1M12 6v1',
 gov:'M12 3l9 4v5c0 5-6 9-9 10-3-1-9-5-9-10V7Zm-4 9 3 3 5-6',
 discuss:'M4 4h16a1 1 0 0 1 1 1v11H10l-6 5V4Zm4 5h9m-9 3h6',
 folder:'M3 5h7l2 3h9v12H3z',dots:'M4 6h16M4 12h16M4 18h16',circle:'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0ZM12 11v5m0-9v.5',
 print:'M6 8V3h12v5M6 17H3V8h18v9h-3M6 14h12v7H6z',pause:'M12 3a9 9 0 1 1-9 9 9 9 0 0 1 9-9ZM10 9v6m4-6v6',
 expand:'M4 9V4h5m6 0h5v5M4 15v5h5m6 0h5v-5',out:'M9 15 20 4M12 4h8v8M7 5H4v15h15v-3'
};
const ic=(k,s=17)=>`<svg class="ic" width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" aria-hidden="true"><path d="${paths[k]}"/></svg>`;
const btn=(key,text,c='link',icon='arrow')=>`<button class="${c}" data-do="${esc(key)}">${text}${icon?ic(icon):''}</button>`;
const tabs=(key,opts,active)=>`<div class="switch">${opts.map(([v,t])=>`<button data-do="${key}:${v}" aria-pressed="${active==v}">${esc(t)}</button>`).join('')}</div>`;
const eyebrow=s=>`<div class="eyebrow">${s}</div>`;
const navigation=[['dictamen','Dictamen','home'],['equidad','Equidad','chart'],['riesgos','Riesgos','grid'],['gobierno','Gobernanza','gov'],['comite','Comité','discuss'],['archivo','Entregas','folder']];
const logo=`<svg width="44" height="34" viewBox="0 0 52 38" aria-hidden="true"><path fill="#5ce0b4" d="M0 33 19 2l10 16-4.5 7L19 16 8.5 33Z"/><path fill="#e1fcf4" d="m16 33 17-27 18 27H40L33 20l-8 13Z"/></svg>`;
let st={view:'dictamen',cohort:'total',raw:false,pair:0,simulation:80,level:0,risk:0,gov:'pol',pol:0,raci:4,fn:'MEASURE',topic:'archivos',who:0,issue:0,step:0};
let note={};try{note=JSON.parse(localStorage.getItem('finandes-acta-4')||'{}')||{}}catch{}
const navLink=(v,t,c='link')=>`<a class="${c}" href="#${v}">${t}${ic('arrow')}</a>`;
function frame(){
 $('mast').innerHTML=`<div class="brandbar"><div class="wrap flex"><a href="#dictamen" class="brand">${logo}FinAndes</a><span class="brandtag">Gobernanza del crédito</span><div class="grow"></div><span class="group">UDLA <b>·</b> CDD9018 <b>·</b> Grupo 4</span>${btn('metodo','Método','header-btn','circle')}${btn('full','<span>Presentar</span>','header-btn','expand')}</div></div><nav aria-label="Secciones"><div class="wrap flex">${navigation.map(([v,t,i])=>`<a href="#${v}" ${st.view===v?'aria-current="page"':''}>${ic(i)}${t}</a>`).join('')}<a href="entrega-3/">${ic("gov")}Avance 3</a><a href="${repo}" class="repo" target="_blank" rel="noopener">GitHub ${ic('out',15)}</a></div></nav>`;
 $('foot').innerHTML=`<div class="wrap"><div><b>Grupo 4 · Universidad de Las Américas</b><br>${esc(D.credit)}</div><div>Magíster en Data Science · CDD9018<br>Caso ficticio · Datos sintéticos · 14 dic 2026</div></div>`;
}
function topo(){
 let lines='';
 for(let i=0;i<25;i++){
 let t=i*6;lines+=`<path d="M-10 ${180+t} Q 78 ${121+t} 155 ${166+t*.9} T319 ${150+t*.8} Q360 ${140+t} 411 ${52+t*1.2} T520 ${60+t} T671 ${132+t} T844 ${80+t} T1100 ${108+t}"/>`}
 return `<svg aria-hidden="true" class="contour" viewBox="0 0 1100 300" preserveAspectRatio="none" fill="none" stroke="#67dfbe" stroke-width=".9">${lines}</svg>`
}
const head=(k,t,p,action='')=>`<div class="lead between"><div>${eyebrow(k)}<h1>${t}</h1><p>${p}</p></div>${action}</div>`;
const pairDefs=[['Zona','Periférica','Central',0],['Nacionalidad','Extranjera','Chilena',1],['Edad · 60+','60+','30-59',3],['Edad · 18–29','18-29','30-59',3],['Sexo registrado','F','M',2]];
function compare(idx=0,raw=false){
 let [name,l,r,key]=pairDefs[idx],pick=s=>all.filter(x=>(key===0?zone(x,raw):x[key])===s);
 let L=pick(l),R=pick(r);
 const met=k=>{
 let a=appr(L,k),b=appr(R,k),X=L.filter(x=>x[4]===0),Y=R.filter(x=>x[4]===0);
 return {a,b,ratio:a/b,gap:100*Math.abs(appr(X,k)-appr(Y,k)),x:sum(L,k),y:sum(R,k),nL:X.length,nR:Y.length,na:sum(X,k),nb:sum(Y,k)}};
 return {name,l,r,L,R,pre:met(5),post:met(6)}
}
const original=compare(0,true), clean=compare();
function rowsFor(v){
 return all.filter(x=>v==='total'||(v==='sin'?x[4]===0:area(x)===v));
}
const transitions=[
 ['Conservan el crédito',1,1,'stay'],['Ganan aprobación',0,1,'gain'],['Pierden aprobación',1,0,'loss'],['Siguen sin aprobación',0,0,'same'],['Sin decisión previa',null,1,'missing']];
function flow(rows){
 const ns=transitions.map(([,p,q])=>rows.filter(x=>x[5]===p&&x[6]===q).length);
 const [aa,ra,ar,rr,na]=ns;
 const a=aa+ar,b=aa+ra+na,denom=rows.length;
 // Altura de cada banda proporcional al tamaño de la transición. Los faltantes tienen una marca propia.
 const H=190,unit=H/denom,top=18,split=19;
 const L=top+a*unit+split,R=top+b*unit+split;
 const bands=[[top,top,aa],[L,top+aa*unit,ra],[top+aa*unit,R,ar],[L+ra*unit,R+ar*unit,rr],[top+H+split+8,top+(aa+ra)*unit,na]];
 const ribbon=i=>{
 const [y0,y1,n]=bands[i],h=n*unit;
 const curve=(start,finish)=>`C 260 ${start} 278 ${finish} 416 ${finish}`;
 return n?`<path class="${transitions[i][3]}" d="M122 ${y0} ${curve(y0,y1)} v${h} C278 ${y1+h} 260 ${y0+h} 122 ${y0+h}Z"><title>${transitions[i][0]} · ${n}</title></path>`:''};
 const node=(x,y,n,t,color)=>`<rect fill="${color}" x="${x}" y="${y}" width="9" height="${unit*n}" rx="2"/><text x="${x===113?101:437}" text-anchor="${x===113?'end':'start'}" y="${y+n*unit/2-1}" font-size="23" font-weight="750">${n}</text><text x="${x===113?101:437}" text-anchor="${x===113?'end':'start'}" y="${y+n*unit/2+16}" font-size="12">${t}</text>`;
 return `<div class="flow"><div class="between smallcap"><span>v2.3 · Inicial</span><span>v2.4 · Candidata</span></div>
 <svg class="flowplot" role="img" aria-label="De ${a} a ${b} aprobaciones. ${ra} pasan de rechazo a aprobación y ${ar} de aprobación a rechazo. ${na} sin decisión en la versión inicial." viewBox="0 0 538 245">${[3,0,2,1,4].map(ribbon).join('')}${node(113,top,a,'Aprobadas','#04775f')}${node(416,top,b,'Aprobadas','#04775f')}${node(113,L,rr+ra,'Rechazadas','#627987')}${node(416,R,rr+ar,'Rechazadas','#627987')}${na?`<rect x="113" y="${top+H+split+7}" height="3" width="9" fill="#b78424"/><text x="101" y="239" font-size="12" text-anchor="end">${na} sin dato</text>`:''}</svg>
 <div class="legend">${[0,3,4].map(i=>`<span><i class="${transitions[i][3]}"></i>${transitions[i][0]} · <b>${ns[i]}</b></span>`).join('')}</div></div>
 <div class="take"><div class="bigline"><strong>${ra+ar}</strong><span>cambios de decisión<br>en ${num(denom-na)} filas comparables</span></div>
 <div class="flowsum">${[1,2].map(i=>`<div><i class="${transitions[i][3]}"></i><span>${transitions[i][0]}</span><b>${ns[i]}</b></div>`).join('')}</div>
 <p>${st.cohort==='total'?`El saldo de <b>+3 aprobaciones</b> oculta los cambios individuales. Dos de las 383 solicitudes aprobadas en v2.4 no tenían decisión previa.`:`Las aprobaciones pasan de ${rate(a/denom)} a ${rate(b/denom)}. ${na?`Hay ${na===1?'una fila':na+' filas'} sin decisión previa, fuera del recuento de cambios.`:'Todas las filas de esta selección tienen ambas decisiones.'}`}</p>
 ${btn('flowdetail','Examinar movimientos','link','arrow')}</div>`;
}
function overview(){
 const c=clean;
 return `<section class="hero">${topo()}<div class="mission">${eyebrow('<span class="pulse"></span> FinScore · Comité de IA · Avance 2')}
 <h1>¿Está lista la versión 2.4?</h1>
 <p>FinScore evalúa microcréditos de 3 a 50 UF. Al retirar tres señales indirectas, la paridad territorial mejora de 0,434 a 0,706. Sigue bajo el mínimo de 0,80.</p>
 <div class="actionrow"><span class="verdict">${ic('pause',18)} Mantener en validación</span>${navLink('equidad','Ver análisis','on-dark')}</div></div>
 <div class="gauge"><div class="between"><b>Paridad de aprobación</b><span>Periferia / centro</span></div>
 <div class="meter">${[['v2.3',c.pre.ratio],['v2.4',c.post.ratio]].map(([k,v])=>`<div class="meterrow"><span>${k}</span><div><i style="width:${v*100}%"></i></div><b>${num(v,3)}</b></div>`).join('')}
 <div class="axis"><span>0</span><em style="left:${block*100}%">Mín. ${num(block,2)}</em><span>1</span></div></div>
 <div class="gaugefoot">Zonas normalizadas · 1.000 solicitudes sintéticas</div></div></section>
 <section class="paper mainflow"><div class="between hrow"><div>${eyebrow('Seguimiento por solicitud')}<h2>¿Quién cambia de resultado?</h2></div>
 ${tabs('cohort',[['total','Todas'],['Periférica','Periferia'],['Central','Centro'],['sin','Sin impago']],st.cohort)}</div>
 <div class="flowgrid">${flow(rowsFor(st.cohort))}</div></section>
 <section class="chain"><div class="between hrow"><h2>Del hallazgo a la decisión</h2><span class="muted">Avance 1 → Avance 2</span></div><div class="rail">
 ${[['risk:0','01 · R01','Exclusión territorial','La zona se infiere a partir de otras variables.'],['nist:6','02 · MEASURE 2.11','Medir la brecha','Data Science calcula y un tercero valida.'],['policy:0','03 · P01','Aplicar el umbral','Una razón inferior a 0,80 bloquea la versión.'],['role:4','04 · RACI','Resolver y dejar acta','El Comité de IA responde por el despliegue.']].map(([k,a,b,l])=>`<button data-do="${k}">${eyebrow(a)}<strong>${b} ${ic('arrow')}</strong><span>${l}</span></button>`).join('')}</div></section>
 <aside class="prompt"><div>${eyebrow('Para discutir')}<h3>¿Se puede mejorar la paridad rechazando a más personas?</h3></div>${btn('counter','Comparar tres escenarios','btn')}</aside>`;
}


function table(cols,rows,cls=''){
 return `<div class="tablewrap ${cls}"><table><thead><tr>${cols.map(c=>`<th>${c}</th>`).join('')}</tr></thead><tbody>${rows.map(row=>`<tr>${row.map((v,i)=>i?`<td>${v}</td>`:`<th scope="row">${v}</th>`).join('')}</tr>`).join('')}</tbody></table></div>`;
}
function matter(title,body,open=false){
 return `<details ${open?'open':''}><summary>${title}</summary><div class="detailbody">${body}</div></details>`
}
function result(r){return r<block?tag('Bloqueo','red'):r<alertLimit?tag('Revisión','gold'):tag('Sobre umbral','green')}
function proxyBox(ref){
 const bar=(t,group)=>{
 const total=group.length,low=group.filter(r=>r[8]==='Baja').length;
 return `<div class="proxybars"><b>${t}</b><div><i style="width:${100*low/total}%"></i></div><span>${low}/${total} · ${rate(low/total)}</span></div>`
 };
 return `<section class="paper">${eyebrow('Hipótesis de sesgo · D11 y R01')}<h2>¿Qué revela el teléfono sobre la zona?</h2>
 <div class="split"><div><p>Proporción de teléfonos de gama baja en cada zona</p>${bar('Periferia',ref.L)}${bar('Centro',ref.R)}<p class="hint">Etiquetas ${st.raw?'originales':'normalizadas'} · ${num(ref.L.length+ref.R.length)} filas clasificadas</p></div><div><p>La gama del teléfono puede transmitir información territorial aunque el modelo no use la comuna. La asociación observada en esta simulación no identifica por sí sola la causa de cada rechazo.</p>${btn('risk:0','Examinar el control de R01')}</div></div></section>`;
}
function lab(){
 const c=compare(st.pair,st.raw),ref=compare(0,st.raw);
 return `${head('Avance 2 · MEASURE 2.11','Equidad en la aprobación','Compara las tasas de cada grupo con su referencia. Una razón de 1 indica igualdad de tasas.',btn('equiCSV','Exportar CSV','btn white','download'))}
 <div class="sourcebar between"><div>${tag(st.raw?'997 de 1.000':'1.000 de 1.000','green')} <span>Registros con zona reconocida</span></div>${tabs('raw',[[0,'Zona normalizada'],[1,'Zona original']],+st.raw)}</div>
 <div class="labgrid"><section class="paper"><div class="between hrow"><h2>Razón de tasas</h2><div class="legend"><span><i class="old"></i>v2.3</span><span><i class="gain"></i>v2.4</span></div></div>
 <div class="compare"><div class="dumb axes"><small>Grupo / referencia</small><div>${[0,.4,.8,1,1.2].map(n=>`<b style="left:${n/1.25*100}%">${num(n,n%1?1:0)}</b>`).join('')}</div><small>v2.3 → v2.4</small></div>
 ${pairDefs.map((p,i)=>{
 const q=compare(i,st.raw),x=q.pre.ratio*80,y=q.post.ratio*80;
 return `<button class="dumb ${st.pair===i?'selected':''}" data-do="pair:${i}" aria-pressed="${st.pair===i}"><span><b>${p[0]}</b><small>${q.l} / ${q.r}</small></span><div class="track"><i style="left:${Math.min(x,y)}%;width:${Math.abs(x-y)}%"></i><b style="left:${x}%"></b><strong style="left:${y}%"></strong></div><span class="pairnums">${num(q.pre.ratio,2)} → <b>${num(q.post.ratio,2)}</b></span></button>`}).join('')}</div>
 <p class="hint">La línea discontinua marca 0,80. Selecciona una fila para revisar los conteos. La normalización solo cambia la zona.</p></section>
 <section class="paper detail">${eyebrow('Detalle · '+c.name)}<h2>${c.l} / ${c.r}</h2><div class="bigline"><strong>${num(c.post.ratio,3)}</strong>${result(c.post.ratio)}</div>
 ${table(['Solicitudes','v2.3','v2.4'],[[esc(c.l),`${c.pre.x}/${c.L.length}`,`${c.post.x}/${c.L.length}`],[esc(c.r),`${c.pre.y}/${c.R.length}`,`${c.post.y}/${c.R.length}`],['Razón',num(c.pre.ratio,3),num(c.post.ratio,3)]])}
 <p><b>${rate(c.post.a)}</b> de aprobación frente a <b>${rate(c.post.b)}</b> en la referencia. ${c.post.ratio<1?'El primer grupo recibe proporcionalmente menos aprobaciones.':'El primer grupo tiene mayor aprobación. Conviene revisar también la diferencia en sentido inverso.'}</p>
 ${Math.min(c.L.length,c.R.length)<100?'<div class="warn">El primer grupo reúne menos de 100 casos. En operación se acumularían varios meses antes de concluir.</div>':''}
 ${c.L.length+c.R.length<1000?`<p class="hint">${num(1000-c.L.length-c.R.length)} filas fuera de este par. ${st.pair===4?'Dos valores «Fem» no coinciden con F ni M.':st.pair===0?'Dos tildes omitidas y un espacio final.':'El tercer tramo etario queda fuera de la comparación.'}</p>`:''}</section></div>
 <section class="paper"><div class="between hrow"><div>${eyebrow('Contraste de resultados')}<h2>¿Y si comparamos solo a quienes no registran impago?</h2></div>${tag('Objetivo ≤ 5 pp','gold')}</div>
 <div class="split"><div>${table(['Zona sin impago','v2.3','v2.4'],[['Periférica',`${ref.pre.na}/${ref.pre.nL}`,`${ref.post.na}/${ref.post.nL}`],['Central',`${ref.pre.nb}/${ref.pre.nR}`,`${ref.post.nb}/${ref.post.nR}`],['Brecha absoluta',`${num(ref.pre.gap,1)} pp`,`<b>${num(ref.post.gap,1)} pp</b>`]])}</div>
 <div><p>Incluso entre solicitudes con buen pago simulado, la brecha territorial queda <b>${num(ref.post.gap-goal,1)} puntos porcentuales sobre la meta</b>. Esta diferencia merece investigación. Por sí sola no prueba causalidad.</p><p class="hint">El laboratorio asigna una etiqueta de pago a todas las filas. En una cartera real, el resultado de quien fue rechazado no suele observarse.</p></div></div></section>
 <section class="paper"><div class="between hrow"><h2>Aprobación e impago simulado</h2>${btn('metodo','Cómo se calcula','link','circle')}</div>
 ${table(['Base completa','Aprobadas','Impago entre aprobadas','Sin decisión'],[5,6].map(k=>{let ok=all.filter(x=>x[k]===1);return [k===5?'v2.3':'v2.4',`${ok.length}/1.000 · ${rate(ok.length/1000)}`,`${sum(ok,4)}/${ok.length} · ${rate(appr(ok,4))}`,all.filter(r=>r[k]==null).length]}))}
 <p class="hint">Con la v2.4 se retiran la gama del teléfono, la geolocalización y el tiempo de llenado. Estos resultados simulados no permiten prometer una mejora en cartera real.</p></section>
 ${simulation()}${proxyBox(ref)}`;
}
function scenarios(){
 const {L,R,post:m}=clean,p=L.length,c=R.length,a=m.x,b=m.y,t=st.simulation/100;
 const add=Math.max(0,Math.ceil(t*b*p/c-1e-8)-a),cut=Math.max(0,b-Math.floor(a*c/(p*t)+1e-8)),move=Math.max(0,Math.ceil((t*p*b-a*c)/(c+t*p)-1e-8));
 return [['Ampliar el acceso',a+add,b,`Sumar ${add} aprobaciones en periferia.`],['Redistribuir',a+move,b-move,`Trasladar ${move} del centro a la periferia.`],['Restringir el acceso',a,b-cut,`Restar ${cut} aprobaciones en el centro.`]].map(([name,x,y,l],i)=>`<article><h3>${name}</h3><strong>${x+y} <small>aprobadas</small></strong><div class="stack"><i style="width:${x/5}%"></i><b style="width:${y/5}%"></b></div><small>${x} periferia · ${y} centro · razón ${num(x*c/(p*y),3)}</small><p>${l}</p></article>`).join('')
}
function simulation(){
 return `<section id="escenarios" class="paper scenarios"><div class="between hrow"><div>${eyebrow('Simulación · v2.4 normalizada')}<h2>Tres caminos al mismo umbral</h2></div><label for="sim">Razón objetivo <output id="target">${num(st.simulation/100,2)}</output></label></div>
 <p>Partimos de ${clean.post.x} aprobaciones en periferia y ${clean.post.y} en el centro. Mueve la meta para ver el mínimo cambio entero que permite alcanzarla en cada escenario.</p>
 <div class="ranger"><span>0,71</span><input id="sim" type="range" min="71" max="100" value="${st.simulation}" aria-label="Objetivo de paridad en centésimas"><span>1,00</span></div>
 <div class="scenario-grid" id="scards" aria-live="polite">${scenarios()}</div>
 <div class="between note"><span>Ejercicio aritmético sin evaluación individual ni predicción de impago. La política P01 sigue en 0,80.</span>${btn('resetSim','Restablecer','link','')}</div>
 <div class="between question"><h3>¿Qué indicador evitaría que se cumpla la meta reduciendo el acceso?</h3>${btn('debate:1','Llevar al comité','btn')}</div></section>`;
}
function riskLinks(idx){
 const id=D.risks[idx][0];
 return {N:D.profile.map((r,j)=>r[12].includes(id)?j:null).filter(n=>n!==null),P:D.policies.map((r,j)=>r[1].includes(id)?j:null).filter(n=>n!==null)}
}
const riskBtn=(id)=>btn('risk:'+(+id.slice(1)-1),esc(id),'tiny','');
function detailRisk(idx){
 let [id,t,cause,event,impact,who,principle,law,p,i,n,severity,ctrl,typ,person,lnk]=D.risks[idx],{N,P}=riskLinks(idx);
 return `<div class="between">${eyebrow(id+' · '+principle)}${tag(severity+' · '+p+' × '+i+' = '+n,n>=15?'red':n>=10?'gold':'')}</div><h2>${esc(t)}</h2>
 <p>Debido a ${esc(cause)}, podría ocurrir que ${esc(event)}, lo que provocaría ${esc(impact)}.</p>
 <div class="tint">${eyebrow('Control '+norm(typ))}<p>${esc(ctrl)}</p><b>${esc(person)}</b></div>
 <dl>${info('Personas afectadas',who)}${info('Referencia del diagnóstico',law)}</dl>
 <h3>Vínculos explícitos en el Avance 2</h3><div class="chips">${N.map(j=>btn('nist:'+j,D.profile[j][1],'tiny','arrow')).join('')||tag('Sin ID NIST específico','gold')}${P.map(j=>btn('policy:'+j,D.policies[j][0].slice(0,3),'tiny','arrow')).join('')||tag('Sin política explícita','gold')}</div>
 <p class="hint">Referencia original de A1 · ${esc(lnk)}. GV 2.1 tiene alcance transversal. Aquí se distinguen los códigos que A2 menciona expresamente.</p>`;
}
const scores=['Todos','Crítico','Alto','Medio'];
function riskView(){
 const ok=r=>!st.level||r[11]===scores[st.level];
 let heat=`<span></span>${[1,2,3,4,5].map(v=>`<b>${v}</b>`).join('')}`;
 for(let p=5;p>=1;p--){
 heat+=`<b>${p}</b>`;
 for(let i=1;i<=5;i++){
 let ids=D.risks.filter(x=>x[8]===p&&x[9]===i&&ok(x)),n=p*i;
 heat+=`<div class="cell h${n>=15?3:n>=10?2:n>=5?1:0}" title="Probabilidad ${p} × impacto ${i} = ${n}">${ids.length?ids.map(x=>`<button data-do="risk:${+x[0].slice(1)-1}" aria-pressed="${D.risks[st.risk][0]===x[0]}" aria-label="${x[0]} ${esc(x[1])}">${x[0]}</button>`).join(''):`<span>${n}</span>`}</div>`}}
 return `${head('Avance 1 · Diagnóstico ético','Mapa de riesgos','Selecciona un código para ver a quién afecta, su control y su vínculo con el Avance 2.',btn('riskCSV','Exportar matriz','btn white','download'))}
 <div class="riskgrid"><div class="paper"><div class="between hrow"><h2>Probabilidad × impacto</h2></div>
 ${tabs('level',scores.map((v,i)=>[i,v+' '+D.risks.filter(x=>!i||x[11]===v).length]),st.level)}
 <div class="matrix"><div class="prob">Probabilidad ↑</div><div class="heat">${heat}</div><div class="impact">Impacto →</div></div>
 <div class="legend">${['1–4 Bajo','5–9 Medio','10–14 Alto','15–25 Crítico'].map((s,j)=>`<span><i class="h${j}"></i>${s}</span>`).join('')}</div>
 <p class="hint">El color representa el riesgo inicial. Un control propuesto todavía requiere evidencia de ejecución para reducir el riesgo residual.</p></div>
 <section class="paper rd" id="riesgoDetalle">${detailRisk(st.risk)}</section></div>
 <section class="paper"><h2>Del riesgo al control</h2><p class="hint">Se incluyen las menciones por código y los intervalos declarados, como R01 a R06. Un guion indica que falta el vínculo específico.</p>
 ${table(['ID','Riesgo','P × I','NIST · A2','Política · A2'],D.risks.map((r,i)=>{let {N,P}=riskLinks(i);return ok(r)?[riskBtn(r[0]),esc(r[1]),r[10],N.map(j=>D.profile[j][1]).join(' · ')||'—',P.map(j=>D.policies[j][0].slice(0,3)).join(', ')||'—']:null}).filter(Boolean))}
 <aside class="between question"><h3>R08 y R13 carecen de una mención específica en el perfil. ¿Quién debe cerrar esa brecha?</h3>${btn('debate:2','Discutir','btn')}</aside></section>
 <div class="between prompt"><div><h3>Datos, dilemas y personas afectadas</h3><p>Consulta los 19 atributos, los tres dilemas y el mapa de actores del diagnóstico.</p></div>${btn('topic:caso','Abrir Avance 1','btn')}</div>`;
}


const policyNames=['Uso responsable de IA','Calidad de datos','Privacidad'];
function policies(){
 const p=D.policies[st.pol];
 return `<div class="pgroup">${D.policies.map((v,i)=>`<button data-do="policy:${i}" aria-pressed="${i===st.pol}">${eyebrow(v[0].slice(0,3))}<strong>${policyNames[i]} ${ic('arrow',18)}</strong><small>${v[1]}</small></button>`).join('')}</div>
 <div class="paper"><div class="split"><section>${eyebrow('Política '+p[0].slice(0,3))}<h2>${policyNames[st.pol]}</h2><p>${esc(p[2])}</p>
 <div class="tint">${eyebrow('Umbral propuesto')}<h3>${esc(p[4])}</h3></div>
 <div class="chips">${p[1].split(', ').map(riskBtn).join('')}</div>
 ${[navLink('equidad','Ver prueba de equidad'),btn('topic:datos','Auditar datos'),btn('topic:datos','Revisar inventario')][st.pol]}</section>
 <dl>${info('Indicador',p[3])}${info('Responsable',p[6])}${info('Frecuencia',p[7])}${info('Evidencia',p[5])}${info('Automatización prevista',p[8])}</dl></div></div>
 <p class="hint">El catálogo describe el diseño propuesto por el grupo. Una política escrita todavía requiere evidencia de su ejecución.</p>`;
}
function profile(){
 return `<div class="between hrow"><div><h2>Perfil NIST AI RMF 1.0</h2><p>12 acciones propuestas · 2 prácticas parciales · 10 inexistentes en el diagnóstico.</p></div>
 ${tabs('fn',['GOVERN','MAP','MEASURE','MANAGE'].map(t=>[t,t]),st.fn)}</div>
 <div class="nistcards">${D.profile.map((r,j)=>r[0]!==st.fn?'':`<article class="paper"><div class="between">${code(r[1])}${tag(r[9],r[9]==='Parcial'?'gold':'red')}</div><h3>${esc(r[2])}</h3><p>${esc(r[4])}</p><dl>${info('Indicador y meta',r[7])}${info('Responsable',r[6])}${info('Evidencia',r[5])}</dl>
 <div class="chips">${r[12].map(riskBtn).join('')}</div><p class="hint">${esc(r[3])} · Objetivo al ${fmtDate(r[11])}</p>${btn('nist:'+j,'Ver ficha completa')}</article>`).join('')}</div>`;
}
const namesR=['Comité','Riesgo','Gob.','Steward','Ing.','Ciencia','Valid.','DPO','Oper.'];
function raci(){
 const [header,...rows]=D.raci,r=rows[st.raci],roles=header.slice(1,-1);
 const get=k=>roles.filter((v,i)=>r[i+1].split('/').includes(k)).join(', ')||'—';
 return `<section class="paper"><div class="between hrow"><h2>Ocho decisiones del modelo híbrido</h2>${tag('8 de 8 con una sola A','green')}</div>
 <p>El Comité de IA aprueba las reglas comunes. La Oficina de Gobernanza registra la evidencia y la Gerencia de Riesgo de Crédito responde por los datos del dominio.</p>
 ${table(['Selecciona una decisión',...namesR.map((z,j)=>`<abbr title="${esc(roles[j])}">${z}</abbr>`)],rows.map((z,j)=>[btn('role:'+j,`<small>0${j+1}</small> ${esc(z[0])}`,'rowbtn '+(j===st.raci?'choice':''),''),...z.slice(1,-1).map((u,k)=>`<span title="${esc(roles[k])}" class="raci ${u[0]}">${u}</span>`)]),'rtable')}
 <div class="tint"><h3>${esc(r[0])}</h3><div class="two"><dl>${info('A · Responde por la decisión',get('A'))}${info('R · Ejecuta',get('R'))}</dl><dl>${info('C · Se consulta',get('C'))}${info('I · Se informa',get('I'))}</dl></div><b>Evidencia</b> · ${esc(r.at(-1))}</div>
 ${matter('Ver las funciones de cada rol DAMA',`<dl>${D.roles.map(([r,f])=>info(esc(r),f)).join('')}</dl>`)}</section>`;
}
function classification(){
 return `<section class="paper"><div class="between hrow"><h2>¿Por qué clasificarlo como alto riesgo?</h2>${tag('Referencia europea','gold')}</div>
 <p>El Grupo 4 usa el AI Act como referencia comparativa para un caso chileno. FinScore decide el acceso a crédito y elabora perfiles. El análisis deja fuera la cobranza, las tasas y la detección de fraude.</p>
 <div class="steps">${D.catalog.map(([q,y,a,l])=>`<div>${tag(y,y==='Sí'?'green':'')}<h3>${esc(q)}</h3><p>${esc(a)}</p><small>${esc(l)}</small></div>`).join('')}</div>
 <div class="tint">En el escenario chileno, el grupo separa la revisión de privacidad, no discriminación y protección del consumidor. El umbral de 0,80 es un criterio interno de este ejercicio.</div>
 <h3>Brechas frente al referente</h3>
 ${table(['Obligación de referencia','Situación del caso','Brecha','Perfil'],D.obligations.map(x=>[esc(x[0]),esc(x[1]),tag(x[2],x[2]==='Grave'?'red':'gold'),esc(x[4])]))}
 <h3>Preguntas del tribunal de clasificación</h3>${D.objections.map(([q,a])=>matter(esc(q),`<p>${esc(a)}</p>`)).join('')}</section>`
}
function governance(){
 return `${head('Avance 2 · Marco de gobernanza y cumplimiento','¿Quién responde por cada decisión?','Recorre las tres políticas, el perfil NIST, la asignación de responsabilidades y la clasificación del sistema.')}
 <div class="toolbar">${tabs('gov',[['pol','Políticas'],['nist','NIST AI RMF'],['raci','DAMA y RACI'],['marco','Clasificación']],st.gov)}</div>
 ${{pol:policies,nist:profile,raci,marco:classification}[st.gov]()}`
}
const questions=[
 ['Despliegue','Si la mora simulada baja, ¿por qué mantener la v2.4 en validación?','La proporción de impago entre aprobados pasa de 14/380 a 9/383. La razón territorial normalizada queda en 0,706 y la brecha sin impago supera 5 pp.','Exigir una prueba independiente en una muestra representativa y registrar las condiciones de un eventual piloto.','equidad','Ver evidencia'],
 ['Acceso','¿Aceptaríamos una mejora de paridad si disminuye el número de personas con crédito?','La razón puede subir al reducir aprobaciones del grupo de referencia. El nivel de acceso y el impago merecen controles separados.','Discutir una meta mínima de acceso junto a la paridad y al desempeño de cartera.','counter','Probar escenarios'],
 ['Cobertura','¿Qué hacemos con R08 y R13 si no aparecen por código en el perfil NIST?','GV 2.1 es transversal. Faltan menciones específicas para datos reales en desarrollo y sobreendeudamiento en las acciones del perfil A2.','Evaluar un control de separación de ambientes y una revisión de capacidad de pago. Definir responsable, indicador y evidencia para cada uno.','riesgos','Ver trazabilidad'],
 ['Privacidad','¿Cómo auditamos exclusión sin usar la comuna para decidir un crédito?','La comparación original pierde tres filas. El campo auxiliar de zona permite recuperar las 1.000 sin cambiar el dato de origen.','Examinar la finalidad, la autorización de acceso y la separación entre datos de auditoría e inferencia.','topic:datos','Examinar datos']];
function committee(){
 const q=questions[st.issue],current=note[st.issue]||{};
 return `${head('Mesa de trabajo · Grupo 4','Discusión del comité','Contrasta posturas con la evidencia. Registra un acuerdo por tema y descarga la minuta de esta sesión.',btn('minute','Descargar minuta','btn','download'))}
 <div class="toolbar">${tabs('issue',questions.map((x,j)=>[j,x[0]]),st.issue)}</div>
 <div class="split debate"><article class="paper">${eyebrow('Pregunta 0'+(st.issue+1)+' / 04')}<h2>${q[1]}</h2><p>${q[2]}</p><div class="tint">${eyebrow('Propuesta para debatir')}<p>${q[3]}</p></div>${btn(q[4],q[5])}</article>
 <section class="paper form"><h2>Minuta de trabajo</h2>
 <label>Postura<select data-note="decision">${['Pendiente de discusión','Mantener en validación','Solicitar evidencia adicional','Proponer piloto bajo condiciones','Reformular el control','Otra postura'].map(k=>`<option ${current.decision===k?'selected':''}>${k}</option>`).join('')}</select></label>
 <label>Argumento o acuerdo<textarea rows="4" data-note="why" maxlength="4000" placeholder="¿Qué evidencia cambiaría la decisión?">${esc(current.why)}</textarea></label>
 <label>Responsable y próximo paso<input data-note="next" maxlength="360" value="${esc(current.next)}" placeholder="Rol, evidencia esperada y fecha"></label>
 <p class="hint" id="saveMsg">Notas locales de este navegador. No se envían al repositorio ni modifican la política.</p></section></div>
 <div class="between prompt"><div><h3>¿Qué debe quedar en el acta si se evalúa un piloto?</h3><p>Alcance, revisión humana, plazo, evidencia y criterio de salida. El piloto requiere una decisión separada del Comité de IA.</p></div>${btn('role:4','Ver quién decide','btn')}</div>`;
}
function docLink(n){
 const [t,f]=D.files[n],type=f.endsWith('xlsx')?'Excel':'Word';
 const revision=D.revisions?.[n];
 const url=revision&&/^https?:$/.test(location.protocol)?f+'?v='+revision:f;
 const summary=n===5&&D.savedResults?'<small class="verified">Excel actualizado · '+num(D.savedResults)+' fórmulas con resultado guardado</small>':'';
 return `<a class="download" href="${esc(url)}" download="${f.split('/').at(-1)}" data-doc="${n}"><span class="docicon ${type}">${type==='Excel'?'X':'W'}</span><span><b>${esc(t)}</b>${summary}<small>${type} · ${f.split('/').at(-1)}</small></span>${ic('download',20)}</a>`
}
function documents(){
 return `<div class="two"><section class="paper">${eyebrow('Avance 2 · 14 dic 2026')}<h2>Gobernanza y cumplimiento</h2><p>Informe, perfil NIST, datos, políticas, RACI y bitácora.</p>${docLink(4)}${docLink(5)}${navLink('gobierno','Explorar el marco')}</section>
 <section class="paper">${eyebrow('Avance 1 · Diagnóstico')}<h2>Ética y riesgos</h2>${[0,1,2,3].map(docLink).join('')}${navLink('riesgos','Explorar los riesgos')}</section></div>
 <section class="paper"><h2>Cómo se conectan las entregas</h2><p>Las primeras 20 columnas de las 1.000 filas coinciden entre ambos libros. A2 normaliza la zona en una columna adicional y precisa las tasas globales que A1 redondeaba al 38 %.</p>
 ${table(['Observación','Cambio realizado','Dónde comprobarlo'],D.feedback.map(r=>r.map(esc)))}</section>`
}
function dossier(){
 return `<section class="paper"><h2>FinAndes y su sistema de crédito</h2><dl class="two">${D.case.slice(1).map(x=>info(esc(x[0]),x[1])).join('')}</dl></section>
 <section class="paper"><h2>Tres dilemas éticos</h2>${D.dilemmas.map(([q,a,s,r],j)=>matter(esc(q),`<dl>${info('Principios en tensión',a)}${info('Postura del grupo',s)}</dl><div class="chips">${r.split(', ').map(riskBtn).join('')}</div>`,j===0)).join('')}</section>
 <section class="paper"><h2>Mapa de partes interesadas</h2><p>Diez actores identificados. Ocho cuentan con una estrategia de relación en la matriz de influencia e interés.</p>
 ${D.people.map(([cat,name,rel,concern,data])=>{const p=D.power.find(x=>x[0]===name);return matter(`${esc(name)} ${tag(cat)}`,`<dl>${info('Relación',rel)}${info('Interés o riesgo',concern)}${info('Datos vinculados',data)}${p?info('Influencia '+esc(p[1])+' · Interés '+esc(p[2]),p[4]):''}</dl>`)}).join('')}</section>`
}
function inventory(){
 return `<section class="paper"><div class="between hrow"><h2>20 errores intencionales en la base de prueba</h2>${tag('980 de 1.000 sin error inyectado','green')}</div>
 <p>El 98 % es el mínimo de la política P02. El recuento se basa en las filas alteradas a propósito. Revisar solo el porcentaje global ocultaría las exclusiones.</p>
 <div class="steps">${['Completitud','Unicidad','Consistencia','Validez'].map(s=>`<div>${eyebrow(s)}<h2>${D.errors.filter(x=>x[2]===s).length} filas</h2></div>`).join('')}</div>
 ${matter('Auditar los 20 registros',table(['Fila A1','ID original','Dimensión','Error introducido'],D.errors.map(r=>r.map(esc))))}
 <div class="between question"><h3>La conciliación territorial recupera tres registros. Persisten dos decisiones faltantes en v2.3.</h3>${navLink('equidad','Comparar resultados')}</div></section>
 <section class="paper"><h2>Inventario de 19 atributos</h2><p>Separa las entradas de evaluación de las variables que solo deberían usarse al auditar. La clasificación y las bases propuestas corresponden al trabajo académico.</p>
 <label class="search">Buscar en el inventario<input id="search" type="search" placeholder="Prueba con teléfono, sensible o auditoría"></label><p class="hint" id="matches" aria-live="polite"></p>
 <div id="catalog">${D.inventory.map(r=>matter(`${code(r[0])} ${esc(r[1])} ${tag(r[2])}`,`<dl class="two">${['Base propuesta','Uso','Posible variable indirecta','Grupo relacionado','Descripción','Origen','Titular','Responsable','Retención y observaciones'].map((k,i)=>info(k,r[i+3])).join('')}</dl>`)).join('')}</div></section>`
}
function credits(){
 return `<section class="paper"><h2>Registro de trabajo</h2><p>${esc(D.credit)}</p><h3>Avance 2</h3>${table(['Fecha','Equipo','Actividad','Resultado'],D.log.map(r=>r.map(esc)))}${matter('Avance 1 · Integrantes y bitácora',table(['Rol','Integrante','Responsabilidad'],D.roles1.map(r=>r.map(esc)))+table(['Fecha','Equipo','Actividad','Decisión'],D.log1.map(r=>r.map(esc))))}
 <h3>Uso declarado de IA</h3><p>${esc(D.assistance)}</p><p>El panel interactivo, sus visualizaciones y el análisis adicional de transiciones se desarrollaron con apoyo de ChatGPT. Los escenarios son ejercicios para el debate.</p>
 ${matter('Detalle de herramientas del Avance 1',table(['Herramienta','Uso','Verificación','Sección'],D.ai1.map(r=>r.map(esc))))}
 <h3>Referencias del informe del Avance 2</h3><ul class="refs">${D.bibliography.map(s=>`<li>${esc(s).replace(/https?:\/\/[^\s]+/g,u=>`<a target="_blank" rel="noopener" href="${u}">${u}</a>`)}</li>`).join('')}</ul></section>`;
}
function archive(){
 return `${head('Expediente documental · Grupo 4','Expediente de FinAndes','Descarga los archivos, revisa el caso y comprueba cómo se incorporó la retroalimentación del Avance 1.',`<a class="btn white" href="${repo}" target="_blank" rel="noopener">Repositorio ${ic('out')}</a>`)}
 <p><a class="link" href="entrega-3/">Avance 3 · Explorar la ontología, las preguntas y los tres archivos ${ic("arrow")}</a></p><div class="toolbar">${tabs('topic',[['archivos','Avances 1 y 2 · 6 archivos'],['caso','Caso y dilemas'],['datos','Datos y calidad'],['fuentes','Bitácora y fuentes']],st.topic)}</div>
 ${{archivos:documents,caso:dossier,datos:inventory,fuentes:credits}[st.topic]()}`
}


function dialog(title,body){
 const sheet=$('sheet');
 sheet.innerHTML=`<div class="between"><h2 id="dialogTitle">${title}</h2><button class="iconbtn" aria-label="Cerrar" data-do="close">${ic('close',21)}</button></div>${body}`;
 sheet.showModal();sheet.scrollTop=0;
}
function method(){
 dialog('Cómo leer el panel',`<p>FinScore evalúa solicitudes de crédito en un caso ficticio. Los resultados corresponden a la simulación del Grupo 4, con una base estructurada a partir de Home Credit.</p>
 <dl>${info('Unidad de análisis','Una fila equivale a una solicitud sintética. Se comparan las dos decisiones de la misma fila. Hay tres identificadores repetidos, por lo que el análisis no une las tablas por ID ni infiere personas únicas.')}${info('Tasa de aprobación','Aprobaciones divididas por todas las filas del grupo. Las dos filas sin decisión en v2.3 siguen en el denominador y no se imputan como rechazos.')}${info('Razón de tasas','Tasa de aprobación del grupo analizado dividida por la de referencia. Para la zona, el numerador corresponde a la periferia. Una razón de 1 equivale a igualdad de tasas.')}${info('Zona y calidad','Checkin_Measure compara 997 etiquetas exactas. Control_zona concilia 1.000 registros mediante normalización de espacios y tildes. Se usa la zona normalizada por defecto.')}${info('Criterio interno','Menos de 0,80 bloquea una nueva versión. Desde 0,80 hasta menos de 0,85 se revisa en comité. El objetivo complementario es una brecha de 5 puntos porcentuales o menos entre registros sin impago. Superar una prueba no autoriza el despliegue.')}${info('Seguimiento en operación','Para una versión ya activa, MG 2.4 contempla revisión y reversión si la razón se mantiene por debajo de 0,80 durante dos meses consecutivos o si el índice de estabilidad poblacional (PSI) supera 0,25.')}${info('Límites','El desempeño y el impago son sintéticos. No permiten inferir causalidad, transferir el resultado a clientes reales ni decidir créditos individuales. Los escenarios no reentrenan el modelo.')}</dl>${navLink('archivo','Ir a los documentos')}`);
}
function flowdetail(){
 let rows=rowsFor(st.cohort);
 dialog('Movimientos de aprobación',`<p>Se cuentan solo las filas de la selección actual. Las solicitudes sin decisión previa se separan del resto.</p>${table(['Cambio','Total','Periferia','Centro','Sin impago'],transitions.map(([s,x,y])=>{
 const q=rows.filter(r=>r[5]===x&&r[6]===y);return[s,q.length,q.filter(z=>area(z)==='Periférica').length,q.filter(z=>area(z)==='Central').length,q.filter(z=>z[4]===0).length]}))}
 <p class="hint">“Sin impago” es un subconjunto del total y puede pertenecer a cualquiera de las zonas. Las dos zonas están normalizadas.</p>
 <p>El archivo CSV identifica la fila de la hoja Datos_Sinteticos del Avance 2. Permite cotejar los cambios sin usar los ID repetidos.</p>${btn('flowCSV','Descargar filas de la selección','btn','download')}`)
}
function nistSheet(j){
 let r=D.profile[j];dialog(`${r[0]} · ${r[1]}`,`<h3>${esc(r[2])}</h3>${tag(r[9])} → ${tag(r[10],'green')} <small>Meta al ${fmtDate(r[11])}</small>
 <dl>${[4,8,7,5,6,3].map((k,j)=>info(['Acción','Estado de partida','Métrica y umbral','Evidencia','Responsable','Riesgos del Avance 1'][j],r[k])).join('')}</dl>
 <div class="chips">${r[12].map(riskBtn).join('')}</div>${j===6?navLink('equidad','Ver la medición'):btn('fn:'+r[0],'Ver función completa')}`)
}
function save(name,data,type='text/plain;charset=utf-8'){
 const url=URL.createObjectURL(new Blob([data],{type})),a=document.createElement('a');
 a.href=url;a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),30000);
}
function csv(name,rows){
 save('FinAndes_'+name+'.csv','\ufeff'+rows.map(r=>r.map(v=>'"'+String(v??'').replace(/"/g,'""')+'"').join(';')).join('\r\n'),'text/csv;charset=utf-8')
}
function exportData(key){
 if(key==='flowCSV'){
 const cohort=new Set(rowsFor(st.cohort));
 const dec=x=>x===1?'Aprobada':x===0?'Rechazada':'Sin dato';
 csv('movimientos',[['Fila A2','Zona original','Zona normalizada','Impago 12m','v2.3','v2.4','Transición'],...all.map((r,i)=>cohort.has(r)?[i+2,r[0],area(r),r[4],dec(r[5]),dec(r[6]),transitions.find(t=>t[1]===r[5]&&t[2]===r[6])?.[0]]:null).filter(Boolean)]);
 }else if(key==='riskCSV')csv('riesgos',[['ID','Riesgo','Causa','Evento','Consecuencia','Afectados','Principio','Referencia','P','I','P × I','Categoría','Control','Tipo','Responsable','Vínculo A1','Códigos NIST A2','Políticas A2'],...D.risks.map((r,i)=>[...r,riskLinks(i).N.map(j=>D.profile[j][1]).join(', '),riskLinks(i).P.map(j=>D.policies[j][0].slice(0,3)).join(', ')])]);
 else csv('equidad',[['Dimensión','Grupo','Referencia','N grupo','N ref.','Aprob. v2.3','Aprob. ref v2.3','Razón v2.3','Aprob. v2.4','Aprob. ref v2.4','Razón v2.4'],...[clean,original,...pairDefs.slice(1).map((_,j)=>compare(j+1))].map((a,j)=>[j<2?'Zona '+(j?'original':'normalizada'):a.name,a.l,a.r,a.L.length,a.R.length,a.pre.x,a.pre.y,num(a.pre.ratio,6),a.post.x,a.post.y,num(a.post.ratio,6)])])
}
function minute(){
 save('Minuta_FinAndes_Grupo4.txt','FINANDES · MINUTA DE DISCUSIÓN · GRUPO 4\n'+new Date().toLocaleDateString('es-CL')+'\nCaso simulado. Este registro no autoriza el despliegue.\n\n'+questions.map(([t,q,f],i)=>{
 const n=note[i]||{};return `${i+1}. ${t} — ${q}\n${f}\nPostura: ${n.decision||'Pendiente de discusión'}\nArgumento o acuerdo: ${n.why||'Sin registrar'}\nResponsable y próximo paso: ${n.next||'Por definir'}`}).join('\n\n'))
}
const tour=[
 ['dictamen','El total esconde 187 cambios','Compara todas las solicitudes con las de la periferia. El saldo neto por sí solo no indica a quién beneficia la nueva versión.'],
 ['riesgos','El riesgo crítico R01','Aunque el modelo no recibe la comuna, otras señales permiten aproximarla. Ubica el riesgo de 25 puntos y abre el control MS 2.11.'],
 ['equidad','¿Qué cambia al corregir tres etiquetas?','Alterna entre zona original y normalizada. Las dos mediciones mantienen la razón bajo 0,80.'],
 ['equidad','Poner a prueba la métrica','Contrasta los tres escenarios. Uno eleva la razón restringiendo el acceso al crédito.'],
 ['gobierno','De la prueba al acta','El Comité de IA responde por el paso a producción. La Oficina de Gobernanza ejecuta el registro.'],
 ['comite','Cerrar la discusión','Mantener en validación y definir la evidencia necesaria antes de evaluar un piloto. Descarga la minuta.']];
function render(jump=false){
 frame();const view={dictamen:overview,equidad:lab,riesgos:riskView,gobierno:governance,comite:committee,archivo:archive};
 document.title='FinAndes · '+navigation.find(v=>v[0]===st.view)[1]+' · Grupo 4';
 $('main').innerHTML=`<div class="wrap">${view[st.view]()}</div>`;
 let el=$('tour');if(el)el.remove();
 if(st.step){
 let a=tour[st.step-1];document.body.insertAdjacentHTML('beforeend',`<aside id="tour"><div class="wrap between"><div><b>${st.step} / ${tour.length}　${a[1]}</b><span>${a[2]}</span></div><div class="flex">${st.step>1?btn('prev','Atrás','header-btn',''):''}${st.step<tour.length?btn('next','Siguiente','btn mint'):''}${btn('exit','Salir','header-btn','close')}</div></div></aside>`)}
 document.body.classList.toggle('touring',!!st.step);
 const current=document.querySelector('nav [aria-current]');
 if(current)current.parentElement.scrollLeft=Math.max(0,current.offsetLeft-30);
 if(jump){window.scrollTo(0,0);$('main').focus({preventScroll:true})}
}
function go(view,anchor='',force=false){
 if($('sheet').open)$('sheet').close();
 const change=st.view!==view;
 if(change||force)history.pushState({},'',`#${view}`);
 st.view=view;render(change||force);
 if(anchor)$(anchor)?.scrollIntoView({block:'start'});
}
function present(n){
 if(n<1||n>tour.length){st.step=0;render();return}
 st.step=n;
 if(n===1)st.cohort='total';
 if(n===2){st.level=0;st.risk=0}
 if(n===3){st.pair=0;st.raw=false}
 if(n===4){st.simulation=80;st.raw=false;st.pair=0}
 if(n===5){st.gov='raci';st.raci=4}
 if(n===6)st.issue=0;
 go(tour[n-1][0],n===4?'escenarios':'',true)
}
function route(){
 if($('sheet').open)$('sheet').close();
 st.step=0;
 let hash=location.hash.slice(1);
 if(hash==='avance-2'){hash='gobierno';st.gov='pol'}
 if(hash==='avance-1'){hash='riesgos';st.level=0;st.risk=0}
 st.view=navigation.some(v=>v[0]===hash)?hash:'dictamen';
 render(true)
}
document.addEventListener('click',ev=>{
 const f=ev.target.closest('[data-doc]');
 if(f&&typeof ADJUNTOS!=='undefined'){
 ev.preventDefault();const path=D.files[+f.dataset.doc][1];
 save(path.split('/').at(-1),Uint8Array.from(atob(ADJUNTOS[path]),c=>c.charCodeAt(0)),path.endsWith('xlsx')?'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet':'application/vnd.openxmlformats-officedocument.wordprocessingml.document');return}
 const a=ev.target.closest('a[href^="#"]');
 if(a&&a.hash!=='#main'&&!ev.ctrlKey&&!ev.metaKey){
 ev.preventDefault();st.step=0;go(a.hash.slice(1),'',true);return}
 const b=ev.target.closest('[data-do]');if(!b)return;
 const [key,v]=b.dataset.do.split(':'),n=+v;
 if(key==='close')return $('sheet').close();
 if(key==='metodo')return method();
 if(key==='flowdetail')return flowdetail();
 if(key.endsWith('CSV'))return exportData(key);
 if(key==='minute')return minute();
 if(key==='nist')return nistSheet(n);
 if(key==='full')return present(1);
 if(key==='next'||key==='prev'||key==='exit')return present(key==='next'?st.step+1:key==='prev'?st.step-1:0);
 if(key==='risk'){st.risk=n;const same=st.view==='riesgos'&&b.closest('.heat');if(!same)st.level=0;
 return go('riesgos',same&&innerWidth>920?'':'riesgoDetalle')}
 if(key==='counter')return go('equidad','escenarios');
 if(key==='debate'){st.issue=n;return go('comite')}
 if(key==='topic'){st.topic=v;return go('archivo')}
 if(key==='policy'){st.gov='pol';st.pol=n;return go('gobierno')}
 if(key==='role'){st.gov='raci';st.raci=n;return go('gobierno')}
 if(key==='fn'){st.gov='nist';st.fn=v;return go('gobierno')}
 if(navigation.some(a=>a[0]===key))return go(key);
 if(key==='level'){st.level=n;st.risk=D.risks.findIndex(r=>!n||r[11]===scores[n])}
 if(key==='cohort'||key==='gov')st[key]=v;
 if(key==='pair'||key==='issue')st[key]=n;
 if(key==='raw')st.raw=!!n;
 if(key==='resetSim')st.simulation=80;
 render();document.querySelector(`[data-do="${b.dataset.do}"]`)?.focus({preventScroll:true});
});
document.addEventListener('input',e=>{
 let el=e.target;
 if(el.id==='sim'){st.simulation=+el.value;$('target').textContent=num(st.simulation/100,2);$('scards').innerHTML=scenarios()}
 if(el.id==='search'){
 let count=0;document.querySelectorAll('#catalog details').forEach((x,i)=>{x.hidden=!norm(D.inventory[i].join(' ')).includes(norm(el.value));if(!x.hidden)count++});$('matches').textContent=count+' de 19 atributos'}
 if(el.dataset.note){
 note[st.issue]??={};note[st.issue][el.dataset.note]=el.value;
 try{localStorage.setItem('finandes-acta-4',JSON.stringify(note));$('saveMsg').textContent='Guardado en este navegador. Descarga la minuta para compartirla.'}catch{$('saveMsg').textContent='Solo en memoria. Descarga la minuta antes de cerrar.'}}
});
document.addEventListener('keydown',e=>{
 if(!st.step||$('sheet').open||e.target.matches('input,textarea,select'))return;
 if(e.key==='ArrowRight'&&st.step<tour.length)present(st.step+1);
 if(e.key==='ArrowLeft'&&st.step>1)present(st.step-1);
 if(e.key==='Escape')present(0)
});
window.addEventListener('popstate',route);
route();


