from pathlib import Path
import json,base64
ROOT=Path(__file__).resolve().parents[1]
UI=ROOT/'arayuz'
template=(UI/'simulasyon_sablon.html').read_text(encoding='utf-8')
replacements={
 '__STYLE__':(UI/'ui.css').read_text(encoding='utf-8')+'\n'+(UI/'ui_ek.css').read_text(encoding='utf-8'),
 '__EXPERIMENT_DATA__':(ROOT/'veri/deneyler.json').read_text(encoding='utf-8').replace('</','<\\/'),
 '__APP__':(UI/'ui.js').read_text(encoding='utf-8')}
for key,name in [('__CHART_RANDOM__','rastgele_dagilim.png'),('__CHART_DISTRIBUTIONS__','kapsama_dagilimlari.png'),('__CHART_RADIUS__','menzil_karsilastirma.png'),('__CHART_PHASE__','yonelim_faz.png')]:
    replacements[key]='data:image/png;base64,'+base64.b64encode((ROOT/'gorseller'/name).read_bytes()).decode()
for key,value in replacements.items():
    assert template.count(key)==1,key
    template=template.replace(key,value)
(ROOT/'simulasyon.html').write_text(template,encoding='utf-8')
print('Tek HTML içinde çevrimdışı simülasyon oluşturuldu.')
