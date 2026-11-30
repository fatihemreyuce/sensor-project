"""Yön, eşik değişmezlikleri, maximin değerleri ve denetim toplamlarını doğrula."""
import csv
import json
import math
from pathlib import Path

import networkx as nx

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "sonuclar"


def rows(name):
    with (OUT / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    audit = json.loads((OUT / "veri_denetimi.json").read_text())
    readings = audit["readings"]
    duplicates = readings["repeated_keys"]
    counts = readings["counts"]
    assert duplicates["rows_in_groups"] - duplicates["distinct_groups"] == counts["repeated_mote_epoch"]
    assert sum(readings["rejection_reasons"].values()) + counts["complete_numeric_rows"] == counts["lines"]
    assert not audit["connectivity"]["duplicates"]
    cutoff = audit["connectivity"]["threshold_020"]
    assert cutoff["sensor_arcs_ge"] - cutoff["sensor_arcs_gt"] == cutoff["exact_sensor_arcs"]
    graph = nx.read_graphml(OUT / "sink_dahil_ag.graphml", node_type=int)
    assert set(graph) == set(range(55)) and graph.is_directed()
    assert not graph.nodes[0]["coordinate_known"] and "x_m" not in graph.nodes[0] and "y_m" not in graph.nodes[0]
    assert graph.in_degree(0) == 54 and graph.out_degree(0) == 0
    reverse = graph.reverse(copy=False)

    def reachable(tau):
        view = nx.subgraph_view(reverse, filter_edge=lambda a,b: reverse[a][b]["weight"] >= tau)
        return nx.single_source_shortest_path_length(view, 0)

    thresholds, sink_rows = rows("esik_ozeti.csv"), rows("sink_esik_ozeti.csv")
    assert len(thresholds) == len(sink_rows) == len({r["tau"] for r in thresholds})
    previous_arcs, previous_reached = math.inf, math.inf
    for row,sink in zip(thresholds,sink_rows):
        assert row["tau"] == sink["tau"]
        assert row["reachable_share"] == sink["sensor_pair_reachable_share"]
        arcs, reached = int(row["arcs"]),int(sink["reachable"])
        assert arcs <= previous_arcs and reached <= previous_reached
        previous_arcs, previous_reached = arcs,reached
        paths = reachable(float(sink["tau"]))
        assert reached == len(paths)-1 == int(sink["direct"])+int(sink["multihop_only"])
        assert int(sink["direct"]) == sum(d == 1 for d in paths.values())
        assert set(map(int,sink["unreachable_ids"].split())) == set(graph)-set(paths)
    for row in rows("sink_maximin.csv"):
        node, value = int(row["id"]),float(row["maximin"])
        path = list(map(int,row["witness_path"].split(" → ")))
        assert path[0] == node and path[-1] == 0
        assert min(graph[a][b]["weight"] for a,b in zip(path,path[1:])) == value
        assert node in reachable(value)
        assert node not in reachable(math.nextafter(value,math.inf))
    assert rows("sink_kayit_durumu.csv")[-1] == dict(sender="0",receiver="31",probability="",status="unmeasured")
    print("Veri denetimi, eşik monotonluğu, sink yönü ve 54 maximin değeri doğrulandı.")


if __name__ == "__main__":
    main()
