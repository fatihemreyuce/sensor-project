from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,platform,importlib.metadata
ROOT=Path(__file__).resolve().parents[1]
files={}
for p in sorted(ROOT.rglob('*')):
    if p.is_file() and p.name!='manifest.json' and '__pycache__' not in p.parts and '.venv' not in p.parts:
        files[p.relative_to(ROOT).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
data=dict(created_at_utc=datetime.now(timezone.utc).isoformat(),python=platform.python_version(),
          versions={k:importlib.metadata.version(k) for k in ['numpy','scipy','matplotlib','reportlab','networkx']},
          schema_version=1,layout_version='v1',sha256=files)
(ROOT/'manifest.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print('Manifest:',len(files),'dosya')
