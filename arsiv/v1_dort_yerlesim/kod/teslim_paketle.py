from pathlib import Path
import zipfile
ROOT=Path(__file__).resolve().parents[1]
dest=ROOT.parent/'dort_yerlesim_teslim.zip'
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(ROOT.rglob('*')):
        if p.is_file() and '__pycache__' not in p.parts and '.venv' not in p.parts:
            z.write(p,str(Path(ROOT.name)/p.relative_to(ROOT)))
with zipfile.ZipFile(dest) as z:
    assert z.testzip() is None
    print('ZIP:',len(z.namelist()),'dosya;',dest.stat().st_size,'bayt')
