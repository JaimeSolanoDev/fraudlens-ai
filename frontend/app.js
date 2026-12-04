'use strict';
const $ = id => document.getElementById(id);
const num = x => Number(x).toLocaleString('es-CO');
const pct = x => Number.isFinite(Number(x)) && x !== null ? (Number(x)*100).toLocaleString('es-CO',{minimumFractionDigits:2,maximumFractionDigits:2})+'%' : '—';
const money = x => '$ '+Math.round(x).toLocaleString('es-CO');
const score = x => Number.isFinite(Number(x)) ? Number(x).toPrecision(16) : '—';
let metrics = null, scanRows = [], scanPage = 0, alertPage = 0, alertRows = [], alertTotal = 0, requestCounter = 0, selectedFile = null;
const PAGE = 50;
let scanBusy=false, scanThreshold=null, activeBin=null, scanStarted=0;
let platformMode=null, demoBusy=false, approvedFile=null;
async function api(url, options) {
  const response = await fetch(url,options);
  let data;
  try { data = await response.json(); } catch { throw new Error('Respuesta inválida del servidor.'); }
  if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'No fue posible completar la solicitud.');
  return data;
}
function el(tag, text, className) { const node = document.createElement(tag); if(text!==undefined) node.textContent=text; if(className) node.className=className; return node; }
function fillKpis(id, pairs) { $(id).replaceChildren(...pairs.map(([label,value])=>{const card=el('article');card.append(el('small',label),el('strong',value));return card;})); }
function bars(id,pairs) { $(id).replaceChildren(...pairs.map(([label,value,width])=>{const item=el('div');const heading=el('div',undefined,'bar-label');heading.append(el('span',label),el('span',value));const track=el('div',undefined,'bar-track');const fill=el('div',undefined,'bar-fill');fill.style.width=Math.max(0,Math.min(100,width||0))+'%';track.append(fill);item.append(heading,track);return item;})); }
function showMessage(id,text,error=false){const n=$(id);n.hidden=!text;n.textContent=text;n.classList.toggle('error',error);}
function tableRows(id, rows, scanner=false){const tbody=$(id);tbody.replaceChildren();if(!rows.length){const tr=el('tr'),td=el('td','No hay registros para este filtro.','muted');td.colSpan=scanner?5:4;tr.append(td);tbody.append(tr);return;}for(const row of rows){const tr=el('tr');const status=scanner?row.Estado:row.Resultado;tr.append(el('td','TRX-'+String(row.Transaccion).padStart(5,'0')),el('td',Number(row.Amount).toLocaleString('es-CO',{maximumFractionDigits:2})),el('td',score(row.Risk_Score)),el('td',status, row.Prediction===1||status==='Fraude no detectado'?'risk':'ok'));if(scanner){const td=el('td');const button=el('button','Inspeccionar ↗','button secondary compact inspect-button');button.type='button';button.addEventListener('click',()=>openInspector(row));td.append(button);tr.append(td);}tbody.append(tr);}}
function download(name,content,type='text/csv;charset=utf-8'){const url=URL.createObjectURL(new Blob([content],{type}));const a=el('a');a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);}
function csv(rows){if(!rows.length)return '';const keys=Object.keys(rows[0]);const quote=v=>'"'+String(v??'').replaceAll('"','""')+'"';return [keys.map(quote).join(','),...rows.map(r=>keys.map(k=>quote(r[k])).join(','))].join('\r\n');}
async function loadOverview(){try{const data=await api('/api/overview');metrics=data.metrics;const m=metrics;$('connection').className='connection ready';$('connection').lastChild.textContent=' API conectada';fillKpis('kpis',[['TRANSACCIONES',num(m.Transacciones_evaluadas)],['PRECISIÓN',pct(m.Precision)],['FRAUDES DETECTADOS',num(m.Fraudes_detectados)],['FALSAS ALERTAS',num(m.Falsas_alertas)]]);$('recall').textContent=pct(m.Recall);$('donut').style.setProperty('--recall',m.Recall*100+'%');$('detected').textContent=num(m.Fraudes_detectados);$('missed').textContent=num(m.Fraudes_no_detectados);bars('metric-bars',[['Precisión',m.Precision],['Recall',m.Recall],['F1-Score',m.F1],['ROC-AUC',m.ROC_AUC],['Average Precision',m.Average_Precision]].map(([k,v])=>[k,pct(v),v*100]));$('model-name').textContent=m.Modelo;$('threshold').textContent=score(m.Umbral);$('matrix').replaceChildren(...[['Legítimas correctas',m.Legitimas_correctas],['Falsas alertas',m.Falsas_alertas],['Fraudes omitidos',m.Fraudes_no_detectados],['Fraudes detectados',m.Fraudes_detectados]].map(([k,v])=>{const n=el('div');n.append(el('small',k),el('strong',num(v)));return n;}));$('model-rows').replaceChildren(...data.model_comparison.map(r=>{const tr=el('tr');tr.append(el('td',r.Modelo),el('td',pct(r.Precision)),el('td',pct(r.Recall)),el('td',pct(r.F1)));return tr;}));simulate();}catch(e){$('connection').className='connection failed';$('connection').lastChild.textContent=' Reportes no disponibles';showMessage('overview-error',e.message+' Verifica los reportes del proyecto y recarga la página.',true);}}
function setFile(file){if(scanBusy || (platformMode!=='local-demo' && !(platformMode==='public-demo' && file===approvedFile && file)))return;selectedFile=file||null;$('scan-activity').hidden=true;$('file-name').textContent=file?file.name:'Hasta 50.000 filas / 24 MB';$('scan-results').hidden=true;scanRows=[];showMessage('scan-message','');}
$('csv-file').addEventListener('change',e=>setFile(e.target.files[0]));
for(const event of ['dragenter','dragover']) $('dropzone').addEventListener(event,e=>{e.preventDefault();$('dropzone').classList.add('drag');});
for(const event of ['dragleave','drop']) $('dropzone').addEventListener(event,e=>{e.preventDefault();$('dropzone').classList.remove('drag');if(event==='drop')setFile(e.dataTransfer.files[0]);});
$('upload-form').addEventListener('submit',async e=>{e.preventDefault();if(scanBusy||!platformMode)return;if(platformMode==='public-demo' && (!approvedFile || selectedFile!==approvedFile)){showMessage('scan-message','Usa el CSV autorizado de demostración.',true);return;}if(!selectedFile){showMessage('scan-message','Selecciona un archivo CSV.',true);return;}if(!selectedFile.name.toLowerCase().endsWith('.csv')||selectedFile.size>24*1024*1024){showMessage('scan-message','Selecciona un CSV de hasta 24 MB.',true);return;}const button=$('analyze');scanBusy=true;startActivity();button.disabled=true;$('csv-file').disabled=true;$('demo-run').disabled=true;$('scan-results').hidden=true;showMessage('scan-message','Procesando transacciones con el modelo…');const file=selectedFile;try{const form=new FormData();form.append('file',file);const result=await api('/api/predict',{method:'POST',body:form});if(selectedFile!==file)return;scanRows=result.rows.sort((a,b)=>b.Risk_Score-a.Risk_Score);scanThreshold=result.threshold;activeBin=null;renderHistogram();scanPage=0;$('scan-filter').value='all';fillKpis('scan-kpis',[['PROCESADAS',num(result.total)],['SIN ALERTA',num(result.total-result.alerts)],['SOSPECHOSAS',num(result.alerts)],['TASA DE ALERTAS',pct(result.alerts/result.total)]]);$('scan-results').hidden=false;showMessage('scan-message',`Análisis completado · ${result.model} · umbral ${score(result.threshold)}. Las alertas no son fraudes confirmados.`);renderScan();animateScanKpis(result);finishActivity(true,result.total);}catch(e){if(selectedFile===file){showMessage('scan-message',e.message,true);finishActivity(false);}}finally{scanBusy=false;button.disabled=platformMode!=='local-demo';$('csv-file').disabled=platformMode!=='local-demo';$('demo-run').disabled=demoBusy||platformMode!=='public-demo';$('upload-form').setAttribute('aria-busy','false');$('dropzone').classList.remove('scanning');}});
function filteredScan(){const filter=$('scan-filter').value;return filter==='all'?scanRows:scanRows.filter(r=>String(r.Prediction)===filter);}
function renderScan(){const rows=filteredScan(), start=scanPage*PAGE;tableRows('scan-rows',rows.slice(start,start+PAGE),true);$('scan-count').textContent=rows.length?`${num(start+1)}–${num(Math.min(start+PAGE,rows.length))} de ${num(rows.length)}`:'0 registros';$('scan-prev').disabled=scanPage===0;$('scan-next').disabled=start+PAGE>=rows.length;$('scan-download').disabled=!rows.length;}
$('scan-filter').addEventListener('change',()=>{scanPage=0;renderScan();});$('scan-prev').addEventListener('click',()=>{scanPage--;renderScan();});$('scan-next').addEventListener('click',()=>{scanPage++;renderScan();});$('scan-download').addEventListener('click',()=>openExport('scanner'));
async function loadAlerts(){const id=++requestCounter;alertRows=[];$('alert-message').textContent='Cargando operaciones…';$('alert-prev').disabled=true;$('alert-next').disabled=true;$('alert-download').disabled=true;try{const data=await api('/api/alerts?'+new URLSearchParams({status:$('alert-filter').value,limit:PAGE,offset:alertPage*PAGE}));if(id!==requestCounter)return;alertRows=data.rows;alertTotal=data.total;tableRows('alert-rows',alertRows);$('alert-message').textContent='Predicciones históricas. Puntuaciones no calibradas.';$('alert-count').textContent=alertTotal?`${num(alertPage*PAGE+1)}–${num(Math.min((alertPage+1)*PAGE,alertTotal))} de ${num(alertTotal)}`:'0 registros';$('alert-prev').disabled=alertPage===0;$('alert-next').disabled=(alertPage+1)*PAGE>=alertTotal;$('alert-download').disabled=!alertRows.length;}catch(e){if(id!==requestCounter)return;$('alert-message').textContent=e.message;$('alert-rows').replaceChildren();$('alert-count').textContent='';}}
$('alert-filter').addEventListener('change',()=>{alertPage=0;loadAlerts();});$('alert-prev').addEventListener('click',()=>{alertPage--;loadAlerts();});$('alert-next').addEventListener('click',()=>{alertPage++;loadAlerts();});$('alert-download').addEventListener('click',()=>openExport('alerts'));
$('metrics-download').addEventListener('click',()=>{if(metrics)download('fraudlens_metricas.json',JSON.stringify(metrics,null,2),'application/json');});
function inputNumber(id){const x=Number($(id).value);return Number.isFinite(x)?Math.max(0,Math.min(1e11,x)):0;}
function simulate(){const effect=Number($('effectiveness').value)/100;$('effect-label').textContent=Math.round(effect*100)+'%';if(!metrics)return;const tp=metrics.Fraudes_detectados,fn=metrics.Fraudes_no_detectados,fp=metrics.Falsas_alertas,loss=inputNumber('loss'),review=inputNumber('review'),cost=inputNumber('implementation');const before=(tp+fn)*loss;const after=(fn+tp*(1-effect))*loss+(tp+fp)*review+cost;const benefit=before-after;$('before').textContent=money(before);$('after').textContent=money(after);$('benefit').textContent=money(benefit);$('benefit').style.color=benefit<0?'var(--red)':'var(--gold-light)';const max=Math.max(before,after,1);bars('cost-bars',[['Sin detección',money(before),before/max*100],['Con detección',money(after),after/max*100]]);}
for(const id of ['loss','review','implementation','effectiveness']) $(id).addEventListener('input',simulate);
$('menu-toggle').addEventListener('click',()=>{const open=$('nav').classList.toggle('open');$('menu-toggle').setAttribute('aria-expanded',String(open));});
$('nav').addEventListener('click',e=>{if(e.target.tagName==='A'){$('nav').classList.remove('open');$('menu-toggle').setAttribute('aria-expanded','false');}});
$('evaluation-image').addEventListener('error',()=>{$('evaluation-image').alt='Imagen no disponible. Ejecuta evaluacion_final.py para generarla.';});
// The server, not a query parameter or the browser, decides the operating mode.
async function configureMode(){
  $('mode-retry').hidden=true;showMessage('mode-status','Verificando el modo de la plataforma…');
  try{
    const health=await api('/api/health');
    if(!['local-demo','public-demo'].includes(health.mode))throw new Error('Modo de plataforma desconocido.');
    platformMode=health.mode;
    const isPublic=platformMode==='public-demo';
    $('hero-mode').textContent=isPublic?'DEMO PÚBLICA':'PROTOTIPO LOCAL';
    $('scanner-mode').textContent=isPublic?'DEMO PÚBLICA':'INFERENCIA LOCAL';
    $('hero-scanner').textContent=isPublic?'Probar demostración ↗':'Analizar transacciones';
    $('dropzone').hidden=isPublic;$('csv-file').disabled=isPublic;
    $('analyze').hidden=isPublic;$('analyze').disabled=isPublic;
    $('demo-panel').hidden=!isPublic;$('demo-run').disabled=!isPublic;
    $('scanner-description').textContent=isPublic?'Experimenta con el archivo autorizado y explora las señales del modelo.':'Carga un CSV compatible con la transformación original V1–V28 del modelo. No uses datos bancarios confidenciales.';
    $('scanner-privacy').textContent=isPublic?'Puntuaciones no calibradas. Las alertas requieren revisión humana. Esta es una demostración experimental, no un servicio bancario.':'Puntuaciones no calibradas. Las alertas requieren revisión humana. Los archivos se procesan localmente y esta API no los guarda.';
    showMessage('mode-status','');
  }catch(e){
    platformMode=null;showMessage('mode-status','No se pudo verificar el modo. El escáner permanece deshabilitado.',true);$('mode-retry').hidden=false;
  }
}
$('mode-retry').addEventListener('click',configureMode);
$('demo-run').addEventListener('click',async()=>{
  if(platformMode!=='public-demo'||scanBusy||demoBusy)return;
  demoBusy=true;$('demo-run').disabled=true;
  showMessage('scan-message','Cargando CSV autorizado…');
  try{
    const response=await fetch('/api/demo-file',{cache:'no-store'});
    if(!response.ok){let detail;try{detail=(await response.json()).detail;}catch{}throw new Error(typeof detail==='string'?detail:'Archivo de demostración no disponible.');}
    const blob=await response.blob();
    if(!blob.size||blob.size>512*1024)throw new Error('Archivo de demostración inválido.');
    approvedFile=new File([blob],'transacciones_demo.csv',{type:'text/csv'});
    setFile(approvedFile);
    // Dispatch the existing pipeline, including its animation, inspector and export state.
    $('upload-form').requestSubmit();
  }catch(e){showMessage('scan-message',e.message,true);}
  finally{demoBusy=false;$('demo-run').disabled=scanBusy||platformMode!=='public-demo';}
});
configureMode();loadOverview();loadAlerts();
// Animaciones opcionales. Si los CDN no cargan, la interfaz sigue funcionando.
if(!matchMedia('(prefers-reduced-motion: reduce)').matches){
  if(window.gsap && window.ScrollTrigger){gsap.registerPlugin(ScrollTrigger);gsap.from('.hero-copy > *',{y:20,opacity:0,duration:.85,stagger:.13,ease:'power2.out'});gsap.from('.hero-art',{opacity:0,scale:.97,duration:1.2,ease:'power2.out'});document.querySelectorAll('.reveal').forEach(n=>gsap.from(n,{y:22,opacity:0,duration:.7,ease:'power2.out',scrollTrigger:{trigger:n,start:'top 90%',once:true}}));}
  if(window.Lenis){const lenis=new Lenis({duration:1.05,smoothWheel:true});if(window.gsap && window.ScrollTrigger){lenis.on('scroll',ScrollTrigger.update);gsap.ticker.add(t=>lenis.raf(t*1000));gsap.ticker.lagSmoothing(0);}else{const raf=t=>{lenis.raf(t);requestAnimationFrame(raf);};requestAnimationFrame(raf);}document.querySelectorAll('a[href^="#"]').forEach(a=>a.addEventListener('click',e=>{const target=document.querySelector(a.getAttribute('href'));if(target){e.preventDefault();lenis.scrollTo(target,{offset:-($('nav').closest('header').getBoundingClientRect().height+24)});history.replaceState(null,'',a.getAttribute('href'));}}));}
}

