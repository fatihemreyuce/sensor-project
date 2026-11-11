import unittest,json
from pathlib import Path
import numpy as np
import networkx as nx
from cekirdek import layout,evaluate,COUNTS,geometry

ROOT=Path(__file__).resolve().parents[1]

class LayoutTests(unittest.TestCase):
    def test_count_bounds_unique(self):
        for key in ['random42','random14','square','triangular','vogel']:
            p=layout(key)
            self.assertEqual(p.shape,(50,2));self.assertEqual(len(np.unique(p,axis=0)),50)
            self.assertTrue(((p>=0)&(p<=100)).all())

    def test_square_rows(self):
        p=layout('square');rows=np.unique(p[:,1]);self.assertEqual(len(rows),7)
        self.assertEqual([sum(p[:,1]==y) for y in rows],list(COUNTS))
        for y in rows:
            x=p[p[:,1]==y,0];self.assertAlmostEqual((x.min()+x.max())/2,50)
            np.testing.assert_allclose(np.diff(x),12.5)

    def test_triangular_lattice(self):
        p=layout('triangular');origin=p[0]
        j=(p[:,1]-origin[1])/(np.sqrt(3)*12.5/2)
        i=(p[:,0]-origin[0])/12.5-j/2
        np.testing.assert_allclose(j,np.round(j),atol=1e-12)
        np.testing.assert_allclose(i,np.round(i),atol=1e-12)
        self.assertAlmostEqual(geometry(p)['nearest_min_m'],12.5)

    def test_vogel_polar_contract(self):
        p=layout('vogel')-50;i=np.arange(50)
        np.testing.assert_allclose((p*p).sum(axis=1),2500*(i+.5)/50)
        expected=i*np.pi*(3-np.sqrt(5))
        np.testing.assert_allclose(p[:,0],np.linalg.norm(p,axis=1)*np.cos(expected))

    def test_original_regression(self):
        a,_=evaluate(layout('random42'));b,_=evaluate(layout('random14'))
        self.assertEqual((a['edge_count'],a['reachable'],a['geometric_pct']),(250,50,87.55))
        self.assertEqual((b['edge_count'],b['reachable'],b['effective_pct']),(234,42,68.54))

    def test_all_exported_states_with_networkx(self):
        data=json.loads((ROOT/'veri/simulasyon_verisi.json').read_text(encoding='utf-8'))
        for key,item in data['layouts'].items():
            p=layout(key);nodes=np.vstack([p,[50,50]])
            d=np.linalg.norm(nodes[:,None]-nodes[None,:],axis=-1)
            xx,yy=np.meshgrid(np.arange(100)+.5,np.arange(100)+.5)
            disk=np.array([(xx-x)**2+(yy-y)**2<=144 for x,y in p])
            previous=set()
            for radius,s in item['states'].items():
                rows,cols=np.where(np.triu(d<=int(radius),1));g=nx.Graph();g.add_nodes_from(range(51));g.add_edges_from(zip(rows.tolist(),cols.tolist()))
                distances=nx.single_source_shortest_path_length(g,50)
                self.assertEqual(s['hops'],[distances.get(i,-1) for i in range(51)])
                self.assertEqual(s['edge_count'],g.number_of_edges());self.assertEqual(s['component_count'],nx.number_connected_components(g))
                reachable={i for i in distances if i<50};self.assertTrue(previous<=reachable);previous=reachable
                geo=disk.any(axis=0);eff=disk[sorted(reachable)].any(axis=0) if reachable else np.zeros_like(geo)
                mask=np.concatenate([np.full(count,status,dtype=np.uint8) for status,count in s['mask_rle']]).reshape(100,100)
                np.testing.assert_array_equal(mask,geo.astype(int)+eff.astype(int))
                self.assertAlmostEqual(s['effective_pct'],eff.mean()*100)
                self.assertLessEqual(s['effective_pct'],s['geometric_pct'])
                for i,parent in enumerate(s['parents']):
                    if parent is not None:
                        self.assertTrue(g.has_edge(i,parent-1));self.assertEqual(s['hops'][parent-1]+1,s['hops'][i])

if __name__=='__main__':unittest.main(verbosity=2)
