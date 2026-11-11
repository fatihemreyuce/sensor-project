"""Eski rapordaki 1000 seed özetini aynı 1 m ızgarayla yeniden hesaplar."""
import json
from pathlib import Path
import numpy as np
from analiz import analyze,ROOT
rows=[]
for seed in range(1000):
 r,*_=analyze(seed);rows.append(r)
full=sum(r['reachable']==50 for r in rows)
first=next(r['seed'] for r in rows if r['reachable']<50)
result=dict(seed_range=[0,999],fully_reachable=full,disconnected=1000-full,first_disconnected_seed=first,mean_reachable=float(np.mean([r['reachable'] for r in rows])),mean_edges=float(np.mean([r['edge_count'] for r in rows])),mean_geometric_pct=float(np.mean([r['geometric_pct'] for r in rows])),mean_effective_pct=float(np.mean([r['effective_pct'] for r in rows])),mean_gap_pp=float(np.mean([r['gap_pp'] for r in rows])),max_gap_pp=max(r['gap_pp'] for r in rows))
(ROOT/'veri/bin_seed_ozeti.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print(result)
