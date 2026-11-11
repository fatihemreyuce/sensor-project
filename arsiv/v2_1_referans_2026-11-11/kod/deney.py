"""Sabit protokolle çoklu seed, rijit dönüş ve faz/menzil deneyleri."""
from pathlib import Path
from collections import Counter
import json,csv,hashlib,platform,importlib.metadata
import numpy as np
from scipy.stats import t
from cekirdek import layout
from onceki_analiz import bfs,components,coverage_mask,union_area

ROOT=Path(__file__).resolve().parents[1]
PROTOCOL=json.loads((ROOT/'protokol.json').read_text(encoding='utf-8'))
METHODS={'random':'Rastgele','square':'Yaklaşık kare','triangular':'Üçgen kafes','vogel':'Vogel'}
RADII=PROTOCOL['communication_radii_m']

def canonical(points):
    p=np.round(points,PROTOCOL['deduplicate_coordinate_decimal_places'])
    p=p[np.lexsort((p[:,1],p[:,0]))]
    p[p==0]=0.
    return hashlib.sha256(p.astype('<f8').tobytes()).hexdigest()

def snap(points):
    p=points.copy();eps=PROTOCOL['numerical_boundary_snap_tolerance_m']
    p[np.abs(p)<eps]=0.;p[np.abs(p-100)<eps]=100.
    return p

def rotate(points,angle):
    a=np.deg2rad(angle);r=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
    return (points-50)@r.T+50

def candidates():
    cases=[];attempts=[];seen={}
    def add(method,family,points,angle=0,shift=(0.,0.),phase=None,seed=None,proposals=None):
        p=snap(points)
        if p.shape!=(50,2) or not np.all((p>=0)&(p<=100)):raise ValueError('Geçersiz koordinat')
        digest=canonical(p);index=len(cases)
        cid=f'{method}_{index:04d}'
        duplicate=seen.get((method,digest));seen.setdefault((method,digest),cid)
        name=(f'Seed {seed}' if method=='random' else f'Seed {seed} · θ={angle:.3f}°') if seed is not None else f'{family} · {angle}° · Δ=({shift[0]:.3f},{shift[1]:.3f}) m'
        cases.append(dict(id=cid,method=method,family=family,angle_deg=angle,shift_m=list(map(float,shift)),phase_fraction=phase,seed=seed,orientation_proposals_deg=proposals,name=name,points=p.tolist(),coordinate_hash=digest,duplicate_of=duplicate))
    for seed in range(PROTOCOL['random_seeds']['first'],PROTOCOL['random_seeds']['last_inclusive']+1):
        add('random','random',layout(f'random{seed}'),seed=seed)
    for method in ['square','triangular','vogel']:
        base=layout(method);add(method,'reference',base)
        for seed in range(PROTOCOL['random_seeds']['first'],PROTOCOL['random_seeds']['last_inclusive']+1):
            params=PROTOCOL['regular_seed_sampling']
            angle_rng=np.random.default_rng(np.random.SeedSequence([seed,params['orientation_seed_sequence_tag']]))
            phase_rng=np.random.default_rng(np.random.SeedSequence([seed,params['phase_seed_sequence_tag']]))
            phase=phase_rng.uniform(0,1,2);proposals=[]
            for _ in range(params['maximum_proposals']):
                angle=float(angle_rng.uniform(0,90));proposals.append(angle);q=rotate(base,angle)
                lo=q.min(axis=0);span=np.ptp(q,axis=0)
                if np.all(span<=100+PROTOCOL['numerical_boundary_snap_tolerance_m']):break
            else:raise RuntimeError('Uygun yönelim bulunamadı')
            shift=-lo+phase*(100-span)
            add(method,'seeded_transform',q+shift,angle=angle,shift=shift,phase=phase.tolist(),seed=seed,proposals=proposals)
        for angle in PROTOCOL['orientation_angles_deg']:
            q=rotate(base,angle);sn=snap(q)
            valid=bool(np.all((sn>=0)&(sn<=100)))
            attempts.append(dict(method=method,family='rotation_only',angle_deg=angle,accepted=valid,attempt_count=1,reason='' if valid else 'Rijit dönüşte en az bir sensör alan dışında.'))
            if valid:add(method,'rotation_only',q,angle=angle)
            lo=q.min(axis=0);span=q.max(axis=0)-lo
            fits=bool(np.all(span<=100+PROTOCOL['numerical_boundary_snap_tolerance_m']))
            attempts.append(dict(method=method,family='phase_orientation',angle_deg=angle,accepted=fits,attempt_count=25,reason='' if fits else 'Dönen yamanın sınırlayıcı kutusu kareye sığmıyor.'))
            if not fits:continue
            for ux in PROTOCOL['translation_phase_fractions']:
                for uy in PROTOCOL['translation_phase_fractions']:
                    shift=-lo+np.array([ux,uy])*(100-span)
                    add(method,'phase_orientation',q+shift,angle=angle,shift=shift,phase=[ux,uy])
    return cases,attempts

