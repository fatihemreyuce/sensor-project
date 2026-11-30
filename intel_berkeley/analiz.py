"""Intel Lab verisini denetle ve ilk aşama çıktılarını yeniden üret."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal
import gzip
import hashlib
from heapq import heappop, heappush
import json
import math
from pathlib import Path
from urllib.request import urlretrieve

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
from scipy.spatial.distance import cdist
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parent
RAW, OUT = ROOT / "ham", ROOT / "sonuclar"
P = json.loads((ROOT / "protokol.json").read_text(encoding="utf-8"))
FILES = ("mote_locs.txt", "connectivity.txt", "data.txt.gz", "lab.png")
IDS = tuple(range(1, 55))


def download():
    RAW.mkdir(exist_ok=True)
    for name in FILES:
        path = RAW / name
        if not path.exists():
            temp = path.with_suffix(path.suffix + ".part")
            urlretrieve(P["kaynak"] + name, temp)
            temp.replace(path)


def save(name, header, rows):
    with (OUT / name).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        writer.writerows(rows)


def readings():
    exact, epochs = set(), defaultdict(set)
    repeated, rejected = Counter(), Counter()
    counts, shapes, motes, anomalies = Counter(), Counter(), Counter(), Counter()
    for name in ("duplicate_lines", "repeated_mote_epoch", "invalid_or_missing_index", "complete_numeric_rows"):
        counts[name] = 0
    ranges = {}
    first = last = None
    complete_first = complete_last = None
    fields = ("temperature", "humidity", "light", "voltage")
    for line in gzip.open(RAW / "data.txt.gz", "rb"):
        parts = line.split()
        counts["lines"] += 1
        shapes[len(parts)] += 1
        if line in exact:
            counts["duplicate_lines"] += 1
        exact.add(line)
        try:
            stamp = datetime.fromisoformat((parts[0] + b"T" + parts[1]).decode("ascii"))
            epoch, mote = map(int, parts[2:4])
        except (ValueError, IndexError):
            counts["invalid_or_missing_index"] += 1
            rejected["fewer_than_four_index_fields" if len(parts) < 4 else "invalid_index_value"] += 1
            continue
        first = stamp if first is None else min(first, stamp)
        last = stamp if last is None else max(last, stamp)
        motes[mote] += 1
        if epoch in epochs[mote]:
            counts["repeated_mote_epoch"] += 1
            repeated[mote, epoch] += 1
        epochs[mote].add(epoch)
        valid = len(parts) == 8
        for index, field in enumerate(fields, start=4):
            try:
                value = float(parts[index])
                if not math.isfinite(value):
                    raise ValueError
            except (ValueError, IndexError):
                anomalies[field + "_missing_or_invalid"] += 1
                valid = False
                continue
            if field == "humidity" and not 0 <= value <= 100:
                anomalies["humidity_outside_0_100"] += 1
            old = ranges.get(field, (value, value))
            ranges[field] = (min(old[0], value), max(old[1], value))
        if valid:
            counts["complete_numeric_rows"] += 1
            complete_first = stamp if complete_first is None else min(complete_first, stamp)
            complete_last = stamp if complete_last is None else max(complete_last, stamp)
        else:
            rejected[f"index_valid_incomplete_{len(parts)}_fields" if len(parts) != 8 else
                     "index_valid_invalid_numeric_payload"] += 1
    save("okuma_sensor_ozeti.csv", ["id", "rows", "unique_epochs", "first_epoch", "last_epoch", "internal_epoch_gaps"],
         [(i, motes[i], len(epochs[i]), min(epochs[i], default=None), max(epochs[i], default=None),
           max(epochs[i])-min(epochs[i])+1-len(epochs[i]) if epochs[i] else None) for i in IDS])
    del exact, epochs
    duplicate_details = reading_duplicate_groups(repeated)
    return dict(counts=counts, rejection_reasons=rejected, repeated_keys=duplicate_details,
                column_histogram=shapes, anomalies=anomalies, numeric_ranges=ranges,
                first=str(first), last=str(last), complete_first=str(complete_first), complete_last=str(complete_last),
                outside_mote_rows={i: n for i, n in motes.items() if i not in IDS},
                sensors_without_indexed_readings=[i for i in IDS if not motes[i]])


def reading_duplicate_groups(repeated):
    groups = defaultdict(list)
    for line in gzip.open(RAW / "data.txt.gz", "rb"):
        parts = line.split()
        if not parts or len(parts) < 4:
            continue
        try:
            epoch, mote = map(int, parts[2:4])
        except ValueError:
            continue
        if (mote, epoch) not in repeated:
            continue
        try:
            stamp = datetime.fromisoformat((parts[0] + b"T" + parts[1]).decode("ascii"))
        except ValueError:
            continue
        # Compare numeric fields at matching available positions; short rows have
        # unknown missing-field locations, so full-row conflict is reported separately.
        groups[mote, epoch].append((stamp, tuple(map(Decimal, (p.decode("ascii") for p in parts[4:])))))
    rows = []
    for (mote, epoch), observations in sorted(groups.items()):
        assert len(observations) == repeated[mote, epoch]+1
        payloads = {values for _,values in observations}
        complete = {values for values in payloads if len(values) == 4 and all(p.is_finite() for p in values)}
        rows.append((mote,epoch,len(observations),len(observations)-1,
                     len({stamp for stamp,_ in observations}),len(payloads),
                     len(complete),int(len(complete)>1)))
    save("tekrar_gruplari.csv", ["mote_id","epoch","rows","excess","distinct_timestamps",
                                "distinct_payloads","distinct_complete_payloads","complete_conflict"], rows)
    return dict(distinct_groups=len(rows), rows_in_groups=sum(r[2] for r in rows),
                excess_rows=sum(r[3] for r in rows), timestamp_conflicts=sum(r[4]>1 for r in rows),
                identical_payload_groups=sum(r[5]==1 for r in rows),
                differing_payload_groups=sum(r[5]>1 for r in rows),
                conflicting_complete_groups=sum(r[7] for r in rows),
                differing_without_established_complete_conflict=sum(r[5]>1 and not r[7] for r in rows),
                collapsed=False)


def load_network():
    locations = {}
    for line in (RAW / "mote_locs.txt").read_text().splitlines():
        sensor, x, y = line.split()
        sensor = int(sensor)
        assert sensor not in locations
        locations[sensor] = (float(x), float(y))
    assert sorted(locations) == list(IDS) and len(set(locations.values())) == 54
    matrix = np.full((54, 54), np.nan)
    seen, extra, malformed, duplicates = {}, [], [], []
    exact_records = {}
    for number, line in enumerate((RAW / "connectivity.txt").read_text().splitlines(), 1):
        fields = line.split()
        if not fields:
            continue
        if len(fields) != 3:
            malformed.append((number, line.strip()))
            continue
        a, b = map(int, fields[:2])
        probability = float(fields[2])
        assert 0 <= probability <= 1
        if (a, b) in seen:
            duplicates.append((number, a, b, probability))
            if seen[a, b] != probability:
                raise ValueError(f"Conflicting probabilities for {(a, b)}")
            continue
        seen[a, b] = probability
        exact_records[a,b] = Decimal(fields[2])
        if a not in locations or b not in locations:
            extra.append((a, b, probability))
        else:
            matrix[a-1, b-1] = probability
    save("konumlar.csv", ["id", "x_m", "y_m"], [(i, *locations[i]) for i in IDS])
    save("olas_sayisal_matrisi.csv", ["sender", *IDS],
         [(i, *(p if np.isfinite(p) else "" for p in matrix[i-1])) for i in IDS])
    save("haric_dugum_baglantilari.csv", ["sender", "receiver", "probability"], extra)
    save("baglanti_bozuk_satirlar.csv", ["line", "raw"], malformed)
    sensor_records = [p for (a,b),p in exact_records.items() if a in IDS and b in IDS and a != b]
    boundary = Decimal("0.20")
    threshold_check = dict(exact_all_measured=sum(p == boundary for p in exact_records.values()),
                           exact_sensor_arcs=sum(p == boundary for p in sensor_records),
                           exact_included_ge=sum(p == boundary for p in sensor_records),
                           exact_included_gt=0, sensor_arcs_ge=sum(p >= boundary for p in sensor_records),
                           sensor_arcs_gt=sum(p > boundary for p in sensor_records))
    def profile(values):
        return dict(expected=53, recorded=int(np.isfinite(values).sum()),
                    missing=int(np.isnan(values).sum()), zero=int((values == 0).sum()),
                    positive_below_020=int(((values > 0) & (values < .2)).sum()),
                    at_least_020=int((values >= .2).sum()), maximum=float(np.nanmax(values)))
    peers = np.arange(54) != 4
    return locations, matrix, extra, dict(valid_unique=len(seen), malformed=malformed, duplicates=duplicates,
                                  threshold_020=threshold_check,
                                  mote_5=dict(outgoing=profile(matrix[4, peers]), incoming=profile(matrix[peers, 4]),
                                              to_sink=seen.get((5,0))),
                                  extra_count=len(extra), extra_ids=sorted({x for row in extra for x in row[:2]} - set(IDS)),
                                  extra_to_0_positive=sum(b == 0 and q > 0 for a,b,q in extra))


def reach(graph):
    return {i: nx.single_source_shortest_path_length(graph, i) for i in graph}


def threshold_analysis(base):
    totals, degrees, paths = [], [], []
    for tau in P["esikler"]:
        graph = nx.DiGraph()
        graph.add_nodes_from(base)
        graph.add_edges_from((a, b) for a, b, q in base.edges(data="weight") if q >= tau)
        weak = sorted(nx.weakly_connected_components(graph), key=lambda c: (-len(c), min(c)))
        strong = sorted(nx.strongly_connected_components(graph), key=lambda c: (-len(c), min(c)))
        membership_w = {i: j for j, c in enumerate(weak, 1) for i in c}
        membership_s = {i: j for j, c in enumerate(strong, 1) for i in c}
        weak_cuts = set(nx.articulation_points(graph.to_undirected()))
        distances = reach(graph)
        reachable = sum(len(d)-1 for d in distances.values())
        strong_cuts = []
        for node in IDS:
            reduced = graph.copy()
            reduced.remove_node(node)
            strong_cut = nx.number_strongly_connected_components(reduced) > len(strong)
            if strong_cut:
                strong_cuts.append(node)
            degrees.append((tau, node, graph.in_degree(node), graph.out_degree(node),
                            membership_w[node], membership_s[node], len(distances[node])-1,
                            sum(node in distances[i] for i in IDS if i != node),
                            int(node in weak_cuts), int(strong_cut)))
            paths.extend((tau, node, peer, distances[node].get(peer)) for peer in IDS if peer != node)
        unidir = sum(not graph.has_edge(b, a) for a, b in graph.edges)
        totals.append((tau, len(graph), graph.number_of_edges(), len(weak), len(strong), len(weak[0]),
                       len(strong[0]), reachable, reachable/(54*53), unidir,
                       " ".join(map(str, sorted(weak_cuts))), " ".join(map(str, strong_cuts))))
    save("esik_ozeti.csv", ["tau", "nodes", "arcs", "weak_count", "strong_count", "largest_weak",
                           "largest_strong", "reachable_pairs", "reachable_share", "unreciprocated_arcs",
                           "weak_articulation_ids", "strong_articulation_ids"], totals)
    save("esik_dugumleri.csv", ["tau", "id", "in_degree", "out_degree", "weak_component_id", "strong_component_id",
                              "reachable_out", "reachable_in", "weak_articulation", "strong_articulation"], degrees)
    save("yonlu_uzaklik_hop.csv", ["tau", "sender", "receiver", "hop"], paths)
    assert all(a[2] >= b[2] and a[7] >= b[7] for a, b in zip(totals, totals[1:]))
    return totals


def sink_analysis(base, external, malformed, totals):
    graph = base.copy()
    graph.add_node(0, role="sink", coordinate_known=False)
    graph.add_weighted_edges_from((a,b,p) for a,b,p in external if a in IDS and b == 0)
    nx.write_graphml(graph, OUT / "sink_dahil_ag.graphml")
    unmeasured = []
    for _, line in malformed:
        fields = line.split()
        if len(fields) == 2 and all(field.isdecimal() for field in fields):
            a,b = map(int,fields)
            if a == 0 or b == 0:
                unmeasured.append((a,b,None,"unmeasured"))
    save("sink_kayit_durumu.csv", ["sender","receiver","probability","status"],
         [(a,b,p,"measured") for a,b,p in external] + unmeasured)
    reverse = graph.reverse(copy=False)
    best = {0: 1.0}
    successor = {}
    queue = [(-1.0,0)]
    while queue:
        negative, node = heappop(queue)
        if -negative != best[node]:
            continue
        for upstream, attrs in reverse[node].items():
            capacity = min(best[node], attrs["weight"])
            if capacity > best.get(upstream, -1):
                best[upstream] = capacity
                successor[upstream] = node
                heappush(queue, (-capacity, upstream))
    paths = []
    for i in IDS:
        path = [i]
        if i in best:
            while path[-1] != 0:
                path.append(successor[path[-1]])
        paths.append((i, best.get(i), " → ".join(map(str,path)) if i in best else ""))
    save("sink_maximin.csv", ["id","maximin","witness_path"], paths)
    summary, hops = [], []
    for row in totals:
        tau, pair_share = row[0],row[8]
        view = nx.subgraph_view(reverse, filter_edge=lambda a,b: reverse[a][b]["weight"] >= tau)
        distances = nx.single_source_shortest_path_length(view,0)
        counts = Counter(d for i,d in distances.items() if i != 0)
        missing = [i for i in IDS if i not in distances]
        direct = counts[1]
        reached = len(distances)-1
        assert {i for i in IDS if best.get(i,-1)>=tau} == set(distances)-{0}
        summary.append((tau,direct,reached-direct,len(missing),reached,f"{reached}/54",
                        " ".join(f"{h}:{n}" for h,n in sorted(counts.items())),
                        " ".join(map(str,missing)),pair_share))
        hops.extend((tau,i,distances.get(i)) for i in IDS)
    save("sink_esik_ozeti.csv", ["tau","direct","multihop_only","unreachable","reachable","sink_fraction",
                                "hop_distribution","unreachable_ids","sensor_pair_reachable_share"], summary)
    save("sink_hop.csv", ["tau","id","hops"], hops)


def geometry(distance, matrix, known):
    d, p = distance[known], matrix[known]
    rows = []
    for tau in P["esikler"]:
        truth = p >= tau
        for radius in P["disk_yaricaplari_m"]:
            predict = d <= radius
            tp = int(np.count_nonzero(predict & truth))
            fp = int(np.count_nonzero(predict & ~truth))
            fn = int(np.count_nonzero(~predict & truth))
            tn = len(d)-tp-fp-fn
            ratio = lambda a,b: a/b if b else None
            rows.append((tau, radius, tp, fp, fn, tn, ratio(tp, tp+fp), ratio(tp, tp+fn), ratio(tp, tp+fp+fn)))
    save("disk_karsilastirma.csv", ["tau", "radius_m", "TP", "FP", "FN", "TN", "precision", "recall", "jaccard"], rows)
    pairs = [(int(a)+1, int(b)+1, distance[a,b], matrix[a,b]) for a,b in zip(*np.where(known))]
    save("mesafe_olasilik.csv", ["sender", "receiver", "distance_m", "p"], pairs)
    save("disk_uyusmazlik_ornekleri.csv", ["kind", "sender", "receiver", "distance_m", "p"],
         [("nearest_below_0.20", *r) for r in sorted([r for r in pairs if r[3] < .2], key=lambda r:r[2])[:10]] +
         [("farthest_at_least_0.20", *r) for r in sorted([r for r in pairs if r[3] >= .2], key=lambda r:-r[2])[:10]])
    return float(spearmanr(d, p).statistic), rows


def figure(name):
    plt.savefig(OUT / (name + ".pdf"), bbox_inches="tight")
    plt.close()


def plots(locations, matrix, known, distance, totals, comparison):
    plt.rcParams.update({"pdf.fonttype": 42, "axes.spines.top":False, "axes.spines.right":False,
                         "font.size":10, "figure.figsize":(7, 4)})
    x, y = np.array(list(locations.values())).T
    plt.scatter(x, y, c="#17685a", s=16)
    for i, (u,v) in locations.items():
        plt.annotate(i, (u,v), xytext=(3,3), textcoords="offset points", fontsize=7)
    plt.scatter(0,0,marker="+",c="#974c22")
    plt.annotate("Başlangıç (0, 0)", (0,0), xytext=(-4,7), textcoords="offset points", ha="right")
    ax = plt.gca()
    ax.set(xlim=(max(x)+3,-2), ylim=(max(y)+3,-2), xlabel="x (m), sola doğru artar", ylabel="y (m), aşağı doğru artar", aspect="equal")
    ax.grid(alpha=.2)
    figure("yerlesim")
    view = plt.imshow(matrix, vmin=0, vmax=1, cmap="viridis")
    plt.xlabel("Alıcı kimliği (1–54)")
    plt.ylabel("Gönderici kimliği (1–54)")
    plt.xticks([0,9,19,29,39,53], [1,10,20,30,40,54])
    plt.yticks([0,9,19,29,39,53], [1,10,20,30,40,54])
    plt.colorbar(view, label="Mesaj ulaşma olasılığı")
    figure("matris")
    plt.hist(matrix[known], bins=np.linspace(0,1,26), color="#17685a")
    plt.axvline(.2, color="#a3492a", linestyle="--")
    plt.xlabel("Ölçülmüş olasılık")
    plt.ylabel("Yönlü sensör çifti")
    figure("olasilik_dagilimi")
    fig, axes = plt.subplots(1,3,figsize=(10,3.1), layout="constrained")
    t = [r[0] for r in totals]
    for ax, columns, names in zip(axes, [(2,), (3,4), (5,6)],
                                  [("Kenar",), ("Zayıf", "Güçlü"), ("Zayıf", "Güçlü")]):
        for column, label in zip(columns, names):
            ax.plot(t,[r[column] for r in totals], "o-", ms=3, label=label)
        ax.set_xlabel("Olasılık eşiği")
        ax.grid(alpha=.2)
        ax.legend(frameon=False)
    for ax,title in zip(axes, ("Yönlü kenar sayısı","Bileşen sayısı","En büyük bileşen")):
        ax.set_title(title)
    figure("esik_egri")
    plt.scatter(distance[known], matrix[known], s=7, alpha=.22, color="#17685a")
    plt.axhline(.2, color="#a3492a", linestyle="--")
    plt.xlabel("Öklid uzaklığı (m)")
    plt.ylabel("Ölçülmüş yönlü ulaşma olasılığı")
    figure("mesafe_olasilik")
    for tau in (.1,.2,.5,.7,.9):
        series = [(r[1],r[8]) for r in comparison if r[0] == tau]
        plt.plot(*zip(*series), "o-", ms=3, label=f"τ = {tau:g}")
    plt.xlabel("Birim disk iletişim yarıçapı (m)")
    plt.ylabel("Örtüşme (Jaccard)")
    plt.legend(frameon=False)
    figure("disk_ortusme")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--indir", action="store_true")
    args = parser.parse_args()
    if args.indir:
        download()
    OUT.mkdir(exist_ok=True)
    hashes = {}
    for name in FILES:
        with (RAW / name).open("rb") as stream:
            hashes[name] = dict(sha256=hashlib.file_digest(stream, "sha256").hexdigest(),
                                bytes=(RAW / name).stat().st_size, url=P["kaynak"]+name)
    locations, matrix, external, audit = load_network()
    coordinates = np.array([locations[i] for i in IDS])
    bins = Counter((int(x // 10) * 10, int(y // 10) * 10) for x, y in coordinates)
    save("mekansal_yogunluk.csv", ["x_start_m", "y_start_m", "motes"],
         [(x, y, bins[x,y]) for y in range(0, 40, 10) for x in range(0, 50, 10)])
    distance = cdist(coordinates, coordinates)
    off = ~np.eye(54, dtype=bool)
    known = off & np.isfinite(matrix)
    base = nx.DiGraph()
    base.add_nodes_from((i, dict(x_m=x, y_m=y, role="sensor", coordinate_known=True)) for i,(x,y) in locations.items())
    base.add_weighted_edges_from((int(a)+1, int(b)+1, float(matrix[a,b])) for a,b in zip(*np.where(known)))
    nx.write_graphml(base, OUT / "yonlu_ag.graphml")
    save("yonlu_kenarlar.csv", ["sender", "receiver", "p", "distance_m"],
         [(a,b,q,distance[a-1,b-1]) for a,b,q in base.edges(data="weight")])
    totals = threshold_analysis(base)
    sink_analysis(base, external, audit["malformed"], totals)
    disk_topology = []
    for radius in P["disk_yaricaplari_m"]:
        graph = nx.from_numpy_array(off & (distance <= radius))
        sizes = [len(c) for c in nx.connected_components(graph)]
        disk_topology.append((radius, 2*graph.number_of_edges(), len(sizes), max(sizes),
                              sum(n*(n-1) for n in sizes)/(54*53)))
    save("disk_topoloji.csv", ["radius_m", "arcs_both_directions", "components",
                              "largest_component", "reachable_share"], disk_topology)
    rho, comparison = geometry(distance, matrix, known)
    plots(locations, matrix, known, distance, totals, comparison)
    unequal = np.triu(known & known.T & (matrix != matrix.T), 1)
    audit.update(known_offdiagonal=int(known.sum()), missing_offdiagonal=int((off & ~known).sum()),
                 observed_zero_offdiagonal=int((known & (matrix == 0)).sum()),
                 measured_self=int(np.isfinite(matrix.diagonal()).sum()),
                 asymmetric_unordered=int(unequal.sum()), spearman=rho,
                 p_quantiles=np.quantile(matrix[known],[0,.25,.5,.75,1]).tolist(),
                 xy_min=coordinates.min(axis=0).tolist(), xy_max=coordinates.max(axis=0).tolist())
    data = dict(source_files=hashes, connectivity=audit, readings=readings())
    (OUT / "veri_denetimi.json").write_text(json.dumps(data, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
