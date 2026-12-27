"""Bölgesel arıza hazırlık paketini üret: CSV'ler, rapor (MD/PDF), görüntüleyici ve ZIP.

Gereken araçlar: pandoc ve Chromium/Chrome (PDF için). Python tarafında yalnızca standart kütüphane
ve bolgesel_hazirlik.py bağımlılıkları (networkx).
"""
import csv
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile

import bolgesel_hazirlik as H

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "bolgesel"
PKG = ROOT.parent / "teslim" / "Intel_Berkeley_Bolgesel_Hazirlik"
CHROME = next((p for p in (os.environ.get("CHROME"), "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome",
                           shutil.which("google-chrome"), shutil.which("chromium")) if p and Path(p).exists()), None)


def rows(name, base=OUT):
    with (base / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def figures(data):
    """Bağımlılıksız SVG şekilleri."""
    X, Y = (lambda x: 552-12*x), (lambda y: 31+12*y)
    colors = dict(zip(H.RF, ("#2a9d8f", "#5a8f29", "#e9a100", "#d9622b", "#b3261e")))
    mid = min(data["centers"], key=lambda m: (m["x"]-20.5)**2 + (m["y"]-16)**2)
    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 620 440" font-family="sans-serif" font-size="11">',
         '<rect width="620" height="440" fill="#fff"/>']
    for m in data["centers"]:
        s.append(f'<circle cx="{X(m["x"]):.1f}" cy="{Y(m["y"]):.1f}" r="1.3" fill="#c0ccd8"/>')
    for rf in H.RF:
        s.append(f'<circle cx="{X(mid["x"]):.1f}" cy="{Y(mid["y"]):.1f}" r="{rf*12}" fill="none" stroke="{colors[rf]}" stroke-width="1.6"/>')
        s.append(f'<text x="{X(mid["x"])+rf*12*0.707+3:.1f}" y="{Y(mid["y"])-rf*12*0.707:.1f}" fill="{colors[rf]}" font-weight="700">R_f={rf} m</text>')
    for i, x, y in data["nodes"]:
        s.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="4.5" fill="#14685c"/>')
        s.append(f'<text x="{X(x):.1f}" y="{Y(y)-7:.1f}" text-anchor="middle" fill="#223a4b" font-size="9">{i}</text>')
    s.append(f'<circle cx="{X(mid["x"]):.1f}" cy="{Y(mid["y"]):.1f}" r="4" fill="#b3261e"/>')
    s.append('<text x="10" y="432" fill="#52676a">Gri noktalar: 588 merkez · yeşil: sensörler · kırmızı nokta: örnek merkez · (0,0) sağ üst, x sola, y aşağı artar</text></svg>')
    (OUT / "sekil_yerlesim.svg").write_text("\n".join(s), encoding="utf-8")

    summary = data["radius"]
    w, h, left = 620, 270, 70
    sx = lambda v: left + v*(w-left-30)/28
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="sans-serif" font-size="11">',
         f'<rect width="{w}" height="{h}" fill="#fff"/>']
    for v in range(0, 29, 4):
        s.append(f'<line x1="{sx(v):.1f}" y1="20" x2="{sx(v):.1f}" y2="215" stroke="#e1e8ef"/>')
        s.append(f'<text x="{sx(v):.1f}" y="232" text-anchor="middle" fill="#52676a">{v}</text>')
    s.append(f'<line x1="{sx(27):.1f}" y1="20" x2="{sx(27):.1f}" y2="215" stroke="#b3261e" stroke-dasharray="4 3"/>')
    s.append(f'<text x="{sx(27)-4:.1f}" y="16" text-anchor="end" fill="#b3261e">sensörlerin yarısı (27)</text>')
    for k, r in enumerate(summary):
        y = 45 + k*36
        lo, med, mean, hi = (float(r[c]) for c in ("min_failed", "median_failed", "mean_failed", "max_failed"))
        s.append(f'<text x="{left-10}" y="{y+4}" text-anchor="end" fill="#223a4b" font-weight="700">R_f = {r["R_f_m"]} m</text>')
        s.append(f'<line x1="{sx(lo):.1f}" y1="{y}" x2="{sx(hi):.1f}" y2="{y}" stroke="{colors[int(r["R_f_m"])]}" stroke-width="5" stroke-linecap="round" opacity=".55"/>')
        s.append(f'<rect x="{sx(med)-4:.1f}" y="{y-8}" width="8" height="16" fill="#223a4b"/>')
        s.append(f'<circle cx="{sx(mean):.1f}" cy="{y}" r="4" fill="#fff" stroke="#223a4b" stroke-width="1.6"/>')
        s.append(f'<text x="{sx(hi)+8:.1f}" y="{y+4}" fill="#52676a">{int(lo)}–{int(hi)}</text>')
    s.append(f'<text x="{(left+w-30)/2:.1f}" y="252" text-anchor="middle" fill="#52676a">Arıza bölgesinde kalan sensör sayısı (çizgi: en az–en çok, dolu kutu: ortanca, halka: ortalama)</text></svg>')
    (OUT / "sekil_etki.svg").write_text("\n".join(s), encoding="utf-8")


