from pathlib import Path
import sys, json, csv, hashlib
import numpy as np
import pymupdf

workspace = Path(__file__).resolve().parents[1]
root = workspace / 'arsiv' / 'ilk_inceleme' / 'sensor_agi'
out = workspace / 'arsiv' / 'gelistirme' / 'inceleme_ciktilari'
out.mkdir(exist_ok=True, parents=True)
sys.path.insert(0, str(root / 'kod'))
from analiz import analyze, coverage_mask, union_area

saved = json.loads((root/'veri/sonuclar.json').read_text(encoding='utf-8'))
for case in saved['cases']:
    seed = case['seed']
    result, points, adj, hops, parents, order = analyze(seed)
    for key, value in result.items():
        if isinstance(value, float): assert np.isclose(value, case[key]), key
        else: assert value == case[key], key
    rows = list(csv.DictReader((root/f'veri/seed_{seed}_dugumler.csv').open()))
    nodes = np.vstack([points, [50,50]])
    for i, row in enumerate(rows):
        assert np.array_equal(nodes[i], [float(row['x_m']),float(row['y_m'])])
        assert int(row['hops']) == hops[i]
        assert row['parent_id'] == (str(parents[i]+1) if parents[i]>=0 else '')
    edges = {(i+1,j+1) for i in range(51) for j in adj[i] if j>i}
    csv_edges = {(int(r['source_id']),int(r['target_id'])) for r in csv.DictReader((root/f'veri/seed_{seed}_kenarlar.csv').open())}
    assert edges == csv_edges
    for name, subset in [('geometric',points),('effective',points[hops[:50]>=0])]:
        grid = float(coverage_mask(subset,.1).mean()*100)
        area, err = union_area(subset)
        assert np.isclose(grid,case[f'fine_grid_{name}_pct'])
        assert np.isclose(area/100,case[f'integral_{name}_pct'])
    print(f'Seed {seed}: results, coordinates, edges, parents, fine grid, integral OK', flush=True)

rows = [analyze(seed)[0] for seed in range(1000)]
summary = dict(seed_range=[0,999], fully_reachable=sum(r['reachable']==50 for r in rows), disconnected=sum(r['reachable']<50 for r in rows), first_disconnected_seed=next(r['seed'] for r in rows if r['reachable']<50))
for key,field in [('mean_reachable','reachable'),('mean_edges','edge_count'),('mean_geometric_pct','geometric_pct'),('mean_effective_pct','effective_pct'),('mean_gap_pp','gap_pp')]: summary[key]=float(np.mean([r[field] for r in rows]))
summary['max_gap_pp']=max(r['gap_pp'] for r in rows)
expected=json.loads((root/'veri/bin_seed_ozeti.json').read_text())
for key,value in summary.items(): assert np.allclose(value,expected[key]), key
print('1000 seed summary OK', flush=True)

for file in root.glob('*.pdf'):
    doc=pymupdf.open(file)
    texts=[page.get_text() for page in doc]
    (out/(file.stem+'.txt')).write_text('\n'.join(texts),encoding='utf-8')
    thumbnails=[]
    from PIL import Image, ImageOps, ImageDraw
    for i,page in enumerate(doc):
        pix=page.get_pixmap(matrix=pymupdf.Matrix(.6,.6),alpha=False)
        im=Image.frombytes('RGB',[pix.width,pix.height],pix.samples)
        tile=Image.new('RGB',(380,540),'#cccccc')
        im.thumbnail((370,510)); tile.paste(im,((380-im.width)//2,20))
        ImageDraw.Draw(tile).text((10,525),f'{i+1}',fill='black')
        thumbnails.append(tile)
    sheet=Image.new('RGB',(380*4,540*((len(thumbnails)+3)//4)),'white')
    for i,tile in enumerate(thumbnails): sheet.paste(tile,((i%4)*380,(i//4)*540))
    sheet.save(out/(file.stem+'.png'))
    print(file.name, 'pages=',len(doc),'text_chars=',sum(map(len,texts)), flush=True)
