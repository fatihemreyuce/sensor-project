"""100x100 m, 50 sensör: bağımsız yeniden üretim. Çalıştır: python kod/analiz.py"""
from collections import deque
from pathlib import Path
import csv, json, platform
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Patch
from scipy.integrate import quad

ROOT = Path(__file__).resolve().parents[1]

def sensors(seed):
    return np.random.default_rng(seed).uniform((0., 0.), (100., 100.), (50, 2))

def graph(points, radius):
    if radius < 0: raise ValueError('Negatif yarıçap')
    adjacency = [[] for _ in points]
    for i in range(len(points)):
        for j in range(i + 1, len(points)):
            if np.sum((points[i] - points[j]) ** 2) <= radius ** 2:
                adjacency[i].append(j); adjacency[j].append(i)
    return adjacency

def bfs(adjacency, source):
    hops = [-1] * len(adjacency); parent = [-1] * len(adjacency)
    hops[source] = 0; queue = deque([source]); order = []
    while queue:
        u = queue.popleft(); order.append(u)
        for v in adjacency[u]:
            if hops[v] == -1:
                hops[v] = hops[u] + 1; parent[v] = u; queue.append(v)
    return np.array(hops), parent, order

def components(adjacency):
    remaining = set(range(len(adjacency))); groups = []
    while remaining:
        h, _, _ = bfs(adjacency, min(remaining))
        group = set(np.where(h >= 0)[0].tolist()); groups.append(sorted(group)); remaining -= group
    return sorted(groups, key=lambda x: (-len(x), x))

def coverage_mask(points, step=1., radius=12.):
    # Hücre merkezleri: sınırdaki noktaları iki kez saymaz; toplam alan 10000 m².
    n = round(100 / step)
    if n <= 0 or not np.isclose(n * step, 100): raise ValueError('Adım 100 metreyi tam bölmeli')
    xx, yy = np.meshgrid((np.arange(n) + .5) * step, (np.arange(n) + .5) * step)
    mask = np.zeros((n, n), bool)
    for x, y in points: mask |= (xx - x)**2 + (yy - y)**2 <= radius**2
    return mask

def union_area(points, radius=12.):
    """Disk birleşimini kareye kırp; düşey aralık birleşimi üzerinden bağımsız sayısal integral."""
    def section(x):
        intervals = []
        for a, b in points:
            q = radius**2 - (x-a)**2
            if q > 0:
                dy = np.sqrt(q); lo = max(0., b-dy); hi = min(100., b+dy)
                if hi > lo: intervals.append((lo, hi))
        intervals.sort(); end = -1.; length = 0.
        for lo, hi in intervals:
            if hi > end: length += hi-max(lo, end); end = hi
        return length
    # Disklerin x uçları ve kare kenarı kesişimlerinde integrali böl.
    cuts = {0., 100.}
    for a,b in points:
        cuts.update([max(0.,min(100.,a-radius)),max(0.,min(100.,a+radius))])
        for boundary in [0.,100.]:
            q=radius**2-(b-boundary)**2
            if q>0:cuts.update([max(0.,min(100.,a-np.sqrt(q))),max(0.,min(100.,a+np.sqrt(q)))])
    cuts=sorted(cuts)
    results=[quad(section,a,b,epsabs=1e-5,epsrel=1e-8,limit=150) for a,b in zip(cuts,cuts[1:])]
    return sum(v for v,e in results),sum(e for v,e in results)