// Report center: the API generates each document from its original source.
let exportSource = '', previewUrl = null, exportBusy = false, exportGeneration=0;
function clearPreview(){if(previewUrl)URL.revokeObjectURL(previewUrl);previewUrl=null;$('export-preview').removeAttribute('src');$('export-preview').hidden=true;$('export-save').hidden=true;}
function refreshExport(){clearPreview();showMessage('export-message','');const pdf=$('export-format').value==='pdf';$('export-generate').textContent=pdf?'Generar vista previa':'Descargar archivo ↓';$('export-note').textContent=exportSource==='impact'?'Escenario hipotético en COP; no representa ahorros comprobados.':pdf?'PDF: resumen del alcance completo y hasta 200 registros de detalle. Excel y CSV incluyen todos los registros seleccionados.':'El archivo incluye todos los registros del alcance seleccionado.';if(platformMode==='public-demo'&&exportSource!=='impact')$('export-note').textContent='Modo público: hasta 500 filas por informe; PDF muestra hasta 200 filas de detalle. Para grandes conjuntos históricos, selecciona Página actual.';}
function openExport(source){exportSource=source;exportGeneration++;$('export-format').value='pdf';$('export-scope').value=platformMode==='public-demo'&&source==='alerts'?'page':'filtered';$('scope-label').hidden=source==='impact';$('export-scope').hidden=source==='impact';$('export-context').textContent={scanner:'Resultados del último archivo analizado',alerts:'Registro histórico de operaciones',impact:'Simulación de impacto económico'}[source];refreshExport();$('export-dialog').showModal();}
$('impact-download').addEventListener('click',()=>openExport('impact'));
$('export-close').addEventListener('click',()=>$('export-dialog').close());
$('export-dialog').addEventListener('close',()=>{exportGeneration++;clearPreview();});
for(const id of ['export-format','export-scope'])$(id).addEventListener('change',refreshExport);
$('export-save').addEventListener('click',()=>{if(!previewUrl)return;const a=el('a');a.href=previewUrl;a.download=`fraudlens_${exportSource}.pdf`;document.body.append(a);a.click();a.remove();});
$('export-generate').addEventListener('click',async()=>{if(exportBusy)return;const generation=exportGeneration;const source=exportSource, format=$('export-format').value;const form=new FormData();form.append('source',source);form.append('format',format);form.append('scope',$('export-scope').value);if(source==='scanner'){if(!selectedFile)return;form.append('file',selectedFile);form.append('status',$('scan-filter').value);form.append('offset',String(scanPage*PAGE));}else if(source==='alerts'){form.append('status',$('alert-filter').value);form.append('offset',String(alertPage*PAGE));}else{for(const id of ['loss','review','implementation','effectiveness'])form.append(id,String(inputNumber(id)));}clearPreview();exportBusy=true;for(const id of ['export-generate','export-format','export-scope'])$(id).disabled=true;showMessage('export-message','Generando informe…');try{const response=await fetch('/api/export',{method:'POST',body:form});if(!response.ok){const data=await response.json();throw new Error(typeof data.detail==='string'?data.detail:'No se pudo generar el informe.');}const blob=await response.blob();if(generation!==exportGeneration)return;if(format==='pdf'){previewUrl=URL.createObjectURL(blob);$('export-preview').src=previewUrl;$('export-preview').hidden=false;$('export-save').hidden=false;showMessage('export-message','Informe preparado. Puedes revisarlo o descargarlo.');}else{download(`fraudlens_${source}.${format}`,blob,blob.type);showMessage('export-message','Archivo generado. Revisa las descargas del navegador.');}}catch(e){if(generation===exportGeneration)showMessage('export-message',e.message,true);}finally{exportBusy=false;for(const id of ['export-generate','export-format','export-scope'])$(id).disabled=false;}});

