from collections import deque
import numpy as np

POPCOUNT=np.array([int(i).bit_count() for i in range(256)],dtype=np.uint8)

def prepare(points,step=.5,rc=28.,radius=12.):
    p=np.asarray(points,dtype=float)
    if p.shape!=(50,2) or not np.isfinite(p).all():raise ValueError('Tam 50 gecerli koordinat gerekli')
    nodes=np.vstack([p,[50.,50.]])
    d2=((nodes[:,None]-nodes[None,:])**2).sum(axis=-1)
    edges=d2<=rc*rc;np.fill_diagonal(edges,False)
    n=round(100/step);axis=(np.arange(n)+.5)*step;xx,yy=np.meshgrid(axis,axis)
    masks=np.array([(xx-x)**2+(yy-y)**2<=radius**2 for x,y in p])
    return dict(points=p,edges=edges,packed=np.packbits(masks.reshape(50,-1),axis=1),samples=n*n,step=step)

def articulation_and_components(adj,active):
    n=len(adj);disc=[-1]*n;low=[0]*n;parent=[-1]*n;cuts=set();clock=0;components=[]
    def visit(u,group):
        nonlocal clock
        disc[u]=low[u]=clock;clock+=1;children=0;group.append(u)
        for v in adj[u]:
            if disc[v]<0:
                parent[v]=u;children+=1;visit(v,group);low[u]=min(low[u],low[v])
                if parent[u]<0 and children>1:cuts.add(u)
                if parent[u]>=0 and low[v]>=disc[u]:cuts.add(u)
            elif v!=parent[u]:low[u]=min(low[u],disc[v])
    for u in np.flatnonzero(active):
        if disc[u]<0:
            group=[];visit(int(u),group);components.append(sorted(group))
    return sorted(cuts),sorted(components,key=lambda g:(-len(g),g))

def evaluate(prepared,failed_ids=()):
    failed=list(map(int,failed_ids))
    if len(set(failed))!=len(failed) or any(i<1 or i>50 for i in failed):raise ValueError('Arizali ID 1..50 araliginda ve benzersiz olmali')
    alive=np.ones(51,dtype=bool);alive[np.array(failed,dtype=int)-1]=False
    matrix=prepared['edges'] & alive[:,None] & alive[None,:]
    adj=[np.flatnonzero(row).tolist() for row in matrix]
    hops=[-1]*51;parents=[None]*51;counts=[0]*51;hops[50]=0;counts[50]=1;queue=deque([50]);order=[]
    while queue:
        u=queue.popleft();order.append(u)
        for v in adj[u]:
            if hops[v]<0:hops[v]=hops[u]+1;parents[v]=u+1;queue.append(v)
    for v in order[1:]:counts[v]=sum(counts[u] for u in adj[v] if hops[u]==hops[v]-1)
    reachable=np.array(hops[:50])>=0;alive_sensors=alive[:50];n_alive=int(alive_sensors.sum());n_reach=int(reachable.sum())
    def area(selection):
        if not selection.any():return 0.
        merged=np.bitwise_or.reduce(prepared['packed'][selection],axis=0)
        return float(POPCOUNT[merged].sum()/prepared['samples']*100)
    cuts,groups=articulation_and_components(adj,alive)
    sensor_cuts=[i+1 for i in cuts if i<50];critical=[i for i in sensor_cuts if reachable[i-1]]
    for i in failed:hops[i-1]=-2
    ca=area(alive_sensors);ce=area(reachable)
    return dict(failed_ids=sorted(failed),failed_count=len(failed),alive_count=n_alive,reachable=n_reach,
      C_area_pct=ca,R_sink_pct=n_reach*2.,R_alive_pct=n_reach/n_alive*100 if n_alive else None,C_eff_pct=ce,
      component_count=len(groups),articulation_count=len(cuts),articulation_sensor_count=len(sensor_cuts),
      sink_is_articulation=50 in cuts,articulation_sensor_ids=sensor_cuts,sink_critical_sensor_ids=critical,
      sink_critical_sensor_count=len(critical),edge_count=int(matrix.sum()//2),
      mean_hops=float(np.mean([hops[i] for i in range(50) if reachable[i]])) if n_reach else None,
      max_hops=max(hops),fully_connected_alive=bool(n_alive and n_reach==n_alive),
      hops=hops,parents=parents,shortest_path_counts=counts)
