"""PDF önizlemesi ve tarayıcı için bağımsız 1 m arıza maskesi referansları."""
from pathlib import Path
import sys,json,gzip
import numpy as np
import pymupdf
from PIL import Image

WORKSPACE=Path(__file__).resolve().parents[1];ROOT=WORKSPACE/'proje';OUT=ROOT/'dogrulama/ariza_v3'
OUT.mkdir(exist_ok=True,parents=True)
sys.path.insert(0,str(ROOT/'kod'))
from onceki_analiz import coverage_mask
pdf=pymupdf.open(ROOT/'rapor/ariza_v3_raporu.pdf')
contact=Image.new('RGB',(1600,550*((len(pdf)+3)//4)),'#ddd');bad=[]
pages=WORKSPACE/'arsiv/gelistirme/ariza_v3_pdf';pages.mkdir(exist_ok=True,parents=True)
for i,page in enumerate(pdf):
    pix=page.get_pixmap(matrix=pymupdf.Matrix(.65,.65));im=Image.frombytes('RGB',[pix.width,pix.height],pix.samples);im.thumbnail((390,525));contact.paste(im,((i%4)*400,(i//4)*550))
    page.get_pixmap(matrix=pymupdf.Matrix(1.3,1.3)).save(pages/f'sayfa_{i+1}.png')
    if '\ufffd' in page.get_text():bad.append(i+1)
contact.save(OUT/'pdf_onizleme.png')
reference=json.loads((ROOT/'veri/ariza_v3/referans.json').read_text(encoding='utf-8'))
cases={(c['method'],c['seed']):c for c in reference['cases']}
with gzip.open(ROOT/'veri/ariza_v3/tum_deneyler.json.gz','rt',encoding='utf-8') as f:raw=json.load(f)
refs=[]
for r in raw['records']:
    if r['layout_seed'] not in [0,42]:continue
    if r['experiment']=='random' and r['trial_index'] not in [0,9]:continue
    if r['experiment']=='regional' and r['trial_index'] not in [0,12,24]:continue
    p=np.array(cases[(r['method'],r['layout_seed'])]['points']);alive=np.ones(50,bool);alive[np.array(r['failed_ids'],int)-1]=False;reach=np.array(r['hops'][:50])>=0
    refs.append(dict(method=r['method'],seed=r['layout_seed'],kind=0 if r['experiment']=='random' else 1,condition=r['condition_index'],trial=r['trial_index'],geometric_cells=int(coverage_mask(p[alive],1).sum()),effective_cells=int(coverage_mask(p[reach],1).sum())))
(OUT/'gorsel_maske_referansi.json').write_text(json.dumps(refs),encoding='utf-8')
print(json.dumps(dict(pdf_pages=len(pdf),replacement_character_pages=bad,visual_references=len(refs))))
