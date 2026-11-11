from pathlib import Path
import pymupdf
from PIL import Image
root=Path(__file__).resolve().parents[1]
doc=pymupdf.open(root/'arsiv/v1_dort_yerlesim/rapor/dort_yerlesim_raporu.pdf')
out=root/'arsiv/gelistirme/inceleme_ciktilari/rapor_kontrol';out.mkdir(exist_ok=True,parents=True)
sheet=Image.new('RGB',(1600,550*((len(doc)+3)//4)),'#ddd')
for i,page in enumerate(doc):
    print(i+1,len(page.get_text()),page.get_text().splitlines()[:1])
    pix=page.get_pixmap(matrix=pymupdf.Matrix(.65,.65))
    im=Image.frombytes('RGB',[pix.width,pix.height],pix.samples);im.thumbnail((390,525))
    sheet.paste(im,((i%4)*400,(i//4)*550))
    page.get_pixmap(matrix=pymupdf.Matrix(1.4,1.4)).save(str(out/f'sayfa_{i+1}.png'))
sheet.save(root/'arsiv/gelistirme/inceleme_ciktilari/rapor_kontrol.png')
