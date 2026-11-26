"""Kayıtlı deneylerden çevrimdışı v5 tarayıcı simülasyonu üretir."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / "proje/veri/ariza_v3"


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    protocol = json.loads((ROOT / "protokol.json").read_text(encoding="utf-8"))
    cases = json.loads((SOURCE / "referans.json").read_text(encoding="utf-8"))["cases"]
    points = {c["id"]: c["points"] for c in cases}
    masks = {key: {} for key in points}
    for row in rows(SOURCE / "ham_ariza_sonuclari.csv"):
        masks[row["case_id"]][":".join(row[k] for k in ("experiment", "condition_index", "trial_index"))] = json.loads(row["failed_ids"])
    assert len(points) == 400 and all(len(group) == 80 for group in masks.values())
    summary = {}
    for row in rows(ROOT / "sonuclar/ariza_ozet.csv"):
        key = ":".join(row[k] for k in ("method", "experiment", "condition", "metric", "rc_m"))
        summary[key] = [float(row[k]) if row[k] else None for k in ("mean", "ci95_low", "ci95_high")]
    data = dict(points=points, masks=masks, summary=summary, protocol=protocol,
                critical=rows(ROOT / "sonuclar/kritik_rc_ozet.csv"),
                control=rows(ROOT / "sonuclar/kontrol_koordinatlari.csv"),
                controlSummary=rows(ROOT / "sonuclar/kontrol_ozeti.csv"),
                cases={f'{c["method"]}:{c["seed"]}': c["id"] for c in cases})
    template = (ROOT / "web/index.html").read_text(encoding="utf-8")
    script = (ROOT / "web/app.js").read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    (ROOT / "simulasyon.html").write_text(template.replace("__DATA__", payload).replace("__APP__", script),
                                         encoding="utf-8")


if __name__ == "__main__":
    main()
