from pathlib import Path
import json,csv,hashlib

ROOT=Path(__file__).resolve().parents[1]
d=json.loads((ROOT/'veri/deneyler.json').read_text(encoding='utf-8'))
assert len(d['cases'])==1610
assert d['protocol_sha256']==hashlib.sha256((ROOT/'protokol.json').read_bytes()).hexdigest()
for m in d['methods']:
    seeded=[c for c in d['cases'] if c['method']==m and c['family'] in ['random','seeded_transform']]
    assert len(seeded)==100 and {c['seed'] for c in seeded}==set(range(100))
    assert d['seeded_summaries'][m]['28']['n']==100
raw=list(csv.DictReader((ROOT/'veri/ham_sonuclar.csv').open(encoding='utf-8-sig')))
assert len(raw)==14490
with (ROOT/'veri/tum_koordinatlar.csv').open(encoding='utf-8-sig') as f:
    reader=csv.DictReader(f);assert 'seed' in reader.fieldnames
    assert sum(1 for _ in reader)==1610*50
examples=list((ROOT/'veri/seed_ornekleri').glob('*.csv'));assert len(examples)==16
for file in examples:
    rows=list(csv.DictReader(file.open(encoding='utf-8-sig')))
    assert len(rows)==51 and rows[-1]['type']=='sink'
test=(ROOT/'dogrulama/test_sonucu.txt').read_text(encoding='utf-8-sig')
assert 'Ran 11 tests' in test and 'OK' in test and 'FAILED' not in test
for file in ['rapor/istatistiksel_rapor.pdf','simulasyon.html','README.md']:
    assert (ROOT/file).is_file()
ui=(ROOT/'simulasyon.html').read_text(encoding='utf-8')
assert '__EXPERIMENT_DATA__' not in ui and '__APP__' not in ui
print('Teslim kontrolü geçti: 4×100 seed, 16 örnek CSV, 80.500 koordinat, 14.490 sonuç, PDF ve çevrimdışı HTML.')
