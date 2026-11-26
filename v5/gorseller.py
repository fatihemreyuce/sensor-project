"""v5 özetlerinden rapor grafikleri ve LaTeX tablo satırları üretir."""
import csv
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["pdf.fonttype"] = 42
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "sonuclar"
FIG = ROOT / "grafikler"
NAMES = dict(random="Rastgele", square="Yaklaşık kare",
             triangular="Üçgensel kafes", vogel="Vogel")
COLORS = ["#8f4117", "#155aa1", "#196843", "#75439b"]
METRICS = {
    "delta_C_pp": "Kapsama farkı (yüzde puan)",
    "C_eff_pct": "Etkin kapsama (%)",
    "fully_connected_alive": "Tam sink erişimi (%)",
    "R_sink_pct": "Sink erişimi / 50 (%)",
    "R_alive_pct": "Sink erişimi / çalışan (%)",
    "C_area_pct": "Geometrik kapsama (%)",
    "component_count": "Bağlı bileşen sayısı",
    "largest_component": "En büyük bileşen (düğüm)",
    "articulation_count": "Kesme düğümü sayısı",
    "articulation_sensor_count": "Kesme sensörü sayısı",
    "sink_critical_sensor_count": "Sink için kritik sensör sayısı",
    "mean_hops": "Ortalama minimum hop",
}
CONDITIONS = [("random", .05, "Rastgele, p = 0,05"),
              ("random", .1, "Rastgele, p = 0,10"),
              ("random", .2, "Rastgele, p = 0,20"),
              ("regional", 15, "Bölgesel, Rf = 15 m"),
              ("regional", 25, "Bölgesel, Rf = 25 m")]


