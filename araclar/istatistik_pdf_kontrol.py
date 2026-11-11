from pathlib import Path
import json
import pymupdf
import numpy as np
from PIL import Image
import sys

ROOT=Path(__file__).resolve().parents[1]
PACKAGE=ROOT/'proje'
out=ROOT/'arsiv/gelistirme/inceleme_ciktilari/istatistik_pdf';out.mkdir(exist_ok=True,parents=True)
doc=pymupdf.open(PACKAGE/'rapor/istatistiksel_rapor.pdf')
sheet=Image.new('RGB',(1600,550*((len(doc)+3)//4)),'#ddd');bad=[]
for i,page in enumerate(doc):
    pix=page.get_pixmap(matrix=pymupdf.Matrix(.65,.65));im=Image.frombytes('RGB',[pix.width,pix.height],pix.samples);im.thumbnail((390,525));sheet.paste(im,((i%4)*400,(i//4)*550))
    page.get_pixmap(matrix=pymupdf.Matrix(1.3,1.3)).save(str(out/f'sayfa_{i+1}.png'))
    if '\ufffd' in page.get_text():bad.append(i+1)
sheet.save(out/'tum_sayfalar.png')
sys.path.insert(0,str(PACKAGE/'kod'))
from onceki_analiz import coverage_mask
d=json.loads((PACKAGE/'veri/deneyler.json').read_text(encoding='utf-8'));refs=[]
for c in d['cases']:
    if c['seed'] not in [0,14,42,99] or c['family'] not in ['random','seeded_transform']:continue
    points=np.array(c['points']);geo=int(coverage_mask(points,1).sum())
    for rc in [12,28,40]:
        reach=np.array(c['states'][str(rc)]['hops'][:50])>=0
        refs.append(dict(case_id=c['id'],rc=rc,geo=geo,eff=int(coverage_mask(points[reach],1).sum())))
(PACKAGE/'dogrulama/gorsel_maske_referansi.json').write_text(json.dumps(refs),encoding='utf-8')
print(json.dumps(dict(pdf_pages=len(doc),replacement_character_pages=bad,visual_mask_references=len(refs))))
