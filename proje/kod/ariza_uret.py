"""Korunan 400 temel yerleşimden 32.000 sensör arızası deneyi üretir."""
from pathlib import Path
import json,csv,gzip,hashlib
import numpy as np
from ariza.model import prepare,evaluate
from ariza.istatistik import bootstrap_weights,summarize_records,baseline_comparisons,FIELDS

ROOT=Path(__file__).resolve().parents[1]
CONFIG=ROOT/'ayarlar/ariza_v3.json'
P=json.loads(CONFIG.read_text(encoding='utf-8'))
OUT=ROOT/'veri/ariza_v3'

def dump(path,data):path.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False),encoding='utf-8')
def write_csv(path,rows):
    if not rows:return
    fields=list(dict.fromkeys(k for r in rows for k in r))
    with path.open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for r in rows:w.writerow({k:json.dumps(v,separators=(',',':')) if isinstance(v,(list,dict)) else v for k,v in r.items()})

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    source=ROOT/P['reference_source'];source_hash=hashlib.sha256(source.read_bytes()).hexdigest()
    d=json.loads(source.read_text(encoding='utf-8'));methods=P['methods']
    cases=[c for m in methods for c in sorted((c for c in d['cases'] if c['method']==m and c['family'] in ['random','seeded_transform']),key=lambda c:c['seed'])]
    assert len(cases)==400
    reference=dict(source_sha256=source_hash,source_protocol_sha256=d['protocol_sha256'],protocol=P,cases=cases)
    refpath=OUT/'referans.json'
    if refpath.exists():
        old=json.loads(refpath.read_text(encoding='utf-8'))
        if old['source_sha256']!=source_hash:raise RuntimeError('Referans veri degismis; uzerine yazilmadi')
    dump(refpath,reference)
    baseline={m:[] for m in methods};records=[];uniforms=np.empty((4,100,10,50))
    centers=[[x,y] for x in P['regional_center_axis_m'] for y in P['regional_center_axis_m']]
    def record(c,kind,condition_index,trial,state):
        return dict(case_id=c['id'],method=c['method'],layout_seed=c['seed'],experiment=kind,condition_index=condition_index,trial_index=trial,**state)
    for index,c in enumerate(cases):
        m=methods.index(c['method']);seed=c['seed'];prepared=prepare(c['points'],P['grid_step_m'],P['baseline_rc_m'],P['sensing_radius_m'])
        base=record(c,'baseline',0,0,evaluate(prepared));base['p']=0.;baseline[c['method']].append(base)
        old=c['states']['28']
        for a,b in [('C_area_pct','geometric_pct'),('C_eff_pct','effective_pct'),('R_sink_pct','reachable_pct'),('mean_hops','mean_hops')]:
            assert (base[a] is None and old[b] is None) or np.isclose(base[a],old[b],rtol=0,atol=1e-10),(c['id'],a)
        assert (base['edge_count'],base['component_count'],base['hops'],base['parents'])==(old['edge_count'],old['component_count'],old['hops'],old['parents'])
        for repeat in range(P['random_repeats_per_layout']):
            u=np.random.default_rng(np.random.SeedSequence([P['random_master_seed'],3101,m,seed,repeat])).random(50)
            uniforms[m,seed,repeat]=u
            for pi,p in enumerate(P['random_failure_probabilities']):
                r=record(c,'random',pi,repeat,evaluate(prepared,(np.flatnonzero(u<p)+1).tolist()));r['p']=p;records.append(r)
        points=np.array(c['points'])
        for ri,radius in enumerate(P['regional_radii_m']):
            for ci,center in enumerate(centers):
                failed=(np.flatnonzero(((points-np.array(center))**2).sum(axis=1)<=radius*radius)+1).tolist()
                r=record(c,'regional',ri,ci,evaluate(prepared,failed));r.update(R_f_m=radius,center_id=ci,center_m=center);records.append(r)
        if index%25==0:print(f'Ariza: {index}/400 temel yerlesim',flush=True)
    assert len(records)==32000
    np.save(OUT/'rastgele_uniformlar.npy',uniforms,allow_pickle=False)
    with gzip.open(OUT/'tum_deneyler.json.gz','wt',encoding='utf-8') as f:json.dump(dict(baseline=baseline,records=records),f,ensure_ascii=False,separators=(',',':'),allow_nan=False)
    flat_fields=['case_id','method','layout_seed','experiment','condition_index','trial_index','p','R_f_m','center_id','center_m','failed_ids','failed_count','alive_count','reachable',*FIELDS,'articulation_sensor_ids','sink_is_articulation','sink_critical_sensor_ids','max_hops']
    raw=[{k:r.get(k) for k in dict.fromkeys(flat_fields)} for r in records];write_csv(OUT/'ham_ariza_sonuclari.csv',raw)
    weights=bootstrap_weights(100,P['bootstrap_resamples'],P['bootstrap_seed'])
    np.save(OUT/'bootstrap_agirliklari.npy',weights,allow_pickle=False)
    graph_summary={m:summarize_records(rows,weights) for m,rows in baseline.items()}
    comparisons=baseline_comparisons(baseline,methods,weights)
    write_csv(OUT/'yontem_karsilastirmalari.csv',comparisons)
    graph_rows=[]
    for m in methods:
        for metric in ['edge_count','component_count','fully_connected_alive','mean_hops','articulation_count']:
            graph_rows.append(dict(method=m,metric=metric,**graph_summary[m][metric]))
    write_csv(OUT/'graf_ozeti.csv',graph_rows)
    grouped={};scenario_summaries={};per_seed=[]
    for kind,count in [('random',3),('regional',2)]:
        grouped[kind]={m:{} for m in methods};scenario_summaries[kind]={m:{} for m in methods}
        for m in methods:
            for condition in range(count):
                selected=[r for r in records if r['experiment']==kind and r['method']==m and r['condition_index']==condition]
                grouped[kind][m][str(condition)]=summarize_records(selected,weights)
                for seed in range(100):
                    rows=[r for r in selected if r['layout_seed']==seed]
                    per_seed.append(dict(experiment=kind,method=m,condition_index=condition,layout_seed=seed,
                      **{field+'_mean':float(np.mean([r[field] for r in rows if r[field] is not None])) if any(r[field] is not None for r in rows) else None for field in FIELDS}))
                if kind=='regional':
                    for center in range(25):scenario_summaries[kind][m][f'{condition}:{center}']=summarize_records([r for r in selected if r['center_id']==center],weights)
        print('Bootstrap ozeti:',kind,flush=True)
    seed_rows=[]
    for r in per_seed:seed_rows.append(r)
    write_csv(OUT/'temel_yerlesim_ortalamalari.csv',seed_rows)
    summary_rows=[];center_rows=[]
    for kind in grouped:
        for m in methods:
            for condition,s in grouped[kind][m].items():
                for metric,row in s.items():summary_rows.append(dict(experiment=kind,method=m,condition_index=condition,metric=metric,**row))
            if kind=='regional':
                for key,s in scenario_summaries[kind][m].items():
                    ri,ci=map(int,key.split(':'))
                    for metric,row in s.items():center_rows.append(dict(method=m,R_f_m=P['regional_radii_m'][ri],center_id=ci,center_m=centers[ci],metric=metric,**row))
    write_csv(OUT/'ariza_istatistik_ozeti.csv',summary_rows);write_csv(OUT/'bolgesel_merkez_ozetleri.csv',center_rows)
    distribution=[]
    for m in methods:
        for pi,p in enumerate(P['random_failure_probabilities']):
            values=np.array([r['failed_count'] for r in records if r['method']==m and r['experiment']=='random' and r['condition_index']==pi])
            distribution.append(dict(method=m,p=p,n=len(values),mean=float(values.mean()),std=float(values.std(ddof=1)),min=int(values.min()),max=int(values.max()),expected_mean=50*p,expected_std=float(np.sqrt(50*p*(1-p))),counts=np.bincount(values,minlength=51).tolist()))
    summary=dict(protocol=P,config_sha256=hashlib.sha256(CONFIG.read_bytes()).hexdigest(),source_sha256=source_hash,
      counts=dict(baseline=400,random=12000,regional=20000),methods=d['methods'],baseline_summary=graph_summary,
      comparisons=comparisons,failure_summary=grouped,scenario_summaries=scenario_summaries['regional'],centers=centers,
      binomial_check=distribution,bootstrap=dict(resamples=P['bootstrap_resamples'],unit='layout_seed',clusters=100))
    dump(OUT/'ozet.json',summary)
    # Compact browser table; source records remain available in JSON.GZ and CSV.
    columns=['method_index','seed','kind','condition','trial','failed_ids','C_area_pct','C_eff_pct','R_sink_pct','R_alive_pct','component_count','articulation_sensor_ids','sink_is_articulation','sink_critical_sensor_ids','edge_count','mean_hops','max_hops','hops','parents','shortest_path_counts']
    browser_rows=[]
    for r in records:
        browser_rows.append([methods.index(r['method']),r['layout_seed'],0 if r['experiment']=='random' else 1,r['condition_index'],r['trial_index'],r['failed_ids'],r['C_area_pct'],r['C_eff_pct'],r['R_sink_pct'],r['R_alive_pct'],r['component_count'],r['articulation_sensor_ids'],r['sink_is_articulation'],r['sink_critical_sensor_ids'],r['edge_count'],r['mean_hops'],r['max_hops'],r['hops'],r['parents'],r['shortest_path_counts']])
    browser_baseline=[]
    for method in methods:
        for r in baseline[method]:browser_baseline.append([methods.index(r['method']),r['layout_seed'],2,0,0,r['failed_ids'],r['C_area_pct'],r['C_eff_pct'],r['R_sink_pct'],r['R_alive_pct'],r['component_count'],r['articulation_sensor_ids'],r['sink_is_articulation'],r['sink_critical_sensor_ids'],r['edge_count'],r['mean_hops'],r['max_hops'],r['hops'],r['parents'],r['shortest_path_counts']])
    dump(OUT/'simulasyon_ariza.json',dict(columns=columns,records=browser_rows,baseline_records=browser_baseline,summary=summary))
    assert hashlib.sha256(source.read_bytes()).hexdigest()==source_hash
    print('Tamamlandi: 400 referans + 12000 rastgele + 20000 bolgesel; referans hash korundu.',flush=True)

if __name__=='__main__':main()
