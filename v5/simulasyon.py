"""Korunan sensör arızalarını v5 yarıçaplarında yeniden değerlendirir."""
import csv
import gzip
import hashlib
import json
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np
from scipy.sparse.csgraph import connected_components, minimum_spanning_tree
from scipy.spatial.distance import cdist

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parent / "proje"
sys.path.insert(0, str(PROJECT / "kod"))
from ariza.model import evaluate, prepare
from cekirdek import layout

P = json.loads((ROOT / "protokol.json").read_text(encoding="utf-8"))
SOURCE = PROJECT / "veri/ariza_v3"
OUT = ROOT / "sonuclar"
METHODS = P["yontemler"]
RCS = P["rc_m"]
EPS_M = P["esik_toleransi_m"]
FIELDS = (
    "C_area_pct", "R_sink_pct", "R_alive_pct", "C_eff_pct", "delta_C_pp",
    "component_count", "largest_component", "articulation_count",
    "articulation_sensor_count", "sink_critical_sensor_count", "mean_hops",
    "fully_connected_alive",
)
KEYS = ("case_id", "method", "layout_seed", "experiment", "condition_index",
        "trial_index", "p", "R_f_m", "center_id", "center_m", "failed_ids")


def write_rows(name, rows):
    with (OUT / name).open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def critical_radius(points):
    nodes = np.vstack([points, P["sink_m"]])
    distances = cdist(nodes, nodes)
    # Sparse graph APIs use zero for absent edges. Preserve coincident vertices.
    coincident = (distances == 0) & ~np.eye(len(distances), dtype=bool)
    distances[coincident] = 1e-10
    tree = minimum_spanning_tree(distances).data
    assert len(tree) == 50
    return float(tree.max())


def measure(prepared, failed):
    result = evaluate(prepared, failed)
    active = np.ones(51, dtype=bool)
    active[np.array(failed, dtype=int) - 1] = False
    if result["component_count"] == 1:
        largest = int(active.sum())
    else:
        count, labels = connected_components(prepared["edges"][np.ix_(active, active)], directed=False)
        assert count == result["component_count"]
        largest = int(np.bincount(labels).max())
    result["largest_component"] = largest
    result["delta_C_pp"] = result["C_area_pct"] - result["C_eff_pct"]
    assert result["delta_C_pp"] >= 0
    return result


def control():
    cfg = P["kontrol"]
    horizontal = cfg["yatay_adim_m"]
    vertical = np.sqrt(3) * horizontal / 2
    points = np.array([
        [2 + horizontal * (i + (j % 2) / 2), 50 + (j - 3.5) * vertical]
        for j, n in enumerate(cfg["satirlar"]) for i in range(n)
    ])
    assert points.shape == (50, 2) and len(np.unique(points, axis=0)) == 50
    assert ((0 <= points) & (points <= 100)).all()
    rows = []
    coordinates = []
    for name, coords in [("canonical", layout("triangular")), ("boundary", points)]:
        rows.append(dict(configuration=name, critical_rc_m=critical_radius(coords),
                         C_area_pct=evaluate(prepare(coords))["C_area_pct"],
                         x_min=coords[:, 0].min(), x_max=coords[:, 0].max(),
                         y_min=coords[:, 1].min(), y_max=coords[:, 1].max()))
        coordinates.extend(dict(configuration=name, sensor_id=i, x_m=x, y_m=y)
                           for i, (x, y) in enumerate(coords, 1))
    write_rows("kontrol_koordinatlari.csv", coordinates)
    write_rows("kontrol_ozeti.csv", rows)


def summarize(blocks, weights):
    rows = []
    for (method, experiment, condition, rc), per_seed in sorted(blocks.items()):
        assert set(per_seed) == set(range(100))
        expected = 10 if experiment == "random" else 25
        assert all(len(per_seed[seed]) == expected for seed in per_seed)
        values = np.array([per_seed[seed] for seed in range(100)], dtype=float)
        totals = np.nansum(values, axis=1)
        sizes = np.isfinite(values).sum(axis=1)
        numerator, denominator = np.hsplit(weights @ np.hstack([totals, sizes]), 2)
        boot = np.divide(numerator, denominator, out=np.full_like(numerator, np.nan),
                         where=denominator > 0)
        for index, metric in enumerate(FIELDS):
            valid = boot[np.isfinite(boot[:, index]), index]
            lo, hi = np.quantile(valid, [.025, .975]) if len(valid) else (None, None)
            n = sizes[:, index].sum()
            mean = totals[:, index].sum() / n if n else None
            rows.append(dict(method=method, experiment=experiment, condition=condition,
                             rc_m=rc, metric=metric, mean=mean, ci95_low=lo, ci95_high=hi,
                             valid_trials=n, valid_clusters=np.count_nonzero(sizes[:, index]),
                             valid_resamples=len(valid)))
    return rows