def viewer_data():
    centers = [dict(id=r["center_id"], ix=int(r["ix"]), iy=int(r["iy"]), x=float(r["x_m"]), y=float(r["y_m"]))
               for r in rows("merkezler.csv")]
    scen, set_counts = {}, {}
    for r in rows("senaryolar.csv"):
        scen[f'{r["R_f_m"]}|{r["center_id"][1:3].lstrip("0") or "0"}|{r["center_id"][4:].lstrip("0") or "0"}'] = dict(
            id=r["scenario_id"], set=r["set_id"], failed=[int(v) for v in r["failed_ids"].split()])
        set_counts[r["set_id"]] = set_counts.get(r["set_id"], 0) + 1
    protocol = json.loads((OUT / "protokol.json").read_text(encoding="utf-8"))
    return dict(
        nodes=[[int(r["id"]), float(r["x_m"]), float(r["y_m"])] for r in rows("konumlar.csv", ROOT / "sonuclar")],
        edges=[[int(r["sender"]), int(r["receiver"]), float(r["p"])] for r in rows("yonlu_kenarlar.csv", ROOT / "sonuclar")],
        centers=centers, scen=scen, setCounts=set_counts,
        grid=dict(nx=protocol["izgara"]["x_nokta"], ny=protocol["izgara"]["y_nokta"]),
        refM=rows("referans_olculmus_graf.csv"), refD=rows("referans_disk_graf.csv"),
        radius=rows("yaricap_etki_ozeti.csv"), rfs=list(H.RF), taus=[float(t) for t in H.TAUS], rcs=list(H.RC))


def viewer(data):
    template = (ROOT / "bolgesel_web/index.html").read_text(encoding="utf-8")
    script = (ROOT / "bolgesel_web/app.js").read_text(encoding="utf-8")
    payload = json.dumps(data, separators=(",", ":")).replace("<", "\\u003c")
    html = template.replace("__DATA__", payload).replace("__APP__", script)
    (OUT / "simulasyon.html").write_text(html, encoding="utf-8")


CSS = """@page{size:A4;margin:18mm 16mm}
body{font:10.5pt/1.5 'DejaVu Sans',Arial,sans-serif;color:#1f2d33;max-width:none;margin:0}
h1{font-size:19pt;line-height:1.2;margin:0 0 .6em;color:#14464a}h2{font-size:13pt;margin:1.4em 0 .4em;color:#14464a;border-bottom:1px solid #cad8e7;padding-bottom:.15em}
table{border-collapse:collapse;width:100%;font-size:9pt;margin:.7em 0;break-inside:avoid}th,td{border-bottom:1px solid #d5dfe8;padding:.3em .45em;text-align:right}
th{background:#eaf1f7}th:first-child,td:first-child{text-align:left}img{max-width:100%;break-inside:avoid;margin:.5em 0}
figure{margin:.8em 0;break-inside:avoid}figcaption{font-size:9pt;color:#52676a}code{font-size:9pt}li{margin:.25em 0}
"""