// Risk Inspector: no se guardan los archivos ni se alteran las predicciones.
let inspectorGeneration=0, inspection=null;
const precise = x => Number(x).toPrecision(10);
const signed = x => (x>0?'+':'')+Number(x).toExponential(4);
function renderInspector(){
  if(!inspection)return;
  const effects=inspection.effects, max=Math.max(...effects.map(e=>Math.abs(e.delta)),1e-15);
  const limit=Number($('inspector-limit').value);
  $('inspector-bars').replaceChildren(...effects.slice(0,limit).map(e=>{
    const item=el('div',undefined,'inspector-effect');
    const label=el('div',undefined,'bar-label');label.append(el('strong',e.variable),el('span',signed(e.delta),e.delta>0?'effect-positive':e.delta<0?'effect-negative':'muted'));
    const track=el('div',undefined,'sensitivity-track');const fill=el('span',undefined,e.delta>=0?'positive':'negative');
    fill.style.width=(Math.abs(e.delta)/max*50)+'%';track.append(fill);item.append(label,track);return item;
  }));
  $('inspector-rows').replaceChildren(...effects.map(e=>{const tr=el('tr');tr.append(el('td',e.variable),el('td',precise(e.original)),el('td',precise(e.reference)),el('td',score(e.alternative_score)),el('td',signed(e.delta)),el('td',e.changes_alert?'Sí':'No',e.changes_alert?'risk':'muted'));return tr;}));
}
async function openInspector(row){
  if(!selectedFile)return;
  const generation=++inspectorGeneration, file=selectedFile;
  inspection=null;$('inspector-content').hidden=true;$('inspector-limit').value='8';
  $('inspector-context').textContent='TRX-'+String(row.Transaccion).padStart(5,'0')+' · Fila original del CSV';
  showMessage('inspector-message','Calculando sensibilidad con el modelo…');
  $('inspector-dialog').showModal();
  try{
    const form=new FormData();form.append('file',file);form.append('transaction',String(row.Transaccion));
    const result=await api('/api/explain',{method:'POST',body:form});
    if(generation!==inspectorGeneration)return;
    if(Math.abs(result.score-row.Risk_Score)>1e-10 || result.prediction!==row.Prediction)throw new Error('El modelo cambió. Ejecuta el escáner nuevamente.');
    inspection=result;
    $('inspector-context').textContent='TRX-'+String(row.Transaccion).padStart(5,'0')+' · Fila original del CSV · '+result.model;
    fillKpis('inspector-kpis',[['PUNTUACIÓN ORIGINAL',score(result.score)],['UMBRAL',score(result.threshold)],['DECISIÓN',result.prediction?'Sospechosa':'Sin alerta']]);
    renderInspector();$('inspector-content').hidden=false;showMessage('inspector-message','');
  }catch(e){if(generation===inspectorGeneration)showMessage('inspector-message',e.message,true);}
}
$('inspector-close').addEventListener('click',()=>$('inspector-dialog').close());
$('inspector-dialog').addEventListener('close',()=>{inspectorGeneration++;inspection=null;});
$('inspector-limit').addEventListener('change',renderInspector);

