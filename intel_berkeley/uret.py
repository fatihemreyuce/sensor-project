"""Tek komutta analiz, doğrulama, HTML, LaTeX PDF ve teslim ZIP'i üret."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "sonuclar"


def run(*args):
    subprocess.run(args, cwd=ROOT, check=True)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def check_raw():
    manifest = json.loads((ROOT / "ham_kaynaklar.json").read_text(encoding="utf-8"))
    for name, metadata in manifest["files"].items():
        if digest(ROOT / "ham" / name) != metadata["sha256"]:
            raise ValueError(f"SHA-256 uyuşmazlığı: {name}")


def condensed(ids):
    numbers = list(map(int, ids.split()))
    runs = []
    for n in numbers:
        if runs and n == runs[-1][-1] + 1:
            runs[-1].append(n)
        else:
            runs.append([n])
    return ", ".join(str(run[0]) if len(run) == 1 else f"{run[0]}--{run[-1]}" for run in runs) or "---"


def table():
    with (OUT / "sink_esik_ozeti.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    cells = []
    for r in rows:
        share = f"{float(r['sensor_pair_reachable_share'])*100:.2f}".replace(".",",")
        cells.append(" & ".join([r["tau"].replace(".",","), r["direct"],r["multihop_only"],
                                 r["unreachable"],r["sink_fraction"],share,r["hop_distribution"] or "---",
                                 condensed(r["unreachable_ids"])]) + r" \\")
    header = r"""\begin{table}[!htbp]\centering\small
\setlength{\tabcolsep}{3pt}
\begin{tabular}{rrrrrrlp{3.0cm}}
\toprule
\(\tau\) & \shortstack{Doğrudan} & \shortstack{Çok\\atlamalı} & \shortstack{Erişe-\\meyen} & \shortstack{Sink\\erişimi} & \shortstack{Sensör\\çiftleri (\%)} & \shortstack{Hop:sensör\\sayısı} & Erişemeyen ID\\
\midrule
"""
    footer = r"""
\bottomrule
\end{tabular}
\caption{Sink erişimi ve sensörler arası yönlü çift erişimi. Kimlik aralıkları uçları içerir.}
\end{table}
"""
    (OUT / "sink_tablo.tex").write_text(header + "\n".join(cells) + footer, encoding="utf-8")


def summaries():
    return {p.name: digest(p) for p in OUT.iterdir() if p.suffix in {".csv", ".json", ".graphml"}}


def compile_report():
    latex = shutil.which("pdflatex")
    if not latex and os.name == "nt":
        latex = Path(os.environ["LOCALAPPDATA"]) / "Programs/MiKTeX/miktex/bin/x64/pdflatex.exe"
    if not latex or not Path(latex).exists():
        raise FileNotFoundError("PdfLaTeX bulunamadı.")
    for _ in range(2):
        run(str(latex), "-interaction=batchmode", "-halt-on-error", "rapor.tex")


def package():
    dest = ROOT.parent / "teslim/Intel_Berkeley_Ilk_Asama.zip"
    dest.parent.mkdir(exist_ok=True)
    staged = dest.with_suffix(".tmp")
    files = [ROOT / name for name in ("README.md","analiz.py","dogrula.py","uret.py","web_paketle.py",
                                       "requirements.txt","protokol.json","ham_kaynaklar.json","veri_sozlugu.md",
                                       "rapor.tex","rapor.pdf","simulasyon.html","web/index.html","web/app.js")]
    manifest = json.loads((ROOT / "ham_kaynaklar.json").read_text(encoding="utf-8"))
    files.extend(ROOT / "ham" / name for name in manifest["files"])
    files.extend(sorted(OUT.iterdir()))
    with ZipFile(staged,"w",ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path,(Path(ROOT.name) / path.relative_to(ROOT)).as_posix(),
                          compress_type=ZIP_STORED if path.suffix==".gz" else ZIP_DEFLATED)
    with ZipFile(staged) as archive:
        assert archive.testzip() is None
        assert b'href="rapor.pdf"' in archive.read(f"{ROOT.name}/simulasyon.html")
        assert archive.read(f"{ROOT.name}/rapor.pdf").startswith(b"%PDF")
    staged.replace(dest)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tekrar", action="store_true", help="İkinci çalıştırmanın veri çıktısı özetlerini karşılaştır.")
    args = parser.parse_args()
    from analiz import download
    download()
    check_raw()
    run(sys.executable, "analiz.py")
    run(sys.executable, "dogrula.py")
    if args.tekrar:
        first = summaries()
        run(sys.executable, "analiz.py")
        run(sys.executable, "dogrula.py")
        assert summaries() == first, "Analiz çıktıları iki koşuda aynı değil."
        print(f"{len(first)} veri çıktısı iki koşuda bayt düzeyinde aynı.", flush=True)
    table()
    run(sys.executable, "web_paketle.py")
    compile_report()
    package()


if __name__ == "__main__":
    main()
