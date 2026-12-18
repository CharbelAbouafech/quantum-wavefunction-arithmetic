"""Phase 8: builds the offline demo page.

Packs the saved frames and sweep results into one HTML file with no outside
links, so it opens from disk in any current browser.

Run from the repo root:  python -m scripts.build_demo
Reads results/frames/, results/phase4_*.csv and demo/template.html.
Writes demo/index.html.
"""
import base64
import csv
import json
import os
import zlib

import numpy as np

from qsim.experiments import TUNNELING
from qsim.experiments2d import DOUBLE_SLIT

FRAMES = "results/frames"
DENSITY_SCALE_1D = 0.5      # densities are stored as 16-bit fractions of this
HEADLINE = "fixed_F21_nearest_even_saturate_4mult_phase25"

# (file name, label in the menu, short label)
CHOICES_1D = [
    (HEADLINE, "Fixed point, 23-bit word with 27-bit phase (smallest robust design)", "23x27"),
    ("fixed_F24_nearest_even_saturate_4mult", "Fixed point, 26-bit word", "26-bit"),
    ("fixed_F20_nearest_even_saturate_4mult", "Fixed point, 22-bit word", "22-bit"),
    ("fixed_F16_nearest_even_saturate_4mult", "Fixed point, 18-bit word", "18-bit"),
    ("fixed_F12_nearest_even_saturate_4mult", "Fixed point, 14-bit word", "14-bit"),
    ("fixed_F10_nearest_even_saturate_4mult", "Fixed point, 12-bit word", "12-bit"),
    ("fixed_F8_nearest_even_saturate_4mult", "Fixed point, 10-bit word", "10-bit"),
    ("fixed_F16_truncate_saturate_4mult", "Fixed point, 18-bit word, truncation", "18-bit trunc"),
    ("fixed_F16_nearest_even_wrap_4mult_x4", "Fixed point, 18-bit word, forced overflow (wrap)",
     "overflow"),
    ("float32_4mult", "Floating point, 32-bit", "float32"),
    ("float16_4mult", "Floating point, 16-bit (half precision)", "float16"),
    ("bfloat16_4mult", "Floating point, bfloat16", "bfloat16"),
]
CHOICES_2D = [
    (HEADLINE, "Fixed point, 23-bit word with 27-bit phase (smallest robust design)", "23x27"),
    ("fixed_F16_nearest_even_saturate_4mult", "Fixed point, 18-bit word", "18-bit"),
    ("fixed_F12_nearest_even_saturate_4mult", "Fixed point, 14-bit word", "14-bit"),
    ("fixed_F8_nearest_even_saturate_4mult", "Fixed point, 10-bit word", "10-bit"),
]


def read(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def pack(array):
    return base64.b64encode(zlib.compress(array.tobytes(), 9)).decode("ascii")


def number(text):
    value = float(text)
    return value if np.isfinite(value) else None


def build_1d():
    p = TUNNELING
    rows = {r["name"]: r for r in read("results/phase4_1d.csv")}
    for r in read("results/phase4_1d_robustness.csv"):      # the headline design is only here
        if r["variant"] == "baseline":
            rows.setdefault(r["name"], r)
    barrier = [p["barrier_left"], p["barrier_left"] + p["barrier_cells"] * p["length"]
               / (p["n_points"] + 1)]

    def entry(name, label="", short=""):
        z = np.load(f"{FRAMES}/1d_{name}.npz")
        density = np.abs(z["frames"].astype(np.complex128)) ** 2
        dx = z["x"][1] - z["x"][0]
        stored = np.clip(np.nan_to_num(density, nan=0.0, posinf=1e30) / DENSITY_SCALE_1D, 0, 1)
        row = rows[name]
        return z, dict(
            id=name, label=label, short=short, **{"pass": row["pass"] == "True"},
            normDrift=number(row["norm_drift"]),
            norms=[float(v) for v in density.sum(axis=1) * dx],
            right=[float(v) for v in density[:, z["x"] > barrier[1]].sum(axis=1) * dx],
            data=pack(np.round(stored * 65535).astype("<u2")))

    z, reference = entry("float64")
    configs = [entry(*c)[1] for c in CHOICES_1D if os.path.exists(f"{FRAMES}/1d_{c[0]}.npz")]
    return dict(x=[float(z["x"][0]), float(z["x"][-1])], dx=float(z["x"][1] - z["x"][0]),
                n=len(z["x"]), frames=len(z["times"]), times=[float(t) for t in z["times"]],
                scale=DENSITY_SCALE_1D, barrier=barrier, reference=reference, configs=configs)


def build_2d():
    p = DOUBLE_SLIT
    rows = {r["name"]: r for r in read("results/phase4_2d.csv")}
    with open("results/phase4_2d_screen.csv", newline="") as f:
        columns = list(zip(*csv.reader(f)))
    patterns = {c[0]: [float(v) for v in c[1:]] for c in columns}
    # Each frame is shaded against the reference's peak in that frame, so the
    # packet stays visible as it spreads and both panels share one scale.
    top = np.load(f"{FRAMES}/2d_float64.npz")["frames"].max(axis=(1, 2), keepdims=True)

    def entry(name, label="", short=""):
        z = np.load(f"{FRAMES}/2d_{name}.npz")
        # square root so the faint fringes show; rows of the image run along y
        shade = np.sqrt(np.clip(np.nan_to_num(z["frames"], nan=0.0, posinf=1e30) / top, 0, 1))
        row = rows[name]
        return z, dict(
            id=name, label=label, short=short, **{"pass": row["pass"] == "True"},
            normDrift=number(row["norm_drift"]), energyDrift=number(row["energy_drift"]),
            spacingChange=number(row["spacing_change"]), pattern=patterns[name],
            data=pack(np.round(shade * 255).astype(np.uint8).transpose(0, 2, 1)))

    z, reference = entry("float64")
    configs = [entry(*c)[1] for c in CHOICES_2D if os.path.exists(f"{FRAMES}/2d_{c[0]}.npz")]
    n_x, n_y = z["frames"].shape[1:]
    half_y = n_y * p["dx"]          # frames are 2 by 2 averages of a centred block
    wall_right = p["wall_left"] + p["wall_cells"] * p["dx"]
    half = p["slit_separation"] / 2
    return dict(w=n_x, h=n_y, frames=len(z["times"]), times=[float(t) for t in z["times"]],
                x=[20.0, 110.0], y=[-half_y, half_y], wall=[p["wall_left"], wall_right],
                slits=[-half, half], slitWidth=p["slit_cells"] * p["dx"], screen=p["screen_x"],
                patternY=patterns[columns[0][0]], reference=reference, configs=configs)


def main():
    data = dict(one=build_1d(), two=build_2d())
    with open("demo/template.html", encoding="utf-8") as f:
        page = f.read().replace("/*DATA*/", json.dumps(data, separators=(",", ":")))
    with open("demo/index.html", "w", encoding="utf-8", newline="\n") as f:
        f.write(page)
    print(f"wrote demo/index.html ({len(page) / 1e6:.1f} MB): "
          f"{len(data['one']['configs'])} formats in 1D, {len(data['two']['configs'])} in 2D")


if __name__ == "__main__":
    main()
