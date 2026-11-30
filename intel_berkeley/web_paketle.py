"""Analiz çıktılarından tek dosyalı, çevrimdışı graf gezgini üret."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "sonuclar"


def rows(name):
    with (OUT / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    nodes = [[int(r["id"]), float(r["x_m"]), float(r["y_m"])] for r in rows("konumlar.csv")]
    edges = [[int(r["sender"]), int(r["receiver"]), float(r["p"]), float(r["distance_m"])]
             for r in rows("yonlu_kenarlar.csv")]
    assert len(nodes) == 54 and len(edges) == 54 * 53
    data = dict(nodes=nodes, edges=edges, thresholds=rows("esik_ozeti.csv"),
                topology=rows("disk_topoloji.csv"), comparison=rows("disk_karsilastirma.csv"),
                sink=rows("sink_esik_ozeti.csv"), maximin=rows("sink_maximin.csv"),
                sinkHops=rows("sink_hop.csv"))
    template = (ROOT / "web/index.html").read_text(encoding="utf-8")
    script = (ROOT / "web/app.js").read_text(encoding="utf-8")
    payload = json.dumps(data, separators=(",", ":")).replace("<", "\\u003c")
    (ROOT / "simulasyon.html").write_text(template.replace("__DATA__", payload).replace("__APP__", script),
                                         encoding="utf-8")


if __name__ == "__main__":
    main()
