"""Phase 4 figures, built only from the CSV files.

Run from the repo root:  python -m scripts.phase4_plots
Writes results/phase4_1d_wordsize.png, results/phase4_2d_wordsize.png and
results/phase4_1d_robustness.png.
"""
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from qsim.sweeps import LIMITS

# Colour-blind-safe colours (Okabe-Ito); each series also has its own marker.
SERIES = {
    "truncate": ("truncate", "#D55E00", "v"),
    "half_up": ("half up", "#E69F00", "s"),
    "nearest_even": ("nearest even", "#0072B2", "o"),
    "wide": ("nearest even, 32-bit phase word", "#009E73", "D"),
}


def read(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def series_of(row):
    """Which line a fixed-point row belongs to, or None if it is another sweep."""
    if (row["format"] != "fixed" or row["overflow"] != "saturate" or row["design"] != "4mult"
            or row["scale_boost"] != "1"):
        return None
    if row["phase_frac_bits"] != row["frac_bits"]:
        wide = row["phase_frac_bits"] == "30" and row["rounding"] == "nearest_even"
        return "wide" if wide else None
    return row["rounding"]


def plot_panels(rows, panels, path, title):
    fig, axes = plt.subplots(1, len(panels), figsize=(3.4 * len(panels), 3.6), sharex=True)
    for ax, (column, label) in zip(axes, panels):
        for key, (name, colour, marker) in SERIES.items():
            points = sorted((int(r["frac_bits"]), float(r[column])) for r in rows
                            if series_of(r) == key and r[column] not in ("", "nan"))
            if points:
                ax.plot(*zip(*points), color=colour, marker=marker, markersize=5,
                        linewidth=1.5, label=name)
            for r in rows:      # a run whose pattern had no fringes at all
                if series_of(r) == key and r[column] == "nan":
                    ax.annotate("no fringes", (int(r["frac_bits"]), 0.97),
                                xycoords=ax.get_xaxis_transform(), fontsize=8, color="0.3",
                                ha="center", va="top", rotation=90)
        ax.axhline(LIMITS[column], color="0.35", linewidth=1, linestyle=(0, (4, 3)))
        ax.text(0.02, LIMITS[column], " limit", transform=ax.get_yaxis_transform(),
                fontsize=8, color="0.3", va="bottom")
        ax.set_yscale("log")
        ax.set_title(label, fontsize=10, loc="left")
        ax.set_xlabel("fractional bits F  (word = F + 2)")
        ax.set_xticks(sorted({int(r["frac_bits"]) for r in rows if series_of(r)}))
        ax.grid(axis="y", color="0.9", linewidth=0.6)
        ax.spines[["top", "right"]].set_visible(False)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncols=len(labels), frameon=False,
               fontsize=9, bbox_to_anchor=(0.5, 0.995))
    fig.suptitle(title, fontsize=10, x=0.01, y=0.03, ha="left", va="bottom", color="0.3")
    fig.tight_layout(rect=(0, 0.04, 1, 0.93))
    fig.savefig(path, dpi=200)
    print("wrote", path)


def plot_robustness(rows):
    """Worst result over the 8 perturbed 1D runs, as a fraction of its limit."""
    groups = [
        ("same-width phase", "#0072B2", "o",
         lambda r: r["phase_frac_bits"] == r["frac_bits"] and r["rounding"] == "nearest_even"),
        ("phase 4 bits wider", "#009E73", "D",
         lambda r: int(r["phase_frac_bits"]) == int(r["frac_bits"]) + 4
         and r["rounding"] == "nearest_even"),
        ("32-bit phase word", "#E69F00", "s",
         lambda r: r["phase_frac_bits"] == "30" and r["rounding"] == "nearest_even"),
        ("32-bit phase word, truncate", "#D55E00", "v",
         lambda r: r["phase_frac_bits"] == "30" and r["rounding"] == "truncate"),
    ]
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    for name, colour, marker, belongs in groups:
        points = sorted((int(r["word_bits"]), float(r["worst_fraction_of_limit"]), r["passes"])
                        for r in rows if belongs(r))
        ax.plot([p[0] for p in points], [p[1] for p in points], color=colour, marker=marker,
                markersize=6, linewidth=1.5, label=name)
        for word, value, passes in points:      # open marker: not all 8 runs passed
            if passes != "8":
                ax.plot(word, value, marker=marker, markersize=6, color="white",
                        markeredgecolor=colour, markeredgewidth=1.5, zorder=3)
    ax.axhline(1, color="0.35", linewidth=1, linestyle=(0, (4, 3)))
    ax.text(0.01, 1, " limit", transform=ax.get_yaxis_transform(), fontsize=8, color="0.3",
            va="bottom")
    ax.set_yscale("log")
    ax.set_xlabel("wavefunction word size (bits)")
    ax.set_ylabel("worst of 8 runs / limit")
    ax.set_title("filled marker: all 8 runs pass;  open marker: at least one fails",
                 fontsize=9, loc="left", color="0.3")
    ax.grid(axis="y", color="0.9", linewidth=0.6)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig("results/phase4_1d_robustness.png", dpi=200)
    print("wrote results/phase4_1d_robustness.png")


if __name__ == "__main__":
    plot_panels(read("results/phase4_1d.csv"),
                [("norm_drift", "norm drift"), ("energy_drift", "energy drift (relative)"),
                 ("transmission_change", "tunneling probability change (relative)")],
                "results/phase4_1d_wordsize.png", "1D tunneling, fixed point, 8000 steps")
    if os.path.exists("results/phase4_2d.csv"):
        plot_panels(read("results/phase4_2d.csv"),
                    [("norm_drift", "norm drift"), ("energy_drift", "energy drift (relative)"),
                     ("spacing_change", "fringe spacing change (relative)"),
                     ("contrast_change", "fringe contrast change (absolute)")],
                    "results/phase4_2d_wordsize.png", "2D double slit, fixed point, 2000 steps")
    if os.path.exists("results/phase4_1d_robustness_summary.csv"):
        plot_robustness(read("results/phase4_1d_robustness_summary.csv"))