def shortest_counts(adj,hops,order):
    counts=[0]*len(adj);counts[50]=1
    for v in order[1:]:counts[v]=sum(counts[u] for u in adj[v] if hops[u]==hops[v]-1)
    return counts

def evaluate_case(points):
    points=np.asarray(points,float);nodes=np.vstack([points,[50.,50.]])
    d2=((nodes[:,None]-nodes[None,:])**2).sum(axis=-1)
    n=round(100/PROTOCOL['statistical_grid_step_m']);axis=(np.arange(n)+.5)*PROTOCOL['statistical_grid_step_m']
    xx,yy=np.meshgrid(axis,axis)
    disks=np.array([(xx-x)**2+(yy-y)**2<=144 for x,y in points])
    geo=disks.any(axis=0);cache={};states={}
    for rc in RADII:
        matrix=d2<=rc*rc;np.fill_diagonal(matrix,False)
        adj=[np.flatnonzero(row).tolist() for row in matrix]
        hops,parent,order=bfs(adj,50);reach=hops[:50]>=0
        signature=reach.tobytes()
        if signature not in cache:
            eff=disks[reach].any(axis=0) if reach.any() else np.zeros_like(geo)
            cache[signature]=(float(eff.mean()*100),float((geo & ~eff).mean()*100))
        eff_pct,gap=cache[signature];groups=components(adj)
        edges=int(matrix.sum()//2);sink_edges=len(adj[50])
        states[str(rc)]=dict(edge_count=edges,sensor_edges=edges-sink_edges,sink_edges=sink_edges,
          reachable=int(reach.sum()),reachable_pct=float(reach.mean()*100),fully_connected=bool(reach.all()),
          component_count=len(groups),component_sizes=list(map(len,groups)),
          geometric_pct=float(geo.mean()*100),effective_pct=eff_pct,gap_pp=gap,
          max_hops=int(hops.max()),mean_hops=float(hops[:50][reach].mean()) if reach.any() else None,
          hops=hops.tolist(),parents=[v+1 if v>=0 else None for v in parent],
          shortest_path_counts=shortest_counts(adj,hops,order))
    return states

def describe(values,ci=False):
    a=np.asarray(values,float);n=len(a)
    if n<2:raise ValueError('Özet için en az iki örnek')
    mean=float(a.mean());sd=float(a.std(ddof=1));q=np.quantile(a,[.05,.5,.95],method='linear')
    result=dict(n=n,mean=mean,std=sd,min=float(a.min()),max=float(a.max()),p05=float(q[0]),median=float(q[1]),p95=float(q[2]))
    if ci:
        half=float(t.ppf(.975,n-1)*sd/np.sqrt(n));result['mean_ci95']=[mean-half,mean+half]
    return result

def summarize(cases,random=False):
    result={}
    for rc in RADII:
        states=[c['states'][str(rc)] for c in cases]
        row={field:describe([s[field] for s in states],ci=random) for field in PROTOCOL['primary_metrics']}
        row.update(n=len(states),fully_connected_count=sum(s['fully_connected'] for s in states),
          fully_connected_pct=float(np.mean([s['fully_connected'] for s in states])*100))
        result[str(rc)]=row
    return result

def unique(cases):
    seen=set();out=[]
    for c in cases:
        if c['coordinate_hash'] not in seen:out.append(c);seen.add(c['coordinate_hash'])
    return out

def write_csv(path,rows,fields=None):
    if fields is None:fields=list(rows[0])
    with path.open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)

