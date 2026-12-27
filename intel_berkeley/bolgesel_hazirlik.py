"""Bölgesel arıza çalışmasının hazırlık aşaması (simülasyon öncesi).

1) Ölçülmüş eşikli yönlü graf ve birim disk grafı için arıza öncesi referans ölçütleri.
2) Arıza yarıçapları R_f ve düzenli arıza merkezi ızgarası.
3) Her (merkez, R_f) senaryosu için etkilenen sensör kayıtları.

Tüm geometrik ve olasılık karşılaştırmaları tam aritmetikle (Fraction/Decimal) yapılır.
"""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import statistics

import networkx as nx

ROOT = Path(__file__).resolve().parent
RAW, PREV, OUT = ROOT / "ham", ROOT / "sonuclar", ROOT / "bolgesel"
IDS = tuple(range(1, 55))
TAUS = ("0.01", "0.05", "0.10", "0.20", "0.30", "0.50", "0.70", "0.90", "1.00")
RC = (2, 4, 6, 8, 10, 12, 15, 20, 25, 28, 35, 50)
RF = (3, 6, 9, 12, 15)
MAX_STEP = Fraction(min(RF), 2)  # ızgara aralığı en küçük R_f'nin yarısını aşmaz


def save(name, header, rows):
    with (OUT / name).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        writer.writerows(rows)


def ids_text(ids):
    return " ".join(map(str, sorted(ids)))


def num(value):
    """Fraction -> kısa, kesin onluk metin (gerekirse 6 basamak)."""
    if value.denominator == 1:
        return str(value.numerator)
    return f"{float(value):.6f}".rstrip("0").rstrip(".")


def load():
    coords = {}
    for line in (RAW / "mote_locs.txt").read_text().splitlines():
        sensor, x, y = line.split()
        coords[int(sensor)] = (Fraction(x), Fraction(y))
    assert sorted(coords) == list(IDS)
    probs, seen = {}, {}
    for line in (RAW / "connectivity.txt").read_text().splitlines():
        fields = line.split()
        if len(fields) != 3:
            continue
        a, b, p = int(fields[0]), int(fields[1]), Decimal(fields[2])
        if (a, b) in seen:
            assert seen[a, b] == p
            continue
        seen[a, b] = p
        if a in coords and b in coords and a != b:
            probs[a, b] = p
    return coords, probs


def measured_graph(probs, tau):
    g = nx.DiGraph()
    g.add_nodes_from(IDS)
    g.add_edges_from((a, b) for (a, b), p in probs.items() if p >= Decimal(tau))
    return g


def disk_graph(coords, radius):
    g = nx.DiGraph()
    g.add_nodes_from(IDS)
    limit = Fraction(radius) ** 2
    for a in IDS:
        for b in IDS:
            if a != b:
                dx, dy = coords[a][0]-coords[b][0], coords[a][1]-coords[b][1]
                if dx*dx + dy*dy <= limit:
                    g.add_edge(a, b)
    return g


def metrics(g):
    n = g.number_of_nodes()
    weak = sorted(nx.weakly_connected_components(g), key=lambda c: (-len(c), min(c)))
    strong = sorted(nx.strongly_connected_components(g), key=lambda c: (-len(c), min(c)))
    lengths = [d for s in IDS for t, d in nx.single_source_shortest_path_length(g, s).items() if t != s]
    reachable = len(lengths)
    isolated = [i for i in IDS if g.in_degree(i) == 0 and g.out_degree(i) == 0]
    undirected_cuts = sorted(nx.articulation_points(g.to_undirected()))
    return dict(nodes=n, arcs=g.number_of_edges(), density=g.number_of_edges()/(n*(n-1)),
                isolated_count=len(isolated), isolated_ids=ids_text(isolated),
                weak_count=len(weak), strong_count=len(strong),
                largest_weak=len(weak[0]), largest_strong=len(strong[0]),
                reachable_pairs=reachable, reachable_share=reachable/(n*(n-1)),
                mean_hops=(sum(lengths)/reachable) if reachable else "",
                max_hops=max(lengths) if lengths else "",
                weak_articulation_count=len(undirected_cuts), weak_articulation_ids=ids_text(undirected_cuts))


