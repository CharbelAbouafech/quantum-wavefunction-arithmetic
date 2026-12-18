"""Phase 2: check the float64 2D double-slit simulation against theory.

Run from the repo root:  python -m scripts.phase2_reference
Writes results/phase2_checks.csv, results/phase2_screen.csv and
results/phase2_double_slit.png.
"""
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from qsim import metrics, theory
from qsim.experiments2d import DOUBLE_SLIT, run_double_slit

SNAPSHOT_TIME = 11.0


def main():
    p = DOUBLE_SLIT
    both = run_double_slit("both", snapshot_times=(SNAPSHOT_TIME,))
    one = run_double_slit("one")
    closed = run_double_slit("none")
    y = both["grid"].y
    window = p["fringe_window"]

    wavelength = 2 * np.pi / p["k0"]
    distance, separation = both["screen_distance"], p["slit_separation"]
    exact_spacing = theory.fringe_position(1, wavelength, distance, separation)
    far_field_spacing = theory.fringe_spacing_far_field(wavelength, distance, separation)
    fringes = metrics.fringe_measurements(y, both["pattern"], window)

    inside = np.abs(y) <= window
    one_slit_peaks, _ = metrics.find_maxima(y[inside], one["pattern"][inside])

    rows = []  # (check, measured, theory, error, limit, pass)
    worst_norm = max(r["norm_drift"] for r in (both, one, closed))
    rows.append(("norm drift (worst of 3 runs)", worst_norm, 0.0, worst_norm, 1e-10,
                 worst_norm < 1e-10))
    error = abs(fringes["spacing"] - exact_spacing) / exact_spacing
    rows.append(("fringe spacing vs exact path difference", fringes["spacing"],
                 exact_spacing, error, 0.05, error < 0.05))
    error = abs(fringes["spacing"] - far_field_spacing) / far_field_spacing
    rows.append(("fringe spacing vs lambda D / d (not a pass check)", fringes["spacing"],
                 far_field_spacing, error, "", ""))
    model = metrics.envelope_model(y, one["pattern"], wavelength, distance, separation)
    model_spacing = metrics.fringe_measurements(y, model, window)["spacing"]
    error = abs(fringes["spacing"] - model_spacing) / model_spacing
    rows.append(("fringe spacing vs envelope x interference model (recorded)",
                 fringes["spacing"], model_spacing, error, "", ""))
    corrected, corrected_peaks = metrics.envelope_corrected_spacing(
        y, both["pattern"], one["pattern"], 22.0)
    error = abs(corrected - exact_spacing) / exact_spacing
    rows.append(("fringe spacing m=1, envelope divided out (recorded)", corrected,
                 exact_spacing, error, "", ""))
    second = (corrected_peaks[-1] - corrected_peaks[0]) / 2
    exact_second = theory.fringe_position(2, wavelength, distance, separation)
    rows.append(("fringe position m=2, envelope divided out (recorded)", second,
                 exact_second, abs(second - exact_second) / exact_second, "", ""))
    leak = closed["peak_crossed"]
    rows.append(("closed wall: largest forward probability through screen", leak, 0.0,
                 leak, 1e-8, leak < 1e-8))
    rows.append(("closed wall: net through screen by t=20 (recorded)",
                 closed["crossed_screen"], "", "", "", ""))
    rows.append(("one slit: maxima on screen (1 = no fringes)", len(one_slit_peaks), 1,
                 abs(len(one_slit_peaks) - 1), 0, len(one_slit_peaks) == 1))
    rows.append(("fringe contrast (recorded)", fringes["contrast"], "", "", "", ""))
    rows.append(("probability through screen by t=20, two slits (recorded)", both["crossed_screen"],
                 "", "", "", ""))
    rows.append(("probability through screen by t=20, one slit (recorded)", one["crossed_screen"],
                 "", "", "", ""))
    drift = abs(both["energy_end"] - both["energy_start"]) / both["energy_start"]
    rows.append(("energy drift, two slits (recorded)", both["energy_end"],
                 both["energy_start"], drift, "", ""))

    with open("results/phase2_checks.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["check", "measured", "theory", "error", "limit", "pass"])
        writer.writerows(rows)
    with open("results/phase2_screen.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["y", "two_slits", "one_slit", "closed"])
        writer.writerows(zip(y, both["pattern"], one["pattern"], closed["pattern"]))
    for row in rows:
        print(" | ".join(str(item) for item in row))
    print("two-slit maxima at", np.round(fringes["peak_positions"], 3))
    print("exact positions m=1,2:", [round(float(theory.fringe_position(
        m, wavelength, distance, separation)), 3) for m in (1, 2)])
    print("one-slit maxima at", np.round(one_slit_peaks, 3))

    plot(both, one, [theory.fringe_position(m, wavelength, distance, separation)
                     for m in (-2, -1, 0, 1, 2)])


def plot(both, one, predicted):
    p = DOUBLE_SLIT
    grid = both["grid"]
    fig, (left, right) = plt.subplots(1, 2, figsize=(9, 4), width_ratios=(1.25, 1))

    density = np.abs(both["snapshots"][SNAPSHOT_TIME]) ** 2
    shown = (grid.x >= 20) & (grid.x <= 110)
    rows_shown = np.abs(grid.y) <= 40
    image = np.sqrt(density[shown][:, rows_shown]).T
    left.imshow(image, origin="lower", cmap="Blues", aspect="equal",
                extent=(20, 110, -40, 40), interpolation="bilinear")
    wall = np.ma.masked_less(both["v"][shown][:, rows_shown].T, 0.5 * p["wall_height"])
    left.imshow(wall, origin="lower", cmap="gray", vmin=0, vmax=4 * p["wall_height"],
                extent=(20, 110, -40, 40), interpolation="nearest")
    wall_x = (p["wall_left"],)
    left.axvline(p["screen_x"], color="0.35", linewidth=1, linestyle=(0, (4, 3)))
    left.text(p["screen_x"] + 1.5, 36, "screen", fontsize=9, color="0.25", va="top")
    left.text(wall_x[0] - 1.5, 36, "wall", fontsize=9, color="0.25", va="top", ha="right")
    left.set_xlabel("x")
    left.set_ylabel("y")
    left.set_title(rf"$\sqrt{{|\psi|^2}}$ at t = {SNAPSHOT_TIME:g}", fontsize=10, loc="left")

    scale = both["pattern"].max()
    right.plot(grid.y, both["pattern"] / scale, color="#2a6fbb", linewidth=1.8,
               label="two slits")
    right.plot(grid.y, one["pattern"] / scale, color="#c8641e", linewidth=1.8,
               linestyle=(0, (5, 2)), label="one slit")
    for i, position in enumerate(predicted):
        right.axvline(position, color="0.6", linewidth=0.8, zorder=0,
                      label="theory maxima" if i == 0 else None)
    right.set_xlim(-p["fringe_window"] - 5, p["fringe_window"] + 5)
    right.set_ylim(0, 1.3)
    right.set_xlabel("position on screen, y")
    right.set_ylabel("probability through screen (scaled)")
    right.spines[["top", "right"]].set_visible(False)
    right.legend(frameon=False, fontsize=9, ncols=3, loc="upper center",
                 handlelength=1.6, columnspacing=1.2)
    fig.tight_layout()
    fig.savefig("results/phase2_double_slit.png", dpi=200)


if __name__ == "__main__":
    main()