// Graphite Gold 3.3: animations follow actual request lifecycle.
function startActivity(){
 scanStarted=performance.now();const n=$('scan-activity');n.hidden=false;n.dataset.state='busy';$('activity-label').textContent='INFERENCIA / EN CURSO';$('activity-title').textContent='Analizando señales.';$('activity-detail').textContent='Esperando respuesta del modelo.';$('activity-time').textContent='Procesamiento en curso · duración aún desconocida';$('upload-form').setAttribute('aria-busy','true');$('dropzone').classList.add('scanning');
}
function finishActivity(success,total=0){
 const n=$('scan-activity');n.dataset.state=success?'complete':'failed';$('activity-label').textContent=success?'INFERENCIA / COMPLETADA':'INFERENCIA / NO COMPLETADA';$('activity-title').textContent=success?'Análisis finalizado.':'No se completó el análisis.';$('activity-detail').textContent=success?num(total)+' transacciones procesadas por el modelo.':'Revisa el mensaje de error y vuelve a intentarlo.';$('activity-time').textContent='Tiempo de solicitud: '+((performance.now()-scanStarted)/1000).toLocaleString('es-CO',{maximumFractionDigits:2})+' s (incluye transferencia y respuesta)';
}
function animateScanKpis(result){
 if(matchMedia('(prefers-reduced-motion: reduce)').matches||!window.gsap)return;
 const nodes=$('scan-kpis').querySelectorAll('strong');
 const targets=[result.total,result.total-result.alerts,result.alerts,result.alerts/result.total*100];
 nodes.forEach((node,i)=>{const v={n:0};gsap.to(v,{n:targets[i],duration:.55,ease:'power2.out',onUpdate:()=>{if(!node.isConnected)return;node.textContent=i===3?pct(v.n/100):num(Math.round(v.n));}});});
}
function histogramBins(rows){
 const bins=Array.from({length:10},(_,i)=>({lo:i/10,hi:(i+1)/10,count:0,alerts:0}));
 for(const row of rows){const x=Number(row.Risk_Score);if(!Number.isFinite(x)||x<0||x>1)continue;const i=Math.min(9,Math.floor(x*10));bins[i].count++;bins[i].alerts+=Number(row.Prediction===1);}
 return bins;
}
function binLabel(bin,i){return '['+bin.lo.toFixed(1).replace('.',',')+'; '+bin.hi.toFixed(1).replace('.',',')+(i===9?']':')');}
function renderHistogram(){
 const bins=histogramBins(scanRows), log=$('score-scale').value==='log', transform=n=>log?Math.log1p(n):n, max=Math.max(...bins.map(b=>transform(b.count)),1);
 const flagged=scanRows.reduce((n,r)=>n+Number(r.Prediction===1),0);
 $('score-summary').replaceChildren(el('span','Umbral fijo: '+score(scanThreshold)),el('span',num(flagged)+' alertas / '+num(scanRows.length)+' operaciones'));
 if(activeBin===null)activeBin=bins.reduce((best,b,i)=>b.count>bins[best].count?i:best,0);
 const buttons=bins.map((b,i)=>{const button=el('button',undefined,'hist-bin');button.type='button';button.setAttribute('aria-label',binLabel(b,i)+': '+num(b.count)+' transacciones, '+num(b.alerts)+' alertas');button.setAttribute('aria-pressed',String(i===activeBin));const track=el('span',undefined,'hist-track');const bar=el('span',undefined,'hist-bar');bar.style.height=(transform(b.count)/max*100)+'%';track.append(bar);button.append(el('span',num(b.count),'hist-count'),track,el('span',b.lo.toFixed(1).replace('.',','),'hist-label'));button.title=binLabel(b,i)+' · '+num(b.count)+' operaciones';button.addEventListener('click',()=>{activeBin=i;for(const [j,other] of buttons.entries())other.setAttribute('aria-pressed',String(i===j));showBin(bins);});return button;});
 $('score-histogram').replaceChildren(...buttons);showBin(bins);
}
function showBin(bins){const b=bins[activeBin];$('score-detail').textContent='Intervalo '+binLabel(b,activeBin)+' · '+num(b.count)+' transacciones · '+pct(b.count/Math.max(1,scanRows.length))+' del archivo · '+num(b.alerts)+' alertas.';}
$('score-scale').addEventListener('change',renderHistogram);
// Navigation indicator uses actual scroll position, not URL hash.
const navLinks=[...document.querySelectorAll('#nav a')];
let navQueued=false;
function updateReading(){navQueued=false;const header=document.querySelector('.topbar');const edge=header.getBoundingClientRect().bottom+100;let current=null;for(const a of navLinks){const section=document.querySelector(a.getAttribute('href'));if(section.getBoundingClientRect().top<=edge)current=a;}for(const a of navLinks){const selected=a===current;a.classList.toggle('active',selected);if(selected)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current');}const max=document.documentElement.scrollHeight-innerHeight;$('reading-progress').style.transform='scaleX('+(max>0?Math.min(1,Math.max(0,scrollY/max)):0)+')';}
function scheduleReading(){if(!navQueued){navQueued=true;requestAnimationFrame(updateReading);}}
addEventListener('scroll',scheduleReading,{passive:true});addEventListener('resize',scheduleReading);scheduleReading();
