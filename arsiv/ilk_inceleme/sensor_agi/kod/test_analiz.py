import unittest
import numpy as np
from analiz import graph,bfs,components,coverage_mask,analyze,union_area

class ModelTests(unittest.TestCase):
    def test_threshold(self):
        a=graph(np.array([[0.,0.],[28.,0.],[28.001,0.]]),28)
        self.assertIn(1,a[0]);self.assertNotIn(2,a[0]);self.assertNotIn(0,a[0])
    def test_bfs_multihop_and_unreachable(self):
        h,p,o=bfs([[1],[0,2],[1],[]],0)
        self.assertEqual(h.tolist(),[0,1,2,-1]);self.assertEqual(p,[-1,0,1,-1])
    def test_components_isolated(self):
        self.assertEqual(list(map(len,components([[1],[0],[],[]]))),[2,1,1])
    def test_empty_coverage(self):
        self.assertFalse(coverage_mask(np.empty((0,2))).any())
    def test_duplicate_sensor(self):
        np.testing.assert_array_equal(coverage_mask([[50,50]]),coverage_mask([[50,50],[50,50]]))
    def test_circle_integral(self):
        a,_=union_area([[50,50]]);b,_=union_area([[0,0]])
        self.assertAlmostEqual(a,np.pi*144,places=4);self.assertAlmostEqual(b,np.pi*36,places=4)
    def test_original_seed42(self):
        r,*_=analyze(42)
        self.assertEqual((r['edge_count'],r['reachable'],r['component_sizes']),(250,50,[51]))
        self.assertAlmostEqual(r['geometric_pct'],87.55);self.assertEqual(r['geometric_pct'],r['effective_pct'])
    def test_disconnected_seed14(self):
        r,*_=analyze(14)
        self.assertEqual((r['edge_count'],r['reachable'],r['component_sizes']),(234,42,[43,8]))
        self.assertAlmostEqual(r['geometric_pct'],81.35);self.assertAlmostEqual(r['effective_pct'],68.54)
    def test_graph_independent_union_find(self):
        for seed in range(20):
            points=np.vstack([np.random.default_rng(seed).uniform(0,100,(50,2)),[50,50]])
            for radius in [0,12,28,200]:
                adj=graph(points,radius);parent=list(range(51))
                def find(a):
                    while a!=parent[a]:a=parent[a]
                    return a
                distances=np.linalg.norm(points[:,None]-points[None,:],axis=-1)
                rows,cols=np.where(np.triu(distances<=radius,1))
                for i,j in zip(rows,cols):parent[find(int(i))]=find(int(j))
                expected={i for i in range(51) if find(i)==find(50)}
                h,_,_=bfs(adj,50)
                self.assertEqual(set(np.where(h>=0)[0]),expected)
                self.assertEqual(len(components(adj)),len({find(i) for i in range(51)}))
                self.assertEqual(sum(map(len,adj))//2,len(rows))
    def test_monotonic_communication(self):
        points=np.vstack([np.random.default_rng(14).uniform(0,100,(50,2)),[50,50]])
        previous=set();previous_mask=coverage_mask([])
        for r in [0,12,20,28,35,200]:
            h,_,_=bfs(graph(points,r),50); reached=set(np.where(h[:50]>=0)[0]);self.assertTrue(previous<=reached)
            mask=coverage_mask(points[:50][h[:50]>=0]);self.assertFalse(np.any(previous_mask & ~mask));previous=reached;previous_mask=mask
    def test_effective_subset(self):
        r,p,a,h,*_=analyze(14)
        full=coverage_mask(p);eff=coverage_mask(p[h[:50]>=0]);self.assertFalse(np.any(eff & ~full))
    def test_sink_not_sensing(self):
        # Sink alone can relay but adds no sensing disk.
        a=graph(np.array([[50.,50.]]),28);h,_,_=bfs(a,0)
        self.assertEqual(h.tolist(),[0]);self.assertEqual(coverage_mask([]).mean(),0)
if __name__=='__main__':unittest.main(verbosity=2)
