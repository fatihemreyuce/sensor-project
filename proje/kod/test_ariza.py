import unittest,json,gzip,hashlib,statistics
from pathlib import Path
from collections import Counter
import numpy as np
import networkx as nx
from scipy.stats import ttest_rel
from ariza.model import prepare,evaluate,articulation_and_components
from ariza.istatistik import holm,bootstrap_weights,summary_from_clusters

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'veri/ariza_v3'

class FailureModelTests(unittest.TestCase):
    def test_all_dead_and_sink_survives(self):
        p=np.random.default_rng(4).uniform(0,100,(50,2));s=evaluate(prepare(p),range(1,51))
        self.assertEqual((s['alive_count'],s['reachable'],s['component_count'],s['articulation_count']),(0,0,1,0))
        self.assertEqual((s['C_area_pct'],s['C_eff_pct'],s['R_sink_pct']),(0,0,0))
        self.assertIsNone(s['R_alive_pct']);self.assertIsNone(s['mean_hops']);self.assertEqual(s['hops'][50],0)
        self.assertEqual(s['hops'][:50],[-2]*50)

    def test_remove_from_coverage_and_graph(self):
        p=np.array([[10.,10.]]*25+[[90.,90.]]*25)
        s=evaluate(prepare(p),range(1,26))
        self.assertEqual(s['alive_count'],25);self.assertEqual(s['reachable'],0)
        self.assertEqual(s['C_eff_pct'],0);self.assertGreater(s['C_area_pct'],0)
        self.assertEqual(s['component_count'],2)

    def test_articulation_disconnected_graph_and_isolated_sink(self):
        adj=[[1],[0,2],[1],[4],[3,5],[4],[]];active=np.ones(7,dtype=bool)
        cuts,groups=articulation_and_components(adj,active)
        self.assertEqual(cuts,[1,4]);self.assertEqual(sorted(map(len,groups)),[1,3,3])

    def test_cluster_bootstrap_preserves_replication(self):
        a=np.array([[1.,2.],[10.,12.],[20.,25.]])
        w=bootstrap_weights(3,1000,123)
        original=summary_from_clusters(a,w);duplicated=summary_from_clusters(np.repeat(a,10,axis=1),w)
        np.testing.assert_allclose(original['ci95'],duplicated['ci95']);self.assertAlmostEqual(original['mean'],duplicated['mean'])
        self.assertEqual(original['clusters'],3);self.assertEqual(duplicated['clusters'],3)

    def test_holm_known_example(self):
        np.testing.assert_allclose(holm([.01,.04,.03]),[.03,.06,.06])
        self.assertEqual(holm([1.,0.]),[1.,0.])

class FailureOutputTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.summary=json.loads((OUT/'ozet.json').read_text(encoding='utf-8'))
        cls.ref=json.loads((OUT/'referans.json').read_text(encoding='utf-8'))
        with gzip.open(OUT/'tum_deneyler.json.gz','rt',encoding='utf-8') as f:cls.raw=json.load(f)
        cls.cases={(c['method'],c['seed']):c for c in cls.ref['cases']}
        cls.methods=cls.summary['protocol']['methods']

    def test_reference_unchanged_and_cardinality(self):
        digest=hashlib.sha256((ROOT/'veri/deneyler.json').read_bytes()).hexdigest()
        self.assertEqual(digest,self.ref['source_sha256']);self.assertEqual(digest,self.summary['source_sha256'])
        self.assertEqual(len(self.ref['cases']),400)
        counts=Counter(r['experiment'] for r in self.raw['records']);self.assertEqual(counts,{'random':12000,'regional':20000})
        groups=Counter((r['experiment'],r['method'],r['condition_index']) for r in self.raw['records'])
        self.assertTrue(all(n==(1000 if kind=='random' else 2500) for (kind,_,_),n in groups.items()))
        for m in self.methods:self.assertEqual({c['seed'] for c in self.ref['cases'] if c['method']==m},set(range(100)))

    def test_all_failure_masks_reproducible(self):
        p=self.summary['protocol'];u=np.load(OUT/'rastgele_uniformlar.npy',allow_pickle=False)
        for m in range(4):
            for seed in range(100):
                for trial in range(10):
                    expected=np.random.default_rng(np.random.SeedSequence([p['random_master_seed'],3101,m,seed,trial])).random(50)
                    np.testing.assert_array_equal(u[m,seed,trial],expected)
        for r in self.raw['records']:
            if r['experiment']=='random':
                expected=(np.flatnonzero(u[self.methods.index(r['method']),r['layout_seed'],r['trial_index']]<r['p'])+1).tolist()
            else:
                points=np.array(self.cases[(r['method'],r['layout_seed'])]['points'])
                expected=(np.flatnonzero(((points-np.array(r['center_m']))**2).sum(axis=1)<=r['R_f_m']**2)+1).tolist()
            self.assertEqual(r['failed_ids'],expected);self.assertEqual(r['failed_count'],len(expected));self.assertNotIn(51,expected)
        # Not fixed-five: this experiment contains multiple observed damage counts at p=.10.
        self.assertGreater(len({r['failed_count'] for r in self.raw['records'] if r.get('p')==.1}),1)

    def test_every_active_graph_with_networkx(self):
        matrices={}
        for key,c in self.cases.items():
            nodes=np.vstack([c['points'],[50,50]]);d2=((nodes[:,None]-nodes[None,:])**2).sum(axis=-1)
            rows,cols=np.where(np.triu(d2<=28**2,1));matrices[key]=list(zip(rows.tolist(),cols.tolist()))
        for r in self.raw['records']:
            failed={i-1 for i in r['failed_ids']};g=nx.Graph();g.add_nodes_from(i for i in range(51) if i not in failed)
            g.add_edges_from((a,b) for a,b in matrices[(r['method'],r['layout_seed'])] if a not in failed and b not in failed)
            lengths=nx.single_source_shortest_path_length(g,50);cuts=set(nx.articulation_points(g))
            self.assertEqual(r['edge_count'],g.number_of_edges());self.assertEqual(r['component_count'],nx.number_connected_components(g))
            self.assertEqual(r['articulation_count'],len(cuts));self.assertEqual(r['sink_is_articulation'],50 in cuts)
            self.assertEqual(r['articulation_sensor_ids'],sorted(i+1 for i in cuts if i<50))
            self.assertEqual(r['sink_critical_sensor_ids'],sorted(i+1 for i in cuts if i<50 and i in lengths))
            self.assertEqual(r['hops'],[-2 if i in failed else lengths.get(i,-1) for i in range(51)])
            self.assertEqual(r['reachable'],len(lengths)-1)
            for i,parent in enumerate(r['parents']):
                if parent is not None:self.assertTrue(g.has_edge(i,parent-1));self.assertEqual(lengths[parent-1]+1,lengths[i])
            for critical in r['sink_critical_sensor_ids']:
                if r['layout_seed']==0:
                    removed=g.copy();removed.remove_node(critical-1)
                    reached=set(nx.node_connected_component(removed,50))
                    self.assertTrue((set(lengths)-{critical-1})-reached)

    def test_coverage_against_old_function_and_ratio_definitions(self):
        from onceki_analiz import coverage_mask
        for r in self.raw['records']:
            self.assertLessEqual(r['C_eff_pct'],r['C_area_pct']+1e-10)
            self.assertEqual(r['R_sink_pct'],r['reachable']*2.)
            self.assertEqual(r['R_alive_pct'],r['reachable']/r['alive_count']*100 if r['alive_count'] else None)
            if r['layout_seed'] in [0,42] and r['trial_index'] in [0,4]:
                points=np.array(self.cases[(r['method'],r['layout_seed'])]['points']);alive=np.ones(50,bool);alive[np.array(r['failed_ids'],int)-1]=False
                reach=np.array(r['hops'][:50])>=0
                self.assertAlmostEqual(r['C_area_pct'],coverage_mask(points[alive],.5).mean()*100)
                self.assertAlmostEqual(r['C_eff_pct'],coverage_mask(points[reach],.5).mean()*100)

    def test_nested_damage_monotonic_metrics(self):
        groups={}
        for r in self.raw['records']:groups.setdefault((r['method'],r['layout_seed'],r['experiment'],r['trial_index']),[]).append(r)
        for rows in groups.values():
            rows.sort(key=lambda r:r['condition_index']);previous=None
            for r in rows:
                if previous:
                    self.assertTrue(set(previous['failed_ids'])<=set(r['failed_ids']))
                    for field in ['C_area_pct','R_sink_pct','C_eff_pct']:self.assertLessEqual(r[field],previous[field]+1e-10)
                previous=r

    def test_baseline_tests_and_cluster_summaries(self):
        weights=np.load(OUT/'bootstrap_agirliklari.npy',allow_pickle=False)
        self.assertEqual(weights.shape,(10000,100));np.testing.assert_allclose(weights.sum(axis=1),1)
        for row in self.summary['comparisons']:
            a=[r[row['metric']] for r in self.raw['baseline'][row['method_a']]];b=[r[row['metric']] for r in self.raw['baseline'][row['method_b']]]
            test=ttest_rel(a,b);self.assertAlmostEqual(row['p_raw'],test.pvalue);self.assertAlmostEqual(row['t_statistic'],test.statistic)
            diff=np.array(a)-b;self.assertAlmostEqual(row['mean_difference_pp'],statistics.mean(diff))
            self.assertAlmostEqual(row['cohen_dz'],statistics.mean(diff)/statistics.stdev(diff))
        adjusted=holm([r['p_raw'] for r in self.summary['comparisons']]);np.testing.assert_allclose(adjusted,[r['p_holm'] for r in self.summary['comparisons']])
        for kind in ['random','regional']:
            for m in self.methods:
                for cond,s in self.summary['failure_summary'][kind][m].items():
                    rows=[r for r in self.raw['records'] if r['method']==m and r['experiment']==kind and r['condition_index']==int(cond)]
                    for field in ['C_area_pct','R_sink_pct','C_eff_pct','articulation_count']:
                        values=[r[field] for r in rows];clusters=np.array([statistics.mean([r[field] for r in rows if r['layout_seed']==seed]) for seed in range(100)])
                        np.testing.assert_allclose(np.quantile(weights@clusters,[.025,.975]),s[field]['ci95'])
                        self.assertAlmostEqual(s[field]['mean'],statistics.mean(values));self.assertAlmostEqual(s[field]['std'],statistics.stdev(values))

if __name__=='__main__':unittest.main(verbosity=2)
