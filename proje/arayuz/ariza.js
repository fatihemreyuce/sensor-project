'use strict';
const FAULT=JSON.parse(document.getElementById('failure-data').textContent), FS=FAULT.summary;
const failureUI={mode:'baseline',condition:0,trial:0,region:0,x:50,y:50};
const failRows=new Map(),baseRows=new Map();
for(const row of FAULT.records)failRows.set([row[0],row[1],row[2],row[3],row[4]].join(':'),row);
for(const row of FAULT.baseline_records)baseRows.set(row[0]+':'+row[1],row);
function unpackFailure(row,c){
 const failed=row[5],alive=Array(50).fill(true);for(const id of failed)alive[id-1]=false;
 return {scenario_id:row.slice(0,5).join(':'),alive,failed_ids:failed,alive_count:50-failed.length,geometric_pct:row[6],effective_pct:row[7],R_sink_pct:row[8],R_alive_pct:row[9],reachable:row[8]/2,component_count:row[10],articulation_sensor_ids:row[11],sink_is_articulation:row[12],articulation_count:row[11].length+Number(row[12]),sink_critical_sensor_ids:row[13],edge_count:row[14],mean_hops:row[15],max_hops:row[16],hops:row[17],parents:row[18],shortest_path_counts:row[19]};
}
window.failureAtlas={
 mode:()=>failureUI.mode,
 damage:()=>({x:failureUI.x,y:failureUI.y,radius:FS.protocol.regional_radii_m[failureUI.region]}),
 state(c){
  if(failureUI.mode==='baseline'){
   if(ui.rc===28 && (c.family==='random'||c.family==='seeded_transform'))return unpackFailure(baseRows.get(methods.indexOf(c.method)+':'+c.seed),c);
   return c.states[String(ui.rc)];
  }
  const kind=failureUI.mode==='random'?0:1,condition=kind===0?failureUI.condition:failureUI.region;
  const trial=kind===0?failureUI.trial:FS.centers.findIndex(([x,y])=>x===failureUI.x&&y===failureUI.y);
  const row=failRows.get([methods.indexOf(c.method),c.seed,kind,condition,trial].join(':'));
  if(!row)throw Error('Arıza kaydı bulunamadı');return unpackFailure(row,c);
 }
};
function ciText(v){return v?'['+fmt(v[0])+', '+fmt(v[1])+']':'—';}
function pText(v){return v<.0001?'<0,0001':fmt(v,4);}
function inferenceTable(){
 const metric=$('contrast-metric').value;
 $('contrasts').innerHTML=FS.comparisons.filter(r=>r.metric===metric).map(r=>`<tr><td>${DATA.methods[r.method_a]} − ${DATA.methods[r.method_b]}</td><td>${fmt(r.mean_difference_pp)}</td><td>${ciText(r.ci95_bootstrap)}</td><td>${fmt(r.hedges_gz)}</td><td>${ciText(r.hedges_gz_ci95)}</td><td>${pText(r.p_holm)}</td></tr>`).join('');
 $('graph-summary').innerHTML=methods.map(m=>{const s=FS.baseline_summary[m];return `<tr><td>${DATA.methods[m]}</td><td>${fmt(s.edge_count.mean)} ± ${fmt(s.edge_count.std)}</td><td>${fmt(s.component_count.mean)} ± ${fmt(s.component_count.std)}</td><td>${Math.round(s.fully_connected_alive.mean*100)}/100</td><td>${fmt(s.mean_hops.mean)} ± ${fmt(s.mean_hops.std)}</td></tr>`;}).join('');
}
function failureSummaryOptions(){const kind=$('failure-summary-kind').value;const options=kind==='random'?['p=0,05','p=0,10','p=0,20']:['Rf=15 m · 25 merkez','Rf=25 m · 25 merkez'];$('failure-summary-condition').innerHTML=options.map((v,i)=>`<option value="${i}">${v}</option>`).join('');failureSummaryTable();}
function failureSummaryTable(){
 const kind=$('failure-summary-kind').value,condition=$('failure-summary-condition').value;
 $('failure-summary').innerHTML=methods.map(m=>{const s=FS.failure_summary[kind][m][condition];return `<tr><td>${DATA.methods[m]}</td><td>${s.C_area_pct.n} / ${s.C_area_pct.clusters}</td><td>%${fmt(s.C_area_pct.mean)}</td><td>${ciText(s.C_area_pct.ci95)}</td><td>%${fmt(s.R_sink_pct.mean)}</td><td>%${fmt(s.R_alive_pct.mean)}</td><td>%${fmt(s.C_eff_pct.mean)}</td><td>${ciText(s.C_eff_pct.ci95)}</td><td>${fmt(s.component_count.mean)}</td><td>${fmt(s.articulation_count.mean)}</td></tr>`;}).join('');
}
const oldRender=render;
render=function(){
 if(failureUI.mode!=='baseline'){ui.rc=28;if(ui.method!=='random')ui.family='seeded_transform';}
 oldRender();const s=getState();
 $('failure-mode').value=failureUI.mode;$('radius').disabled=failureUI.mode!=='baseline';$('family').disabled=failureUI.mode!=='baseline';
 for(const id of ['failure-p-label','failure-trial-label'])$(id).hidden=failureUI.mode!=='random';
 for(const id of ['damage-radius-label','damage-x-label','damage-y-label'])$(id).hidden=failureUI.mode!=='regional';
 $('failure-p').value=failureUI.condition;$('failure-trial').value=failureUI.trial;$('damage-radius').value=failureUI.region;$('damage-x').value=failureUI.x;$('damage-y').value=failureUI.y;
 $('failed-metric').textContent=s.failed_ids?s.failed_ids.length:0;$('alive-metric').textContent=s.alive_count??50;
 $('alive-ratio-metric').textContent=s.R_alive_pct===null?'Tanımsız':pct(s.R_alive_pct??(s.reachable*2));
 $('ap-metric').textContent=s.articulation_count??'—';
 $('critical-list').textContent=s.sink_critical_sensor_ids?'Sink’e kritik sensörler: '+(s.sink_critical_sensor_ids.join(', ')||'yok')+(s.sink_is_articulation?' · Sink, grafın articulation düğümüdür; çalışır durumdadır.':''):'AP bilgisi rc=28 m’deki 100 seedli temel yerleşimler için kayıtlıdır.';
 const failed=s.failed_ids||[];$('failed-list').textContent='Arızalı kimlikler: '+(failed.join(', ')||'yok');
 $('dead-legend').hidden=!failed.length;$('critical-legend').hidden=!s.sink_critical_sensor_ids?.length;
 const condition=failureUI.mode==='baseline'?'Arızasız referans. rc=28 m temel koşuldur; farklı rc seçimi ayrı menzil duyarlılığıdır.':failureUI.mode==='random'?`p=${fmt(FS.protocol.random_failure_probabilities[failureUI.condition])}; tekrar ${failureUI.trial+1}/10. Arızalı sayı sabit değildir. Arıza koşullarında rc=28 m korunur.`:`Rf=${FS.protocol.regional_radii_m[failureUI.region]} m; merkez (${fmt(failureUI.x,1)}, ${fmt(failureUI.y,1)}). Hasar alanı sink’i kapsasa bile sink çalışır kalır.`;
 $('failure-condition-note').textContent=condition;$('plot-subtitle').textContent+=' · '+(failureUI.mode==='baseline'?'referans':failureUI.mode==='random'?'rastgele arıza':'bölgesel arıza');
 if(failureUI.mode!=='baseline')$('plot-note').textContent+=' Arızalı sensörler graf ve kapsama dışında; gri çarpı yalnız eski konumu gösterir.';
};
function failureChange(){stop();ui.step=null;ui.node=null;render();}
$('failure-mode').onchange=e=>{failureUI.mode=e.target.value;failureChange();};
for(let i=0;i<10;i++){const o=document.createElement('option');o.value=i;o.textContent='Tekrar '+(i+1);$('failure-trial').append(o);}
for(const id of ['damage-x','damage-y'])for(const n of FS.protocol.regional_center_axis_m){const o=document.createElement('option');o.value=n;o.textContent=fmt(n,1)+' m';$(id).append(o);}
for(const [id,key]of [['failure-p','condition'],['failure-trial','trial'],['damage-radius','region'],['damage-x','x'],['damage-y','y']])$(id).onchange=e=>{failureUI[key]=Number(e.target.value);failureChange();};
$('contrast-metric').onchange=inferenceTable;$('failure-summary-kind').onchange=failureSummaryOptions;$('failure-summary-condition').onchange=failureSummaryTable;
const oldReset=$('reset').onclick;$('reset').onclick=()=>{failureUI.mode='baseline';oldReset();};const oldExample=$('example').onclick;$('example').onclick=()=>{failureUI.mode='baseline';oldExample();};
const oldCsv=$('csv').onclick;$('csv').onclick=()=>{
 if(failureUI.mode==='baseline'){oldCsv();return;}const c=getCase(),s=getState();let text='\uFEFFid,type,x_m,y_m,alive,reachable,hops,parent_id,critical_to_sink\r\n';
 [...c.points,[50,50]].forEach(([x,y],i)=>{text+=[i+1,i===50?'sink':'sensor',x,y,i===50||s.alive[i]?1:0,s.hops[i]>=0?1:0,s.hops[i],s.parents[i]??'',s.sink_critical_sensor_ids.includes(i+1)?1:0].join(',')+'\r\n';});download(new Blob([text],{type:'text/csv;charset=utf-8'}),c.method+'_seed'+c.seed+'_'+failureUI.mode+'_'+s.scenario_id.replaceAll(':','_')+'.csv');
};
const oldJson=$('json').onclick;$('json').onclick=()=>{if(failureUI.mode==='baseline'){oldJson();return;}download(new Blob([JSON.stringify({protocol:FS.protocol,selection:failureUI,case_id:getCase().id,coordinates:getCase().points,state:getState()},null,2)],{type:'application/json'}),getCase().method+'_seed'+getCase().seed+'_'+failureUI.mode+'_'+getState().scenario_id.replaceAll(':','_')+'.json');};
const oldPng=$('png').onclick;$('png').onclick=()=>{if(failureUI.mode==='baseline'){oldPng();return;}canvas.toBlob(blob=>{if(blob)download(blob,getCase().method+'_seed'+getCase().seed+'_'+failureUI.mode+'_'+getState().scenario_id.replaceAll(':','_')+'_'+ui.view+'.png');},'image/png');};
window.sensorAtlas.render=render;window.sensorAtlas.failure=failureUI;window.sensorAtlas.failureData=FAULT;
inferenceTable();failureSummaryOptions();render();
