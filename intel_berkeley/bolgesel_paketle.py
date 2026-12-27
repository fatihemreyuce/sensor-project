"""Bölgesel arıza hazırlık paketini üret: CSV'ler, rapor (MD/PDF), görüntüleyici ve ZIP.

Gereken araçlar: PdfLaTeX (tikz, booktabs, lmodern) ve networkx.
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


def rows(name, base=OUT):
    with (base / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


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


def report_pdf():
    import bolgesel_latex
    bolgesel_latex.write_report()
    for _ in range(2):
        subprocess.run(["pdflatex", "--interaction=nonstopmode", "--halt-on-error", "rapor_hazirlik.tex"],
                       cwd=OUT, check=True, stdout=subprocess.DEVNULL)
    for ext in ("aux", "log", "out"):
        (OUT / f"rapor_hazirlik.{ext}").unlink(missing_ok=True)


README = """# Intel Berkeley · Bölgesel arıza hazırlığı

Hocaya iletilecek ilk üç adımın çıktıları. Arıza sonrası dayanıklılık simülasyonu bu pakette yoktur.

- `rapor_hazirlik.pdf`: kısa hazırlık raporu. `rapor_hazirlik.tex` TeXstudio'da PdfLaTeX ile derlenir; `sekil_*.tex` dosyaları aynı klasörde kalmalıdır.
- `simulasyon.html`: çevrimdışı görüntüleyici. Tarayıcıda açın. Merkezi ve yarıçapı seçerek etkilenen sensörleri, arıza öncesi referans ölçütleri ve yarıçap özetini görürsünüz.
- `csv/`: tüm tablolar.
  - `referans_olculmus_graf.csv`, `referans_disk_graf.csv`: arıza öncesi bağlantısallık ölçütleri.
  - `merkezler.csv`: 588 arıza merkezi (28 × 21 ızgara).
  - `senaryolar.csv`: 2940 senaryo. Merkez, R_f, etkilenen sensörler, etkilenen ve çalışan sayısı, küme kimliği.
  - `benzersiz_kumeler.csv`: 1375 farklı arızalı sensör kümesi ve hangi senaryolarca paylaşıldığı.
  - `yaricap_etki_ozeti.csv`, `sensor_maruziyet.csv`, `protokol.json`.
- `kod/`: üretim betikleri. `python bolgesel_hazirlik.py` tabloları, `python bolgesel_paketle.py` bu paketi yeniden üretir
  (`intel_berkeley/` klasöründen çalıştırın; ham veri `ham/` altında olmalı; networkx ve PdfLaTeX gerekir).
"""


def main():
    H.main()
    data = viewer_data()
    viewer(data)
    report_pdf()
    if PKG.exists():
        shutil.rmtree(PKG)
    (PKG / "csv").mkdir(parents=True)
    (PKG / "kod").mkdir()
    for p in OUT.glob("*.csv"):
        shutil.copy2(p, PKG / "csv" / p.name)
    shutil.copy2(OUT / "protokol.json", PKG / "csv" / "protokol.json")
    for name in ("rapor_hazirlik.pdf", "rapor_hazirlik.tex", "sekil_yerlesim.tex", "sekil_etki.tex", "simulasyon.html"):
        shutil.copy2(OUT / name, PKG / name)
    for name in ("bolgesel_hazirlik.py", "bolgesel_latex.py", "bolgesel_paketle.py"):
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
