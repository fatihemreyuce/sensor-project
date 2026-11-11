"""Verileri ve bilimsel görselleri yeniden üretir. Paket kökünden: python kod/uret.py"""
from pathlib import Path
import csv,json,hashlib,platform
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from matplotlib.colors import ListedColormap
from cekirdek import layout,evaluate,geometry,rle,NAMES,DESCRIPTIONS,union_area,coverage_mask

ROOT=Path(__file__).resolve().parents[1]
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
COLORS=['#f0f2f0','#e9b67b','#9acac4']
KEYS=['random42','square','triangular','vogel','random14']

def draw(ax,points,state=None,mask=None,ids=False):
    ax.set(xlim=(0,100),ylim=(0,100),aspect='equal',xlabel='x (m)',ylabel='y (m)')
    ax.set_xticks(range(0,101,25));ax.set_yticks(range(0,101,25));ax.grid(alpha=.15)
    if mask is not None: ax.imshow(mask,origin='lower',extent=(0,100,0,100),cmap=ListedColormap(COLORS),vmin=0,vmax=2,interpolation='nearest')
    nodes=np.vstack([points,[50,50]])
    if state is not None:
        for a,b in state['edges']: ax.plot(nodes[[a-1,b-1],0],nodes[[a-1,b-1],1],color='#596f80',alpha=.3,lw=.6,zorder=2)
    for i,(x,y) in enumerate(points):
        color='#16675f' if state is None or state['hops'][i]>=0 else '#b56922'
        if mask is None: ax.add_patch(Circle((x,y),12,fill=False,color=color,alpha=.22,lw=.65))
        ax.scatter([x],[y],s=20,color=color,zorder=4)
        if ids:ax.annotate(str(i+1),(x,y),xytext=(3,3),textcoords='offset points',fontsize=5.5,zorder=5)
    ax.scatter([50],[50],s=125,color='#b34454',marker='*',zorder=6)

def main():
    for folder in ['veri','gorseller']: (ROOT/folder).mkdir(exist_ok=True)
    data={'parameters':{'sensor_count':50,'area_m':[100,100],'sink':[50,50],'sensing_radius_m':12,'baseline_communication_radius_m':28,'grid_step_m':1,'layout_version':'v1','rng':'numpy.default_rng/PCG64'},'layouts':{}}
    results=[]
    for key in KEYS:
        points=layout(key); states={}
        for rc in range(51):
            state,mask=evaluate(points,rc);state['mask_rle']=rle(mask);states[str(rc)]=state
        baseline=states['28'];reach=np.array(baseline['hops'][:50])>=0
        geo_area,geo_error=union_area(points); eff_area,eff_error=union_area(points[reach])
        details=geometry(points)
        details.update(integral_geometric_pct=geo_area/100,integral_effective_pct=eff_area/100,
          integral_error_estimate_m2=geo_error+eff_error,
          fine_geometric_pct=float(coverage_mask(points,.1).mean()*100),fine_effective_pct=float(coverage_mask(points[reach],.1).mean()*100))
        item=dict(key=key,name=NAMES[key],description=DESCRIPTIONS[key],points=points.tolist(),geometry=details,states=states)
        data['layouts'][key]=item
        result={k:v for k,v in baseline.items() if k!='mask_rle'}
        result.update(key=key,name=NAMES[key],**details);results.append(result)
        with (ROOT/f'veri/{key}_koordinatlar.csv').open('w',newline='',encoding='utf-8-sig') as f:
            w=csv.writer(f);w.writerow(['id','type','x_m','y_m','reachable','hops','parent_id'])
            for i,(x,y) in enumerate(np.vstack([points,[50,50]])):w.writerow([i+1,'sink' if i==50 else 'sensor',format(x,'.17g'),format(y,'.17g'),int(baseline['hops'][i]>=0),baseline['hops'][i],baseline['parents'][i] or ''])
        with (ROOT/f'veri/{key}_kenarlar.csv').open('w',newline='',encoding='utf-8-sig') as f:
            w=csv.writer(f);w.writerow(['source_id','target_id']);w.writerows(baseline['edges'])
        fig,axs=plt.subplots(1,2,figsize=(11.5,5.6),layout='constrained')
        draw(axs[0],points,ids=True);draw(axs[1],points,baseline,evaluate(points,28)[1])
        axs[0].set_title('Koordinatlar ve algılama diskleri');axs[1].set_title(f"İletişim ve etkin kapsama: %{baseline['effective_pct']:.2f}")
        fig.suptitle(NAMES[key]+f" | 50 sensör | {baseline['reachable']}/50 sink erişimi",fontsize=14)
        fig.savefig(ROOT/f'gorseller/{key}.png',dpi=180);plt.close(fig)
        print(key,baseline['edge_count'],baseline['reachable'],baseline['geometric_pct'],baseline['effective_pct'],flush=True)
    (ROOT/'veri/simulasyon_verisi.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    (ROOT/'veri/sonuclar.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
    fields=['key','name','edge_count','sensor_edges','sink_edges','reachable','component_count','max_hops','mean_hops','geometric_pct','effective_pct','gap_pp','integral_geometric_pct','integral_effective_pct','nearest_min_m','nearest_mean_m','nearest_max_m']
    with (ROOT/'veri/karsilastirma.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(results[:4])
    fig,axs=plt.subplots(2,2,figsize=(10,10),layout='constrained')
    for key,ax in zip(KEYS,axs.flat):draw(ax,layout(key),ids=True);ax.set_title(NAMES[key])
    fig.suptitle('Dört yerleşim | Aynı 100 × 100 m alan ve 50 sensör',fontsize=15)
    fig.savefig(ROOT/'gorseller/dort_yerlesim.png',dpi=180);plt.close(fig)
    fig,axs=plt.subplots(2,2,figsize=(10,10),layout='constrained')
    for key,ax in zip(KEYS,axs.flat):
        p=layout(key);s,mask=evaluate(p,28)
        draw(ax,p,s,mask);ax.set_title(NAMES[key]+f" | %{s['effective_pct']:.2f}")
    fig.suptitle('İletişim grafı ve etkin kapsama | rs=12 m, rc=28 m',fontsize=15)
    fig.savefig(ROOT/'gorseller/dort_etkin_kapsama.png',dpi=180);plt.close(fig)
    fig,ax=plt.subplots(figsize=(10,4.8),layout='constrained');x=np.arange(4)
    ax.bar(x-.17,[r['geometric_pct'] for r in results[:4]],width=.34,color='#90bdb7',label='Geometrik kapsama')
    ax.bar(x+.17,[r['effective_pct'] for r in results[:4]],width=.34,color='#176b60',label='Etkin kapsama')
    ax.set(xticks=x,xticklabels=['Rastgele (42)','Yaklaşık kare','Üçgen kafes','Vogel'],ylim=(0,108),ylabel='Kapsanan alan (%)')
    for i,r in enumerate(results[:4]):ax.text(i,r['geometric_pct']+2,f"%{r['geometric_pct']:.2f}",ha='center',fontsize=11)
    ax.legend(loc='lower right');ax.set_title('Ana deney: rs=12 m, rc=28 m, sink=(50,50)')
    fig.savefig(ROOT/'gorseller/karsilastirma.png',dpi=180);plt.close(fig)

if __name__=='__main__':main()
