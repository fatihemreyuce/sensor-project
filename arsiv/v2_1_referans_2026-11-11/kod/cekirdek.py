"""Dört yerleşim; önceki doğrulanmış graf/BFS/kapsama işlevlerini kullanır."""
import numpy as np
from onceki_analiz import graph, bfs, components, coverage_mask, union_area

COUNTS = (7,7,7,8,7,7,7)
NAMES = {'random42':'Rastgele · seed 42', 'square':'Yaklaşık kare ızgara',
         'triangular':'Üçgen kafes', 'vogel':'Vogel ayçiçeği', 'random14':'Rastgele · seed 14'}
DESCRIPTIONS = {
 'random42':'x ve y bağımsız U(0,100). NumPy PCG64, seed 42, tek (50,2) çağrısı.',
 'random14':'Aynı rastgele model, seed 14. Geometrik ve etkin kapsama farkını gösteren ek örnek.',
 'square':'7-7-7-8-7-7-7 satır düzeni. d=12,5 m; her satır yatayda merkezlenir.',
 'triangular':'d=12,5 m; satırlar arası √3·d/2, tek satırlar d/2 kaydırılır. Küme tek ötelemeyle merkezlenir.',
 'vogel':'Altın açı 137,507764°. rᵢ=50√((i+0,5)/50), θᵢ=iα. Doğal disk, yarım indeks varyantı.'}

def layout(key):
    d=12.5
    if key.startswith('random'):
        points=np.random.default_rng(int(key[6:])).uniform((0.,0.),(100.,100.),(50,2))
    elif key=='square':
        points=np.array([[(100-(n-1)*d)/2+i*d,12.5+j*d] for j,n in enumerate(COUNTS) for i in range(n)])
    elif key=='triangular':
        points=np.array([[d*(i+(j%2)/2),j*np.sqrt(3)*d/2] for j,n in enumerate(COUNTS) for i in range(n)])
        points += 50-(points.min(axis=0)+points.max(axis=0))/2
    elif key=='vogel':
        i=np.arange(50); r=50*np.sqrt((i+.5)/50); theta=i*np.pi*(3-np.sqrt(5))
        points=np.column_stack([50+r*np.cos(theta),50+r*np.sin(theta)])
    else: raise ValueError(key)
    assert points.shape==(50,2) and np.all((points>=0)&(points<=100))
    assert len(np.unique(points,axis=0))==50
    return points

def evaluate(points, rc=28., step=1.):
    adj=graph(np.vstack([points,[50.,50.]]),rc)
    hops,parents,order=bfs(adj,50); reach=hops[:50]>=0
    geo=coverage_mask(points,step); eff=coverage_mask(points[reach],step)
    edges=[[i+1,j+1] for i in range(51) for j in adj[i] if j>i]
    groups=components(adj)
    result=dict(edge_count=len(edges),sensor_edges=sum(b<=50 for a,b in edges),sink_edges=len(adj[50]),
      reachable=int(reach.sum()),unreachable_ids=(np.where(~reach)[0]+1).tolist(),
      component_count=len(groups),component_sizes=list(map(len,groups)),max_hops=int(hops.max()),
      mean_hops=float(hops[:50][reach].mean()) if reach.any() else None,
      geometric_pct=float(geo.mean()*100),effective_pct=float(eff.mean()*100),gap_pp=float((geo & ~eff).mean()*100),
      hops=hops.tolist(),parents=[p+1 if p>=0 else None for p in parents],bfs_order=[i+1 for i in order],edges=edges)
    return result,geo.astype(np.uint8)+eff.astype(np.uint8)

def geometry(points):
    dist=np.linalg.norm(points[:,None]-points[None,:],axis=-1)
    np.fill_diagonal(dist,np.inf); nn=dist.min(axis=1)
    return dict(bbox=[points.min(axis=0).tolist(),points.max(axis=0).tolist()],
                nearest_min_m=float(nn.min()),nearest_mean_m=float(nn.mean()),nearest_max_m=float(nn.max()))

def rle(mask):
    a=mask.ravel(); cuts=np.r_[0,np.where(a[1:]!=a[:-1])[0]+1,len(a)]
    return [[int(a[start]),int(end-start)] for start,end in zip(cuts,cuts[1:])]
