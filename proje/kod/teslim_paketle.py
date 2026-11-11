from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,zipfile,platform,importlib.metadata,shutil

ROOT=Path(__file__).resolve().parents[1]
files={}
for p in sorted(ROOT.rglob('*')):
    if p.is_file() and p.name!='manifest.json' and '__pycache__' not in p.parts and '.venv' not in p.parts:
        files[p.relative_to(ROOT).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
manifest=dict(created_at_utc=datetime.now(timezone.utc).isoformat(),protocol='wsn-failure-v3',python=platform.python_version(),versions={k:importlib.metadata.version(k) for k in ['numpy','scipy','matplotlib','networkx','reportlab']},sha256=files)
(ROOT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
delivery=ROOT.parent/'teslim'
delivery.mkdir(exist_ok=True)
shutil.copy2(ROOT/'rapor/ariza_v3_raporu.pdf',delivery/'Sensor_Agi_Karsilastirma_ve_Ariza_Raporu_v3.pdf')
dest=delivery/'Sensor_Agi_Istatistik_ve_Ariza_Teslim_v3.zip'
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(ROOT.rglob('*')):
        if p.is_file() and '__pycache__' not in p.parts and '.venv' not in p.parts:z.write(p,str(Path(ROOT.name)/p.relative_to(ROOT)))
with zipfile.ZipFile(dest) as z:assert z.testzip() is None
print('Paket:',dest,'|',len(files)+1,'dosya |',dest.stat().st_size,'bayt')