def main():
    for folder in ['veri','gorseller','rapor','dogrulama']:(ROOT/folder).mkdir(exist_ok=True)
    protocol_hash=hashlib.sha256((ROOT/'protokol.json').read_bytes()).hexdigest()
    cases,attempts=candidates();cache={}
    for i,c in enumerate(cases):
        # Yaklaşık koordinat özeti istatistikte tekrarları ayırır; hesap önbelleği
        # yalnız bit düzeyinde aynı, aynı kimlik sıralı koordinatları paylaşır.
        signature=np.asarray(c['points'],dtype='<f8').tobytes()
        if signature not in cache:cache[signature]=evaluate_case(c['points'])
        c['states']=cache[signature]
        if i%100==0:print(f'Hesaplanan {i}/{len(cases)}',flush=True)
    summaries={m:summarize(unique([c for c in cases if c['method']==m and c['family']!='seeded_transform']),m=='random') for m in METHODS}
    seeded={m:summarize([c for c in cases if c['method']==m and c['family'] in ['random','seeded_transform']],random=True) for m in METHODS}
    rotation={m:summarize(unique([c for c in cases if c['method']==m and c['family']=='rotation_only'])) for m in ['square','triangular','vogel']}
    phase={m:summarize(unique([c for c in cases if c['method']==m and c['family']=='phase_orientation'])) for m in ['square','triangular','vogel']}
    baseline_ids={m:next(c['id'] for c in cases if c['method']==m and (c['seed']==42 if m=='random' else c['family']=='reference')) for m in METHODS}
    audit=[]
    selected=[c for c in cases if (c['method']=='random' and c['seed'] in PROTOCOL['numerical_audit_seeds']) or c['family']=='reference']
    for c in selected:
        p=np.asarray(c['points']);reach=np.array(c['states']['28']['hops'][:50])>=0
        row=dict(case_id=c['id'],method=c['method'],seed=c['seed'])
        for mode,points in [('geometric',p),('effective',p[reach])]:
            for step in [1.,.5,.1]:row[f'{mode}_step_{step:g}_pct']=float(coverage_mask(points,step).mean()*100)
            area,error=union_area(points);row[f'{mode}_integral_pct']=area/100;row[f'{mode}_integral_error_estimate_m2']=error
        audit.append(row)
    counts={m:dict(records=sum(c['method']==m for c in cases),unique=len(unique([c for c in cases if c['method']==m])),
      sensitivity_unique=len(unique([c for c in cases if c['method']==m and c['family']!='seeded_transform'])),seeded_count=sum(c['method']==m and c['family'] in ['random','seeded_transform'] for c in cases),
      rotation_accepted=sum(a['accepted'] for a in attempts if a['method']==m and a['family']=='rotation_only'),
      phase_angles_accepted=sum(a['accepted'] for a in attempts if a['method']==m and a['family']=='phase_orientation')) for m in METHODS}
    output=dict(protocol=PROTOCOL,protocol_sha256=protocol_hash,methods=METHODS,cases=cases,
      summaries=summaries,seeded_summaries=seeded,rotation_summaries=rotation,phase_summaries=phase,baseline_ids=baseline_ids,
      admissibility=attempts,counts=counts,numerical_audit=audit,
      versions=dict(python=platform.python_version(),**{k:importlib.metadata.version(k) for k in ['numpy','scipy','matplotlib','networkx']}))
    (ROOT/'veri/deneyler.json').write_text(json.dumps(output,ensure_ascii=False,separators=(',',':'),allow_nan=False),encoding='utf-8')
    raw=[];coordinates=[]
    for c in cases:
        for i,(x,y) in enumerate(c['points']):coordinates.append(dict(case_id=c['id'],method=c['method'],family=c['family'],seed=c['seed'],angle_deg=c['angle_deg'],sensor_id=i+1,x_m=format(x,'.17g'),y_m=format(y,'.17g')))
        for rc,s in c['states'].items():
            raw.append(dict(case_id=c['id'],method=c['method'],family=c['family'],seed=c['seed'],angle_deg=c['angle_deg'],shift_x_m=c['shift_m'][0],shift_y_m=c['shift_m'][1],duplicate_of=c['duplicate_of'],rc_m=int(rc),**{k:v for k,v in s.items() if not isinstance(v,list)}))
    write_csv(ROOT/'veri/ham_sonuclar.csv',raw);write_csv(ROOT/'veri/tum_koordinatlar.csv',coordinates)
    write_csv(ROOT/'veri/gecerlilik.csv',attempts);write_csv(ROOT/'veri/cozunurluk_kontrolu.csv',audit)
    rows=[]
    for ensemble,group in [('seeded100',seeded),('fixed_sensitivity',summaries)]:
      for m,summary in group.items():
        for rc,s in summary.items():
            rows.append(dict(ensemble=ensemble,method=m,rc_m=rc,n=s['n'],fully_connected_count=s['fully_connected_count'],fully_connected_pct=s['fully_connected_pct'],
              **{f'{metric}_{stat}':v for metric in PROTOCOL['primary_metrics'] for stat,v in s[metric].items() if stat!='n' and not isinstance(v,list)}))
    write_csv(ROOT/'veri/istatistik_ozeti.csv',rows)
    print(json.dumps(dict(counts=counts,seeded_rc28={m:s['28'] for m,s in seeded.items()}),ensure_ascii=False,indent=2),flush=True)

if __name__=='__main__':main()