def read(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def save(fig, name):
    fig.savefig(FIG / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig)


def critical_plot():
    rows = read("kritik_rc_ham.csv")
    fig, ax = plt.subplots(figsize=(8, 3.8), layout="constrained")
    for (method, label), color in zip(NAMES.items(), COLORS):
        rcs = sorted(float(r["critical_rc_m"]) for r in rows if r["method"] == method)
        ax.step([11, *rcs, 40], [0, *range(1, 101), 100], where="post",
                label=label, color=color, linewidth=2)
    for rc in [16, 20, 28]:
        ax.axvline(rc, linestyle="--", color="#767676", linewidth=.8)
    ax.set(xlabel="Kritik iletişim yarıçapı (m)", ylabel="Birikimli yerleşim oranı (%)",
           xlim=(11, 40), ylim=(-2, 105))
    ax.legend(loc="lower right", frameon=False)
    save(fig, "kritik_rc")


def failure_plot(metric, rows):
    fig, axes = plt.subplots(2, 3, figsize=(10, 5.4), sharex=True, sharey=True,
                             layout="constrained")
    factor = 100 if metric == "fully_connected_alive" else 1
    for ax, (kind, condition, label) in zip(axes.flat, CONDITIONS):
        for (method, title), color in zip(NAMES.items(), COLORS):
            series = sorted((r for r in rows if r["metric"] == metric and
                             r["method"] == method and r["experiment"] == kind and
                             float(r["condition"]) == condition), key=lambda r: float(r["rc_m"]))
            x = np.array([float(r["rc_m"]) for r in series])
            y, low, high = [[float(r[key]) * factor if r[key] else np.nan for r in series]
                            for key in ["mean", "ci95_low", "ci95_high"]]
            ax.plot(x, y, color=color, label=title, marker=".", linewidth=1.5)
            ax.fill_between(x, low, high, color=color, alpha=.15, linewidth=0)
        ax.axvline(28, color="#767676", linestyle="--", linewidth=.8)
        ax.set_title(label, fontsize=10)
        ax.set_xticks([12, 16, 20, 24, 28])
        ax.grid(alpha=.2)
    handles, labels = axes.flat[0].get_legend_handles_labels()
    axes.flat[-1].axis("off")
    axes.flat[-1].legend(handles, labels, loc="center", frameon=False)
    fig.supxlabel("İletişim yarıçapı (m)")
    fig.supylabel(METRICS[metric])
    save(fig, metric)


def control_plot():
    rows = read("kontrol_koordinatlari.csv")
    fig, axes = plt.subplots(1, 2, figsize=(8, 4), layout="constrained")
    for ax, config, title in zip(axes, ["canonical", "boundary"],
                                 ["Mevcut üçgensel kafes", "Sınırları dolduran kontrol"]):
        coords = [(float(r["x_m"]), float(r["y_m"])) for r in rows if r["configuration"] == config]
        for x, y in coords:
            ax.add_patch(plt.Circle((x, y), 12, color="#155aa1", alpha=.08, linewidth=0))
        ax.scatter(*zip(*coords), s=8, color="#155aa1")
        ax.scatter(50, 50, marker="*", color="#8f4117", s=60)
        ax.set(xlim=(0, 100), ylim=(0, 100), aspect="equal", title=title, xlabel="x (m)", ylabel="y (m)")
    save(fig, "kontrol")


def tables(rows):
    def fmt(value):
        rounded = Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        return str(rounded).replace(".", "{,}")

    def write(name, data):
        ending = " " + chr(92) * 2 + "\n"
        body = "".join(" & ".join(line) + ending for line in data)
        (FIG / f"{name}.tex").write_text(body + "\\bottomrule\n", encoding="utf-8")

    write("kritik_tablo", [[NAMES[r["method"]], *(fmt(r[k]) for k in ["mean", "std", "min", "max"]),
                            *(r[f"full_count_{rc}"] for rc in [16, 20, 28])]
                           for r in read("kritik_rc_ozet.csv")])
    write("kontrol_tablo", [[name, fmt(r["C_area_pct"]), fmt(r["critical_rc_m"]),
                             fmt(float(r["y_max"]) - float(r["y_min"]))]
                            for name, r in zip(["Mevcut kafes", "Sınır kontrolü"], read("kontrol_ozeti.csv"))])
    summary = {(r["method"], r["experiment"], float(r["condition"]), float(r["rc_m"]), r["metric"]):
               float(r["mean"]) for r in rows if r["mean"]}
    comparisons = []
    for method, label in NAMES.items():
        for kind, condition, short in [("random", .2, "Rastgele"), ("regional", 25, "Bölgesel")]:
            columns = [label, short]
            for metric, factor in [("delta_C_pp", 1), ("C_eff_pct", 1), ("fully_connected_alive", 100)]:
                columns.extend(fmt(summary[method, kind, condition, rc, metric] * factor)
                               for rc in [16, 28])
            comparisons.append(columns)
    write("ariza_tablo", comparisons)

    def value(method, kind, condition, rc, metric):
        factor = 100 if metric == "fully_connected_alive" else 1
        return fmt(summary[method, kind, condition, rc, metric] * factor)

    def full(method, kind, condition, rc):
        return value(method, kind, condition, rc, "fully_connected_alive")

    def delta(method, kind, condition, rc):
        return value(method, kind, condition, rc, "delta_C_pp")

    observations = [
        r"Rastgele yerleşimde \(p=0{,}20\) için tam erişim 16 m'de "
        f"{full('random', 'random', .2, 16)}\\%, 20 m'de "
        f"{full('random', 'random', .2, 20)}\\% ve 28 m'de "
        f"{full('random', 'random', .2, 28)}\\% oldu. "
        + r"Aynı koşulda \(\Delta C\) 16 m'deki "
        + f"{delta('random', 'random', .2, 16)} yüzde puandan 28 m'de "
        f"{delta('random', 'random', .2, 28)} yüzde puana indi. Etkin kapsama "
        f"{value('random', 'random', .2, 16, 'C_eff_pct')}\\%'den "
        f"{value('random', 'random', .2, 28, 'C_eff_pct')}\\%'e çıktı.",

        r"\(p=0{,}20\) altında tam erişim, üçgensel kafeste 12,5 m'de "
        f"{full('triangular', 'random', .2, 12.5)}\\% oldu. Yaklaşık karede 13 m'den 14 m'ye "
        f"çıkıldığında {full('square', 'random', .2, 13)}\\%'den "
        f"{full('square', 'random', .2, 14)}\\%'e ulaştı. Vogel'de arızasız 100 yerleşim "
        "13 m'de kritik eşiği aşmasına rağmen aynı arıza koşulunda tam erişim "
        f"13 m'de {full('vogel', 'random', .2, 13)}\\% ve 16 m'de "
        f"{full('vogel', 'random', .2, 16)}\\% oldu. Arızasız eşik, "
        "çalışan düğümlerin arıza sonrasındaki bağlantısı için tek başına yeterli bir öngörü sağlamaz.",

        r"\(R_f=25\) m ve \(r_c=16\) m'de yaklaşık karede tam erişim "
        f"{full('square', 'regional', 25, 16)}\\%, üçgensel kafeste "
        f"{full('triangular', 'regional', 25, 16)}\\% idi. "
        + r"Buna karşın \(\Delta C\) sırasıyla "
        + f"{delta('square', 'regional', 25, 16)} ve "
        f"{delta('triangular', 'regional', 25, 16)} yüzde puandı. "
        "Tam erişim olayı ve erişilemeyen kapsama alanı yöntemleri farklı sıralayabilir.",
    ]
    (FIG / "bulgular.tex").write_text("\n\n".join(observations) + "\n", encoding="utf-8")


def main():
    FIG.mkdir(exist_ok=True)
    rows = read("ariza_ozet.csv")
    critical_plot()
    control_plot()
    for metric in METRICS:
        failure_plot(metric, rows)
    tables(rows)


if __name__ == "__main__":
    main()
