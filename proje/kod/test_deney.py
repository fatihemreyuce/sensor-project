import unittest,json,hashlib,statistics
from pathlib import Path
import numpy as np
import networkx as nx
from deney import PROTOCOL,canonical,rotate,snap,shortest_counts,describe
from cekirdek import layout,evaluate
from onceki_analiz import bfs,coverage_mask

ROOT=Path(__file__).resolve().parents[1]
D=json.loads((ROOT/'veri/deneyler.json').read_text(encoding='utf-8'))
CASES=D['cases']

class ExperimentTests(unittest.TestCase):
    def test_frozen_protocol_and_seed_set(self):
        self.assertEqual(D['protocol_sha256'],hashlib.sha256((ROOT/'protokol.json').read_bytes()).hexdigest())
        self.assertEqual([c['seed'] for c in CASES if c['method']=='random'],list(range(100)))
        self.assertEqual(D['protocol']['statistical_grid_step_m'],.5)

    def test_all_coordinates_and_rigid_geometry(self):
        for c in CASES:
            p=np.array(c['points']);self.assertEqual(p.shape,(50,2));self.assertTrue(((p>=0)&(p<=100)).all())
            self.assertEqual(len(np.unique(p,axis=0)),50)
            base=layout(f"random{c['seed']}" if c['method']=='random' else c['method'])
            if c['method']=='random':np.testing.assert_array_equal(p,base)
            else:
                np.testing.assert_allclose(p,snap(rotate(base,c['angle_deg'])+c['shift_m']),atol=1e-10)
                np.testing.assert_allclose(np.linalg.norm(p[:,None]-p[None,:],axis=-1),np.linalg.norm(base[:,None]-base[None,:],axis=-1),atol=1e-10)

    def test_phase_rule_and_exclusions(self):
        for c in CASES:
            if c['family'] in ['phase_orientation','seeded_transform']:
                q=rotate(layout(c['method']),c['angle_deg']);span=np.ptp(q,axis=0)
                expected=-q.min(axis=0)+np.array(c['phase_fraction'])*(100-span)
                np.testing.assert_allclose(c['shift_m'],expected,atol=1e-10)
        for a in D['admissibility']:
            q=rotate(layout(a['method']),a['angle_deg'])
            expected=bool(((snap(q)>=0)&(snap(q)<=100)).all()) if a['family']=='rotation_only' else bool((np.ptp(q,axis=0)<=100+1e-10).all())
            self.assertEqual(a['accepted'],expected)

    def test_unique_counts_and_duplicate_links(self):
        seen={};byid={c['id']:c for c in CASES}
        for c in CASES:
            signature=(c['method'],canonical(np.array(c['points'])))
            self.assertEqual(c['duplicate_of'],seen.get(signature));seen.setdefault(signature,c['id'])
            if c['duplicate_of'] is not None:self.assertEqual(c['coordinate_hash'],byid[c['duplicate_of']]['coordinate_hash'])
        for m in D['methods']:
            self.assertEqual(D['counts'][m]['unique'],len({c['coordinate_hash'] for c in CASES if c['method']==m}))

    def test_every_unique_graph_with_networkx(self):
        for c in CASES:
            points=np.vstack([c['points'],[50,50]])
            # Karekök, eşiğe 1 ULP yakın bir sayıyı menzil üzerine yuvarlayabilir.
            # Bağımsız kenar üretimi de tanımdaki karesel eşitsizliği kullanır.
            distances=np.array([[(float(x)-float(a))**2+(float(y)-float(b))**2 for a,b in points] for x,y in points])
            prev=set();prev_eff=0
            for rc,record in c['states'].items():
                rows,cols=np.where(np.triu(distances<=int(rc)**2,1));g=nx.Graph();g.add_nodes_from(range(51));g.add_edges_from(zip(rows.tolist(),cols.tolist()))
                lengths=nx.single_source_shortest_path_length(g,50)
                self.assertEqual(record['hops'],[lengths.get(i,-1) for i in range(51)],f"{c['id']} rc={rc}")
                self.assertEqual(record['edge_count'],g.number_of_edges())
                self.assertEqual(record['component_sizes'],sorted([len(v) for v in nx.connected_components(g)],reverse=True))
                reachable={i for i in lengths if i<50};self.assertTrue(prev<=reachable);prev=reachable
                self.assertGreaterEqual(record['effective_pct']+1e-10,prev_eff);prev_eff=record['effective_pct']
                self.assertLessEqual(record['effective_pct'],record['geometric_pct']+1e-10)
                ways={50:1}
                for node in sorted((i for i in lengths if i!=50),key=lambda i:lengths[i]):
                    ways[node]=sum(ways[n] for n in g[node] if lengths[n]==lengths[node]-1)
                self.assertEqual(record['shortest_path_counts'],[ways.get(i,0) for i in range(51)])
                for i,parent in enumerate(record['parents']):
                    if parent is not None:
                        self.assertTrue(g.has_edge(i,parent-1));self.assertEqual(record['hops'][parent-1]+1,record['hops'][i])

    def test_coverage_against_previous_reference(self):
        selected=[c for c in CASES if c['family']=='reference' or (c['method']=='random' and c['seed'] in [0,14,42,99])]
        selected.extend(c for c in CASES if c['family']=='phase_orientation' and c['angle_deg'] in [0,45] and c['phase_fraction']==[0,1])
        for c in selected:
            p=np.array(c['points']);geo=coverage_mask(p,.5).mean()*100
            for rc in ['8','16','28','40']:
                s=c['states'][rc];reach=np.array(s['hops'][:50])>=0
                self.assertAlmostEqual(s['geometric_pct'],geo)
                self.assertAlmostEqual(s['effective_pct'],coverage_mask(p[reach],.5).mean()*100)
        random42=next(c for c in CASES if c['seed']==42)
        self.assertEqual((random42['states']['28']['edge_count'],coverage_mask(random42['points'],1).mean()*100),(250,87.55))

    def test_descriptive_statistics_independently(self):
        for m in D['methods']:
            rows=[];seen=set()
            for c in CASES:
                if c['method']==m and c['family']!='seeded_transform' and c['coordinate_hash'] not in seen:seen.add(c['coordinate_hash']);rows.append(c)
            for rc in map(str,PROTOCOL['communication_radii_m']):
                for field in ['geometric_pct','effective_pct','reachable_pct']:
                    values=[c['states'][rc][field] for c in rows];s=D['summaries'][m][rc][field]
                    self.assertAlmostEqual(s['mean'],statistics.mean(values));self.assertAlmostEqual(s['std'],statistics.stdev(values))
                    self.assertEqual((s['min'],s['max']),(min(values),max(values)))
                self.assertEqual(D['summaries'][m][rc]['fully_connected_count'],sum(c['states'][rc]['reachable']==50 for c in rows))
        self.assertNotIn('mean_ci95',D['summaries']['vogel']['28']['geometric_pct'])

    def test_seeded_ensembles_and_sampling(self):
        phases={}
        for m in D['methods']:
            rows=[c for c in CASES if c['method']==m and c['family'] in ['random','seeded_transform']]
            self.assertEqual([c['seed'] for c in rows],list(range(100)))
            for rc in map(str,PROTOCOL['communication_radii_m']):
                values=[c['states'][rc]['geometric_pct'] for c in rows]
                s=D['seeded_summaries'][m][rc]['geometric_pct']
                self.assertAlmostEqual(s['mean'],statistics.mean(values));self.assertAlmostEqual(s['std'],statistics.stdev(values))
            if m=='random':continue
            for c in rows:
                seed=c['seed'];rng=np.random.default_rng(np.random.SeedSequence([seed,1001]))
                self.assertEqual(c['orientation_proposals_deg'],rng.uniform(0,90,len(c['orientation_proposals_deg'])).tolist())
                self.assertEqual(c['angle_deg'],c['orientation_proposals_deg'][-1])
                for angle in c['orientation_proposals_deg'][:-1]:self.assertTrue((np.ptp(rotate(layout(m),angle),axis=0)>100+1e-10).any())
                if seed in phases:self.assertEqual(c['phase_fraction'],phases[seed])
                phases[seed]=c['phase_fraction']

    def test_one_bfs_path_is_not_all_paths(self):
        g=nx.Graph();g.add_nodes_from(range(51));g.add_edges_from([(50,1),(50,2),(1,0),(2,0),(0,3),(3,4),(4,50)])
        adjacency=[sorted(g[i]) for i in range(51)];h,p,order=bfs(adjacency,50)
        self.assertEqual(h[0],2);self.assertEqual(p[0],1)
        self.assertEqual(shortest_counts(adjacency,h,order)[0],2)
        self.assertEqual(len(list(nx.all_shortest_paths(g,0,50))),2)
        self.assertEqual(len(list(nx.all_simple_paths(g,0,50))),3)

    def test_sensor_edges_unchanged_by_rigid_transform(self):
        for m in ['square','triangular','vogel']:
            reference=next(c for c in CASES if c['method']==m and c['family']=='reference')
            for c in CASES:
                if c['method']==m:
                    for rc,s in c['states'].items():self.assertEqual(s['sensor_edges'],reference['states'][rc]['sensor_edges'])

    def test_quarter_turn_grid_symmetry(self):
        for m in ['square','triangular','vogel']:
            p=layout(m)
            self.assertAlmostEqual(coverage_mask(p,.5).mean(),coverage_mask(rotate(p,90),.5).mean())

if __name__=='__main__':unittest.main(verbosity=2)