METRIC_KEYS = ["nodes", "arcs", "density", "isolated_count", "isolated_ids", "weak_count", "strong_count",
               "largest_weak", "largest_strong", "reachable_pairs", "reachable_share", "mean_hops",
               "max_hops", "weak_articulation_count", "weak_articulation_ids"]


def baselines(coords, probs):
    rows_m, rows_d = [], []
    prev_tau = {r["tau"]: r for r in csv.DictReader((PREV / "esik_ozeti.csv").open(encoding="utf-8"))}
    prev_disk = {int(r["radius_m"]): r for r in csv.DictReader((PREV / "disk_topoloji.csv").open(encoding="utf-8"))}
    for tau in TAUS:
        m = metrics(measured_graph(probs, tau))
        old = prev_tau[str(float(tau))]  # 0.10 -> 0.1 gibi
        assert (m["arcs"], m["weak_count"], m["strong_count"], m["largest_weak"], m["largest_strong"],
                m["reachable_pairs"]) == tuple(int(old[k]) for k in
                ("arcs", "weak_count", "strong_count", "largest_weak", "largest_strong", "reachable_pairs"))
        rows_m.append([tau, *(m[k] for k in METRIC_KEYS)])
    for radius in RC:
        m = metrics(disk_graph(coords, radius))
        old = prev_disk[radius]
        assert m["arcs"] == int(old["arcs_both_directions"]) and m["weak_count"] == int(old["components"])
        assert m["largest_weak"] == int(old["largest_component"])
        assert math.isclose(m["reachable_share"], float(old["reachable_share"]), rel_tol=1e-12, abs_tol=1e-15)
        assert m["weak_count"] == m["strong_count"]  # simetrik graf
        rows_d.append([radius, *(m[k] for k in METRIC_KEYS)])
    save("referans_olculmus_graf.csv", ["tau", *METRIC_KEYS], rows_m)
    save("referans_disk_graf.csv", ["rc_m", *METRIC_KEYS], rows_d)
    return rows_m, rows_d


def grid(coords):
    xs = [c[0] for c in coords.values()]
    ys = [c[1] for c in coords.values()]
    box = (min(xs), max(xs), min(ys), max(ys))

    def axis(lo, hi):
        intervals = math.ceil((hi-lo)/MAX_STEP)
        step = (hi-lo)/intervals
        assert step <= MAX_STEP
        return [lo + step*k for k in range(intervals+1)], step

    gx, sx = axis(box[0], box[1])
    gy, sy = axis(box[2], box[3])
    return box, gx, gy, sx, sy


def scenarios(coords, gx, gy):
    rows, centers = [], []
    for ix, x in enumerate(gx):
        for iy, y in enumerate(gy):
            cid = f"M{ix:02d}_{iy:02d}"
            centers.append((cid, ix, iy, x, y))
    for rf in RF:
        limit = Fraction(rf) ** 2
        for cid, ix, iy, x, y in centers:
            hit = [i for i in IDS if (coords[i][0]-x)**2 + (coords[i][1]-y)**2 <= limit]
            rows.append((cid, ix, iy, x, y, rf, hit))
    return centers, rows


