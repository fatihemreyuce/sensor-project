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

# v3 failure extension: immutable reference, complete outputs, and scientific checks.
import gzip
v3=ROOT/'veri/ariza_v3'
r=json.loads((v3/'referans.json').read_text(encoding='utf-8'))
assert r['source_sha256']==hashlib.sha256((ROOT/'veri/deneyler.json').read_bytes()).hexdigest()
assert r['source_protocol_sha256']==hashlib.sha256((ROOT/'protokol.json').read_bytes()).hexdigest()
assert len(r['cases'])==400
cfg=json.loads((ROOT/'ayarlar/ariza_v3.json').read_text(encoding='utf-8'))
assert cfg['baseline_rc_m']==28 and cfg['sensing_radius_m']==12
assert cfg['random_repeats_per_layout']==10 and cfg['sink_alive_in_every_trial']
b=json.loads((v3/'simulasyon_ariza.json').read_text(encoding='utf-8'))
assert len(b['records'])==32000 and len(b['baseline_records'])==400
assert sum(x[2]==0 for x in b['records'])==12000
assert sum(x[2]==1 for x in b['records'])==20000
assert all(51 not in x[5] and x[17][50]==0 for x in b['records'])
assert len(list(csv.DictReader((v3/'yontem_karsilastirmalari.csv').open(encoding='utf-8-sig'))))==12
for n in ['tum_deneyler.json.gz','ham_ariza_sonuclari.csv','ozet.json','bootstrap_agirliklari.npy','rastgele_uniformlar.npy']:
    assert (v3/n).is_file()
t=(ROOT/'dogrulama/ariza_v3_test_sonucu.txt').read_text(encoding='utf-8-sig')
assert 'Ran 22 tests' in t and 'OK' in t and 'FAILED' not in t
browser=json.loads((ROOT/'dogrulama/ariza_v3/tarayici_sonucu.json').read_text(encoding='utf-8'))
assert browser['graph_edge_comparisons']==32000 and browser['visual_mask_comparisons']==96 and browser['all_equal']
assert (ROOT/'rapor/ariza_v3_raporu.pdf').stat().st_size>100000
for marker in ['__FAILURE_SECTION__','__FAILURE_CONTROLS__','__FAILURE_DATA__','__FAILURE_APP__']:
    assert marker not in ui
print('v3 verified: preserved source SHA-256; 400 baseline, 12000 random, 20000 regional; 22 tests; 32000 browser graphs and 96 coverage masks.')