def report_pdf():
    css = Path(tempfile.mkdtemp()) / "rapor.css"
    css.write_text(CSS, encoding="utf-8")
    html = OUT / "rapor_hazirlik.html"
    subprocess.run(["pandoc", str(OUT / "rapor_hazirlik.md"), "-f", "gfm", "-t", "html5", "-s", "--embed-resources",
                    "--metadata", "pagetitle=Bölgesel arıza çalışması — hazırlık raporu", "--metadata", "lang=tr",
                    "-c", str(css), "-o", str(html)], check=True, cwd=OUT)
    if not CHROME:
        raise SystemExit("PDF için Chrome/Chromium bulunamadı")
    subprocess.run([CHROME, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={OUT / 'rapor_hazirlik.pdf'}", html.as_uri()], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    html.unlink()


README = """# Intel Berkeley · Bölgesel arıza hazırlığı

Hocaya iletilecek ilk üç adımın çıktıları. Arıza sonrası dayanıklılık simülasyonu bu pakette yoktur.

- `rapor_hazirlik.pdf` / `rapor_hazirlik.md`: kısa hazırlık raporu.
- `simulasyon.html`: çevrimdışı görüntüleyici. Tarayıcıda açın. Merkezi ve yarıçapı seçerek etkilenen sensörleri, arıza öncesi referans ölçütleri ve yarıçap özetini görürsünüz.
- `csv/`: tüm tablolar.
  - `referans_olculmus_graf.csv`, `referans_disk_graf.csv`: arıza öncesi bağlantısallık ölçütleri.
  - `merkezler.csv`: 588 arıza merkezi (28 × 21 ızgara).
  - `senaryolar.csv`: 2940 senaryo. Merkez, R_f, etkilenen sensörler, etkilenen ve çalışan sayısı, küme kimliği.
  - `benzersiz_kumeler.csv`: 1375 farklı arızalı sensör kümesi ve hangi senaryolarca paylaşıldığı.
  - `yaricap_etki_ozeti.csv`, `sensor_maruziyet.csv`, `protokol.json`.
- `kod/`: üretim betikleri. `python bolgesel_hazirlik.py` tabloları, `python bolgesel_paketle.py` bu paketi yeniden üretir
  (`intel_berkeley/` klasöründen çalıştırın; ham veri `ham/` altında olmalı; networkx, pandoc ve Chrome gerekir).
"""


def main():
    H.main()
    data = viewer_data()
    figures(data)
    viewer(data)
    report_pdf()
    if PKG.exists():
        shutil.rmtree(PKG)
    (PKG / "csv").mkdir(parents=True)
    (PKG / "kod").mkdir()
    for p in OUT.glob("*.csv"):
        shutil.copy2(p, PKG / "csv" / p.name)
    shutil.copy2(OUT / "protokol.json", PKG / "csv" / "protokol.json")
    for name in ("rapor_hazirlik.pdf", "rapor_hazirlik.md", "simulasyon.html", "sekil_yerlesim.svg", "sekil_etki.svg"):
        shutil.copy2(OUT / name, PKG / name)
    for name in ("bolgesel_hazirlik.py", "bolgesel_paketle.py"):
        shutil.copy2(ROOT / name, PKG / "kod" / name)
    shutil.copytree(ROOT / "bolgesel_web", PKG / "kod" / "bolgesel_web")
    (PKG / "README.md").write_text(README, encoding="utf-8")
    archive = PKG.parent / (PKG.name + ".zip")
    with ZipFile(archive, "w", ZIP_DEFLATED) as z:
        for p in sorted(PKG.rglob("*")):
            if p.is_file():
                z.write(p, Path(PKG.name) / p.relative_to(PKG))
    print("paket:", PKG, archive.stat().st_size, "bayt")


if __name__ == "__main__":
    main()