def analyze(seed):
    p=sensors(seed); nodes=np.vstack([p,[50.,50.]])
    adj=graph(nodes,28.); h,parent,order=bfs(adj,50); reach=h[:50]>=0
    allmask=coverage_mask(p); effective=coverage_mask(p[reach]); groups=components(adj)
    result=dict(seed=seed,edge_count=sum(map(len,adj))//2,sensor_edges=sum(v<50 for u in range(50) for v in adj[u] if v>u),sink_edges=len(adj[50]),reachable=int(reach.sum()),unreachable_ids=(np.where(~reach)[0]+1).tolist(),component_sizes=list(map(len,groups)),max_hops=int(h.max()),geometric_pct=float(allmask.mean()*100),effective_pct=float(effective.mean()*100),gap_pp=float((allmask & ~effective).mean()*100))
    return result,p,adj,h,parent,order

def plot_case(result,p,adj,h):
    reach=h[:50]>=0; nodes=np.vstack([p,[50.,50.]])
    fig,axs=plt.subplots(1,2,figsize=(13,6),layout='constrained')
    for ax in axs:
        ax.set(xlim=(0,100),ylim=(0,100),aspect='equal',xlabel='x (m)',ylabel='y (m)'); ax.grid(alpha=.12)
        for i,(x,y) in enumerate(p):
            ax.add_patch(Circle((x,y),12,fill=False,color='#126a89' if reach[i] else '#c36b0a',lw=.55,alpha=.5))
    for i,neighbors in enumerate(adj):
        for j in neighbors:
            if j>i:axs[0].plot(nodes[[i,j],0],nodes[[i,j],1],color='#adb8c3',lw=.55,zorder=1)
    for ok,col,label in [(True,'#126a89','Sink erişimi var'),(False,'#c36b0a','Sink erişimi yok')]:
        axs[0].scatter(p[reach==ok,0],p[reach==ok,1],c=col,label=label,s=25,zorder=3)
    for i,(x,y) in enumerate(p):axs[0].text(x+.5,y+.5,str(i+1),fontsize=5)
    axs[0].scatter([50],[50],c='#b02350',marker='*',s=200,label='Sink (51)',zorder=5)
    axs[0].legend(fontsize=8,loc='upper left');axs[0].set_title(f"Seed {result['seed']} — {result['edge_count']} kenar, {result['reachable']}/50 erişim")
    full=coverage_mask(p,.2); eff=coverage_mask(p[reach],.2); status=full.astype(int)+eff.astype(int)
    from matplotlib.colors import ListedColormap
    axs[1].imshow(status,origin='lower',extent=(0,100,0,100),cmap=ListedColormap(['#f0f1f2','#b071cb','#a7d9db']),vmin=0,vmax=2,interpolation='nearest')
    axs[1].legend(handles=[Patch(color=c,label=l) for c,l in [('#a7d9db','Etkin kapsanan'),('#b071cb','Algılanan, sink erişimi yok'),('#f0f1f2','Kapsanmayan')]],fontsize=8,loc='upper left')
    axs[1].set_title(f"1 m hesap: C={result['geometric_pct']:.2f}%, C_etkin={result['effective_pct']:.2f}%")
    fig.suptitle('100 × 100 m | 50 sensör | r_s=12 m | r_c=28 m | sink=(50,50)\nSağdaki harita 0,2 m çözünürlükle çizilmiştir; sayısal ana sonuç 1 m ızgaradandır.',fontsize=11)
    fig.savefig(ROOT/f'gorseller/seed_{result["seed"]}.png',dpi=190);plt.close(fig)

def main():
    for d in ['veri','gorseller']:(ROOT/d).mkdir(exist_ok=True)
    results=[]
    for seed in [42,14]:
        r,p,adj,h,parent,order=analyze(seed)
        r['fine_grid_geometric_pct']=float(coverage_mask(p,.1).mean()*100)
        r['fine_grid_effective_pct']=float(coverage_mask(p[h[:50]>=0],.1).mean()*100)
        a,e=union_area(p);ae,ee=union_area(p[h[:50]>=0]);r.update(integral_geometric_pct=a/100,integral_effective_pct=ae/100,integral_error_estimate_m2=e+ee)
        with (ROOT/f'veri/seed_{seed}_dugumler.csv').open('w',newline='') as f:
            w=csv.writer(f);w.writerow(['id','type','x_m','y_m','reachable','hops','parent_id'])
            for i,(x,y) in enumerate(np.vstack([p,[50,50]])):w.writerow([i+1,'sink' if i==50 else 'sensor',format(x,'.17g'),format(y,'.17g'),int(h[i]>=0),h[i],parent[i]+1 if parent[i]>=0 else ''])
        with (ROOT/f'veri/seed_{seed}_kenarlar.csv').open('w',newline='') as f:
            w=csv.writer(f);w.writerow(['source_id','target_id'])
            w.writerows((i+1,j+1) for i in range(51) for j in adj[i] if j>i)
        r['bfs_order']=[i+1 for i in order];r['components']=[[i+1 for i in g] for g in components(adj)]
        plot_case(r,p,adj,h);results.append(r)
    output=dict(parameters=dict(width_m=100,height_m=100,sensors=50,sink=[50,50],sensing_radius_m=12,communication_radius_m=28,grid_step_m=1,generator='numpy.default_rng / PCG64; uniform((0,0),(100,100),(50,2))'),versions=dict(python=platform.python_version(),numpy=np.__version__,scipy=__import__('scipy').__version__,matplotlib=matplotlib.__version__),cases=results)
    (ROOT/'veri/sonuclar.json').write_text(json.dumps(output,ensure_ascii=False,indent=2))
    print(json.dumps(output,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