def main():
    OUT.mkdir(exist_ok=True)
    coords, probs = load()
    rows_m, rows_d = baselines(coords, probs)
    box, gx, gy, sx, sy = grid(coords)
    centers, scen = scenarios(coords, gx, gy)

    save("merkezler.csv", ["center_id", "ix", "iy", "x_m", "y_m"],
         [(c, ix, iy, num(x), num(y)) for c, ix, iy, x, y in centers])

    set_keys = {}  # küme -> ilk küme kimliği
    for *_, hit in scen:
        set_keys.setdefault(tuple(hit), len(set_keys)+1)
    rows = []
    for n, (cid, ix, iy, x, y, rf, hit) in enumerate(scen, 1):
        rows.append((f"S{n:04d}", cid, num(x), num(y), rf, len(hit), len(IDS)-len(hit),
                     ids_text(hit), f"K{set_keys[tuple(hit)]:04d}"))
    save("senaryolar.csv", ["scenario_id", "center_id", "x_f_m", "y_f_m", "R_f_m", "failed_count",
                           "alive_count", "failed_ids", "set_id"], rows)

    # Aynı sensör kümesini üreten senaryolar (senaryo kayıtları korunur)
    members = defaultdict(list)
    for r in rows:
        members[r[8]].append(r)
    by_rf_sets = defaultdict(set)
    for *_, rf, hit in scen:
        by_rf_sets[rf].add(tuple(hit))
    save("benzersiz_kumeler.csv", ["set_id", "failed_count", "scenario_count", "radii_m", "failed_ids"],
         [(k, v[0][5], len(v), " ".join(map(str, sorted({r[4] for r in v}))), v[0][7])
          for k, v in sorted(members.items())])

    # Yarıçap başına etki özeti
    summary = []
    for rf in RF:
        counts = [len(h) for *_, r, h in scen if r == rf]
        c = Counter(counts)
        summary.append((rf, len(counts), min(counts), statistics.median(counts), round(statistics.mean(counts), 4),
                        max(counts), c[0], round(c[0]/len(counts), 4),
                        sum(v for k, v in c.items() if k >= 27), len(by_rf_sets[rf])))
    save("yaricap_etki_ozeti.csv", ["R_f_m", "scenarios", "min_failed", "median_failed", "mean_failed",
                                    "max_failed", "zero_failed_scenarios", "zero_failed_share",
                                    "at_least_half_failed_scenarios", "unique_sets"], summary)

    # Sensör başına arızaya maruz kalma (merkez sayısı), yarıçap başına
    exposure = [(i, *(sum(1 for *_, r, h in scen if r == rf and i in h) for rf in RF)) for i in IDS]
    save("sensor_maruziyet.csv", ["sensor_id", *[f"centers_R{rf}" for rf in RF]], exposure)

    total_unique = len(set_keys)
    protocol = dict(
        amac="Bölgesel arıza öncesi hazırlık: referans ağlar, arıza yarıçapları, merkez ızgarası, senaryolar",
        olculmus_graf=dict(sensor_sayisi=54, kural="P_ij >= tau (Decimal, tolerans 0)", tau=[float(t) for t in TAUS]),
        disk_graf=dict(kural="d(i,j) <= r_c (Fraction, tolerans 0)", rc_m=list(RC)),
        arizalar=dict(model="F = {i : sqrt((x_i-x_f)^2+(y_i-y_f)^2) <= R_f}", R_f_m=list(RF),
                      aciklama="R_f ve r_c bağımsız parametrelerdir"),
        izgara=dict(dikdortgen_m=dict(x_min=num(box[0]), x_max=num(box[1]), y_min=num(box[2]), y_max=num(box[3])),
                    en_buyuk_aralik_m=num(MAX_STEP), x_aralik_m=num(sx), y_aralik_m=num(sy),
                    x_nokta=len(gx), y_nokta=len(gy), merkez_sayisi=len(centers),
                    sinirlar_dahil=True),
        senaryo_sayisi=len(scen), benzersiz_arizali_kume_sayisi=total_unique,
        girdi_sha256={n: hashlib.sha256((RAW / n).read_bytes()).hexdigest()
                      for n in ("mote_locs.txt", "connectivity.txt")},
        dogrulama="Referans ölçütler ilk aşama çıktılarıyla (esik_ozeti.csv, disk_topoloji.csv) eşleşti.")
    (OUT / "protokol.json").write_text(json.dumps(protocol, ensure_ascii=False, indent=2), encoding="utf-8")

    print("grid", len(gx), "x", len(gy), "=", len(centers), "step", float(sx), float(sy))
    print("scenarios", len(scen), "unique sets", total_unique)
    for r in summary:
        print(r)


if __name__ == "__main__":
    main()
