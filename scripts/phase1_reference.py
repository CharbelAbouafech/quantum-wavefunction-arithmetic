"""Phase 1: check the float64 1D simulation against exact theory.

Run from the repo root:  python -m scripts.phase1_reference
Writes results/phase1_checks.csv and results/phase1_tunneling.png.
"""
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from qsim import theory
from qsim.experiments import (TUNNELING, measured_box_energy, run_tunneling,
                              time_step_errors)

SNAPSHOT_TIMES = (0.0, 20.0, 40.0)


def main():
    p = TUNNELING
    rows = []  # (check, measured, theory, error, limit, pass)

    run = run_tunneling(snapshot_times=SNAPSHOT_TIMES)
    rows.append(("norm drift", run["norm_drift"], 0.0, run["norm_drift"], 1e-10,
                 run["norm_drift"] < 1e-10))

    for n in (1, 2, 3, 5, 8):
        measured, exact = measured_box_energy(n), theory.box_energy(n, 10.0)
        error = abs(measured - exact) / exact
        rows.append((f"box level n={n}", measured, exact, error, 1e-3, error < 1e-3))

    width = run["edges"][1] - run["edges"][0]
    exact = theory.packet_transmission(p["k0"], p["sigma"], p["barrier_height"], width)
    error = abs(run["transmission"] - exact) / exact
    rows.append(("tunneling probability", run["transmission"], exact, error, 0.01,
                 error < 0.01))

    coarse, fine = time_step_errors([0.005, 0.0025])
    ratio = coarse / fine
    rows.append(("time step error ratio", ratio, 4.0, abs(ratio - 4), 0.5,
                 3.5 < ratio < 4.5))

    energy_drift = abs(run["energy_end"] - run["energy_start"]) / run["energy_start"]
    rows.append(("energy drift (no limit set)", run["energy_end"], run["energy_start"],
                 energy_drift, "", ""))

    with open("results/phase1_checks.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["check", "measured", "theory", "error", "limit", "pass"])
        writer.writerows(rows)
    for row in rows:
        print("{:30s} measured={:<22.15g} theory={:<22.15g} error={:<10.3g} limit={} pass={}"
              .format(*row))

    plot_snapshots(run)


def plot_snapshots(run):
    box = run["box"]
    labels = {0.0: "before", 20.0: "at the barrier", 40.0: "after"}
    fig, axes = plt.subplots(3, 1, figsize=(7, 5.2), sharex=True, sharey=True)
    for ax, t in zip(axes, SNAPSHOT_TIMES):
        ax.axvspan(*run["edges"], color="0.55", linewidth=0)
        ax.plot(box.x, np.abs(run["snapshots"][t]) ** 2, color="#2a6fbb", linewidth=1.5)
        ax.text(0.99, 0.86, f"t = {t:g}  ({labels[t]})", transform=ax.transAxes,
                ha="right", va="top", fontsize=9)
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_ylabel(r"$|\psi|^2$")
    axes[0].annotate("barrier", xy=(run["edges"][1], 0.05), xytext=(108, 0.05),
                     fontsize=9, va="center", color="0.3")
    axes[2].text(0.99, 0.55, f"transmitted: {run['transmission']:.4f}",
                 transform=axes[2].transAxes, ha="right", fontsize=9)
    axes[2].set_xlabel("position x")
    axes[0].set_xlim(0, box.length)
    fig.tight_layout()
    fig.savefig("results/phase1_tunneling.png", dpi=200)


if __name__ == "__main__":
    main()
