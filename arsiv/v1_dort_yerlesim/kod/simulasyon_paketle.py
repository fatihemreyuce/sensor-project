from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
template=(ROOT/'simulasyon_sablon.html').read_text(encoding='utf-8')
data=(ROOT/'veri/simulasyon_verisi.json').read_text(encoding='utf-8')
json.loads(data)
assert template.count('__EXPERIMENT_DATA__')==1
(ROOT/'simulasyon.html').write_text(template.replace('__EXPERIMENT_DATA__',data.replace('</','<\\/')),encoding='utf-8')
print('İnternetsiz çalışabilen simulasyon.html oluşturuldu.')
