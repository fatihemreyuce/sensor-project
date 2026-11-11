from pathlib import Path
import json,base64
ROOT=Path(__file__).resolve().parents[1]
UI=ROOT/'arayuz'
template=(UI/'simulasyon_sablon.html').read_text(encoding='utf-8')
replacements={
 '__STYLE__':(UI/'ui.css').read_text(encoding='utf-8')+'\n'+(UI/'ui_ek.css').read_text(encoding='utf-8')+'\n'+(UI/'ariza.css').read_text(encoding='utf-8'),
 '__EXPERIMENT_DATA__':(ROOT/'veri/deneyler.json').read_text(encoding='utf-8').replace('</','<\\/'),
 '__APP__':(UI/'ui.js').read_text(encoding='utf-8'),
 '__FAILURE_SECTION__':(UI/'ariza_ozet.html').read_text(encoding='utf-8'),
 '__FAILURE_CONTROLS__':(UI/'ariza_kontroller.html').read_text(encoding='utf-8'),
 '__FAILURE_DATA__':(ROOT/'veri/ariza_v3/simulasyon_ariza.json').read_text(encoding='utf-8').replace('</','<\\/'),
 '__FAILURE_APP__':(UI/'ariza.js').read_text(encoding='utf-8')}
for key,name in [('__CHART_RANDOM__','rastgele_dagilim.png'),('__CHART_DISTRIBUTIONS__','kapsama_dagilimlari.png'),('__CHART_RADIUS__','menzil_karsilastirma.png'),('__CHART_PHASE__','yonelim_faz.png')]:
    replacements[key]='data:image/png;base64,'+base64.b64encode((ROOT/'gorseller'/name).read_bytes()).decode()
for key,name in [('__FAIL_RANDOM_CHART__','rastgele_ariza_egri.png'),('__FAIL_REGIONAL_CHART__','bolgesel_ariza_egri.png'),('__FAIL_MAP15__','bolgesel_harita_15.png'),('__FAIL_MAP25__','bolgesel_harita_25.png')]:
    replacements[key]='data:image/png;base64,'+base64.b64encode((ROOT/'gorseller/ariza_v3'/name).read_bytes()).decode()
for key,value in replacements.items():
    assert template.count(key)==1,key
    template=template.replace(key,value)
(ROOT/'simulasyon.html').write_text(template,encoding='utf-8')
print('Tek HTML içinde çevrimdışı simülasyon oluşturuldu.')
