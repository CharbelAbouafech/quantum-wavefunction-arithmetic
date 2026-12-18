"""Phase 4: accuracy sweeps over number format, word size, rounding, overflow, design.

Run from the repo root:
    python -m scripts.phase4_sweeps 1d
    python -m scripts.phase4_sweeps 2d
    python -m scripts.phase4_sweeps 2d resume    (only the runs not yet in the CSV)
Writes results/phase4_1d.csv or results/phase4_2d.csv (one row per run, with
its full settings), screen patterns, and reduced frames for the demo.
"""
import csv
import os
import sys

import numpy as np

from qsim import sweeps
from qsim.experiments import TUNNELING
from qsim.experiments2d import DOUBLE_SLIT

FRAME_DIR = "results/frames"


def write_csv(path, rows):
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def sweep_1d():
    times = tuple(np.arange(0, TUNNELING["t_end"] + 0.25, 0.5))
    rows, reference, scales = [], None, {}
    for cfg in sweeps.CONFIGS_1D:
        row, run = sweeps.run_1d(cfg, reference, scales, snapshot_times=times)
        if cfg["format"] == "float64":
            reference, scales = run, run["multiplier_scales"]
        row = {"name": sweeps.config_name(cfg), **row}
        rows.append(row)
        # every 4th grid point is enough for the demo
        frames = np.array([run["snapshots"][t][::4] for t in times], dtype=np.complex64)
        np.savez_compressed(f"{FRAME_DIR}/1d_{row['name']}.npz", frames=frames,
                            x=run["box"].x[::4], times=np.array(times))
        print("{name:42s} norm={norm_drift:.3g} energy={energy_drift:.3g} "
              "T_change={transmission_change:.3g} overflow={overflow_count} pass={pass}"
              .format(**row), flush=True)
        write_csv("results/phase4_1d.csv", rows)


def reduce_density(psi):
    """|psi|^2 on the region the demo shows, averaged over 2 by 2 blocks."""
    p = DOUBLE_SLIT
    i0, i1 = int(20 / p["dx"]), int(110 / p["dx"])
    j0, j1 = p["ny"] // 2 - 200, p["ny"] // 2 + 200
    density = np.abs(psi[i0:i1, j0:j1]) ** 2
    return density.reshape(density.shape[0] // 2, 2, density.shape[1] // 2, 2).mean(
        axis=(1, 3)).astype(np.float32)


def sweep_2d():
    times = tuple(np.arange(0, DOUBLE_SLIT["t_end"] + 0.25, 0.5))
    keep_frames = {"float64", "fixed_F8_nearest_even_saturate_4mult",
                   "fixed_F12_nearest_even_saturate_4mult",
                   "fixed_F16_nearest_even_saturate_4mult"}
    rows, patterns, reference, scales = [], {}, None, {}
    done = {}
    if "resume" in sys.argv and os.path.exists("results/phase4_2d.csv"):
        with open("results/phase4_2d.csv", newline="") as f:
            done = {row["name"]: row for row in csv.DictReader(f)}
        with open("results/phase4_2d_screen.csv", newline="") as f:
            columns = list(zip(*csv.reader(f)))
        old_patterns = {c[0]: np.array(c[1:], dtype=float) for c in columns[1:]}
    for cfg in sweeps.CONFIGS_2D:
        name = sweeps.config_name(cfg)
        if name in done and name != "float64":      # float64 is rerun as the reference
            rows.append(done[name])
            patterns[name] = old_patterns[name]
            continue
        options = dict(snapshot_times=times, snapshot_reduce=reduce_density) \
            if name in keep_frames else {}
        row, run = sweeps.run_2d(cfg, reference, scales, **options)
        if cfg["format"] == "float64":
            reference, scales = run, run["multiplier_scales"]
        row = {"name": name, **row}
        rows.append(row)
        patterns[name] = run["pattern"]
        if name in keep_frames:
            np.savez_compressed(f"{FRAME_DIR}/2d_{name}.npz", times=np.array(times),
                                frames=np.array([run["snapshots"][t] for t in times]))
        print("{name:42s} norm={norm_drift:.3g} energy={energy_drift:.3g} "
              "spacing_change={spacing_change:.3g} contrast_change={contrast_change:.3g} "
              "overflow={overflow_count} pass={pass} ({seconds}s)".format(**row), flush=True)
        save_2d(rows, patterns, reference["grid"].y)
    save_2d(rows, patterns, reference["grid"].y)    # also covers runs skipped by resume


def save_2d(rows, patterns, y):
    write_csv("results/phase4_2d.csv", rows)
    with open("results/phase4_2d_screen.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["y"] + list(patterns))
        writer.writerows(zip(y, *patterns.values()))


if __name__ == "__main__":
    os.makedirs(FRAME_DIR, exist_ok=True)
    {"1d": sweep_1d, "2d": sweep_2d}[sys.argv[1]]()