def main():
    OUT.mkdir(exist_ok=True)
    reference, masks, bootstrap = [SOURCE / name for name in
                                   ("referans.json", "ham_ariza_sonuclari.csv", "bootstrap_agirliklari.npy")]
    paths = [reference, masks, bootstrap, PROJECT / "veri/ham_sonuclar.csv",
             PROJECT / "veri/deneyler.json"]
    v4_report = PROJECT / "rapor/yerlesim_karsilastirmasi_ve_ariza_dayanikliligi_v4.pdf"
    if v4_report.is_file():
        paths.append(v4_report)

    def hashes():
        result = {}
        for path in paths:
            with path.open("rb") as stream:
                result[path.relative_to(PROJECT).as_posix()] = hashlib.file_digest(stream, "sha256").hexdigest()
        return result

    before = hashes()
    cases = json.loads(reference.read_text(encoding="utf-8"))["cases"]
    expected_cases = {(method, seed) for method in METHODS for seed in range(100)}
    assert len(cases) == 400 and {(c["method"], c["seed"]) for c in cases} == expected_cases
    records = defaultdict(list)
    with masks.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            records[row["case_id"]].append(row)
    assert set(records) == {case["id"] for case in cases}
    with (PROJECT / "veri/ham_sonuclar.csv").open(encoding="utf-8-sig", newline="") as stream:
        original = {(r["case_id"], int(r["rc_m"])): r["fully_connected"] == "True"
                    for r in csv.DictReader(stream) if r["case_id"] in records}
    blocks = defaultdict(lambda: defaultdict(list))
    critical_rows = []
    control()
    n = 0
    checks = 0
    with gzip.open(OUT / "ham_ariza.csv.gz", "wt", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow([*KEYS, "rc_m", *FIELDS])
        for case in cases:
            method, seed, key = case["method"], case["seed"], case["id"]
            points = np.array(case["points"])
            radius = critical_radius(points)
            critical_row = dict(case_id=key, method=method, seed=seed, critical_rc_m=radius)
            nodes = np.vstack([points, P["sink_m"]])
            squared = ((nodes[:, None] - nodes[None, :]) ** 2).sum(axis=-1)
            prepared = prepare(points, step=P["kapsama_hucre_adimi_m"], radius=P["algilama_yaricapi_m"])
            trials = [(record, json.loads(record["failed_ids"])) for record in records[key]]
            expected_trials = {(kind, str(condition), str(trial))
                               for kind, conditions, repeats in [("random", 3, 10), ("regional", 2, 25)]
                               for condition in range(conditions) for trial in range(repeats)}
            assert len(trials) == 80 and {
                (r["experiment"], r["condition_index"], r["trial_index"]) for r, _ in trials
            } == expected_trials
            for rc in RCS:
                edges = squared <= (rc + EPS_M)**2
                np.fill_diagonal(edges, False)
                prepared["edges"] = edges
                if rc in P["temel_sink_karsilastirma_rc_m"]:
                    full = evaluate(prepared)["fully_connected_alive"]
                    assert full == (radius <= rc + EPS_M) == original[key, rc]
                    critical_row[f"full_{rc}"] = int(full)
                for reference_row, failed in trials:
                    kind = reference_row["experiment"]
                    condition = float(reference_row["p"] or reference_row["R_f_m"])
                    result = measure(prepared, failed)
                    assert result["C_area_pct"] == float(reference_row["C_area_pct"])
                    if rc == P["temel_rc_m"]:
                        for field in (set(FIELDS) & reference_row.keys()) - {"fully_connected_alive"}:
                            expected = reference_row[field]
                            value = result[field]
                            assert (value is None if not expected else np.isclose(
                                value, float(expected), rtol=0, atol=1e-10)), (key, field, expected, value)
                        assert result["fully_connected_alive"] == (reference_row["fully_connected_alive"] == "True")
                        checks += 1
                    values = [int(result[field]) if field == "fully_connected_alive" else result[field]
                              for field in FIELDS]
                    blocks[method, kind, condition, rc][seed].append(values)
                    writer.writerow([*(reference_row[field] for field in KEYS), rc, *values])
                    n += 1
            critical_rows.append(critical_row)
            if seed == 99:
                print(f"{method}: 100 yerleşim tamamlandı", flush=True)
    assert checks == 32000 and n == 352000 and hashes() == before
    write_rows("kritik_rc_ham.csv", critical_rows)
    critical_summary = []
    expected_means = dict(zip(METHODS, [22.59, 13.67, 12.50, 12.69]))
    for method in METHODS:
        rows = [r for r in critical_rows if r["method"] == method]
        values = np.array([r["critical_rc_m"] for r in rows])
        assert abs(values.mean() - expected_means[method]) < .01
        critical_summary.append(dict(method=method, mean=values.mean(), std=values.std(ddof=1),
                                     min=values.min(), max=values.max(),
                                     **{f"full_count_{rc}": sum(r[f"full_{rc}"] for r in rows)
                                        for rc in P["temel_sink_karsilastirma_rc_m"]}))
    write_rows("kritik_rc_ozet.csv", critical_summary)
    weights = np.load(bootstrap, allow_pickle=False)
    assert weights.shape == (10000, 100) and np.allclose(weights.sum(axis=1), 1)
    write_rows("ariza_ozet.csv", summarize(blocks, weights))
    (OUT / "dogrulama.json").write_text(json.dumps(dict(
        raw_rows=n, rc28_rows_verified=checks, baseline_mst_graph_matches=1200,
        coverage_rows_verified=n, unchanged_sha256=before,
    ), indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
