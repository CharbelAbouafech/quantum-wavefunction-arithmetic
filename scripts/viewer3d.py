"""3D views of the two simulations (PyVista).

Run from the repo root:

    python -m scripts.viewer 1d-3d   tunneling through a barrier
    python -m scripts.viewer 2d-3d   double slit

The surface's height and colour are the probability density. It plays on a
loop. Left and Right arrows switch the number format, Space pauses, dragging
turns the view.
"""
import csv
import os
import time

import numpy as np
import pyvista as pv

from qsim.experiments import TUNNELING
from qsim.experiments2d import DOUBLE_SLIT

FRAMES = "results/frames"
FPS = 12
FORMATS_1D = [
    ("float64", "64-bit reference"),
    ("fixed_F21_nearest_even_saturate_4mult_phase25", "23-bit fixed point (27-bit phase)"),
    ("fixed_F16_nearest_even_saturate_4mult", "18-bit fixed point"),
    ("fixed_F12_nearest_even_saturate_4mult", "14-bit fixed point"),
    ("fixed_F8_nearest_even_saturate_4mult", "10-bit fixed point"),
    ("float32_4mult", "32-bit float"),
    ("float16_4mult", "16-bit float"),
]
FORMATS_2D = [
    ("float64", "64-bit reference"),
    ("fixed_F21_nearest_even_saturate_4mult_phase25", "23-bit fixed point (27-bit phase)"),
    ("fixed_F16_nearest_even_saturate_4mult", "18-bit fixed point"),
    ("fixed_F12_nearest_even_saturate_4mult", "14-bit fixed point"),
    ("fixed_F8_nearest_even_saturate_4mult", "10-bit fixed point"),
]


def read_pass(*paths):
    passed = {}
    for path in paths:
        with open(path, newline="") as f:
            for row in csv.DictReader(f):
                if row.get("variant", "baseline") == "baseline":
                    passed.setdefault(row["name"], row["pass"] == "True")
    return passed


def scene(pl, title, kind, formats, passed, times, grid_x, grid_y, height_scale, relative_height):
    """Adds the animated surface and the keys. relative_height(name, i) is the density
    of format `name` at frame i as a 2D array, relative to the reference peak."""
    formats = [f for f in formats if os.path.exists(f"{FRAMES}/{kind}_{f[0]}.npz")]
    surface = pv.StructuredGrid(grid_x, grid_y, np.zeros_like(grid_x))
    surface["density"] = np.zeros(surface.n_points)
    pl.add_mesh(surface, scalars="density", cmap="viridis", clim=(0, 1), smooth_shading=True,
                scalar_bar_args=dict(title="density / peak", vertical=True))
    pl.add_text("left/right: format   space: pause", position="lower_left", font_size=8)
    state = dict(format=0, frame=0, playing=True)

    def redraw():
        name, label = formats[state["format"]]
        i = state["frame"]
        height = np.clip(np.nan_to_num(relative_height(name, i), posinf=1e30), 0, 1.6)
        points = surface.points
        points[:, 2] = (height * height_scale).ravel(order="F")
        surface.points = points
        surface["density"] = np.clip(height, 0, 1).ravel(order="F")
        verdict = "" if name == "float64" else ("  [pass]" if passed[name] else "  [fail]")
        pl.add_text(f"{title}, {label}{verdict}   t = {times[i]:.1f}", position="upper_left",
                    font_size=11, name="caption")

    def advance():
        state["frame"] = (state["frame"] + 1) % len(times)
        redraw()

    def switch(step):
        state["format"] = (state["format"] + step) % len(formats)
        redraw()

    pl.add_key_event("space", lambda: state.update(playing=not state["playing"]))
    pl.add_key_event("Right", lambda: switch(1))
    pl.add_key_event("Left", lambda: switch(-1))
    redraw()
    return pl, state, advance


def build_tunneling(off_screen=False):
    passed = read_pass("results/phase4_1d.csv", "results/phase4_1d_robustness.csv")
    reference = np.load(f"{FRAMES}/1d_float64.npz")
    x, times = reference["x"], reference["times"]
    density = {"float64": np.abs(reference["frames"]) ** 2}
    peak = density["float64"].max(axis=1)       # each frame is relative to its reference peak
    depth = np.linspace(-20, 20, 8)             # the 1D curve is drawn as a strip this wide
    grid_x, grid_y = np.meshgrid(x, depth, indexing="ij")
    height_scale = 32.0

    def relative_height(name, i):
        if name not in density:
            density[name] = np.abs(np.load(f"{FRAMES}/1d_{name}.npz")["frames"]) ** 2
        return np.repeat((density[name][i] / peak[i])[:, None], len(depth), axis=1)

    pl = pv.Plotter(window_size=(1100, 720), off_screen=off_screen, title="Tunneling")
    left = TUNNELING["barrier_left"]
    pl.add_mesh(pv.Box((left, left + 1.0, -20, 20, 0, 0.6 * height_scale)), color="grey",
                opacity=0.45)
    pl.show_grid(bounds=(x[0], x[-1], -20, 20, 0, height_scale), xtitle="x", ytitle=" ",
                 ztitle="density", show_ylabels=False, show_zlabels=False, font_size=10)
    pl.camera_position = [(150, -265, 135), (100, 0, 4), (0, 0, 1)]
    return scene(pl, "tunneling", "1d", FORMATS_1D, passed, times, grid_x, grid_y, height_scale,
                 relative_height)


def build_double_slit(off_screen=False):
    p = DOUBLE_SLIT
    passed = read_pass("results/phase4_2d.csv")
    reference = np.load(f"{FRAMES}/2d_float64.npz")
    times, frames = reference["times"], {"float64": reference["frames"]}
    peak = reference["frames"].max(axis=(1, 2))     # each frame is relative to its reference peak
    n_x, n_y = reference["frames"].shape[1:]
    half_y = n_y * p["dx"]
    grid_x, grid_y = np.meshgrid(np.linspace(20, 110, n_x), np.linspace(-half_y, half_y, n_y),
                                 indexing="ij")
    height_scale = 15.0

    def relative_height(name, i):
        if name not in frames:
            frames[name] = np.load(f"{FRAMES}/2d_{name}.npz")["frames"]
        return frames[name][i] / peak[i]

    pl = pv.Plotter(window_size=(1100, 720), off_screen=off_screen, title="Double slit")
    half, gap = p["slit_separation"] / 2, p["slit_cells"] * p["dx"] / 2
    for low, high in ((-half_y, -half - gap), (-half + gap, half - gap), (half + gap, half_y)):
        pl.add_mesh(pv.Box((p["wall_left"], p["wall_left"] + 1.2, low, high, 0, 2.5)),
                    color="grey")
    pl.show_grid(bounds=(20, 110, -half_y, half_y, 0, height_scale), xtitle="x", ytitle="y",
                 ztitle="density", show_zlabels=False, font_size=10)
    pl.camera_position = [(178, -118, 108), (66, 2, -6), (0, 0, 1)]
    return scene(pl, "double slit", "2d", FORMATS_2D, passed, times, grid_x, grid_y,
                 height_scale, relative_height)


def run(pl, state, advance, seconds=None):
    """Shows the window and plays the animation until it is closed.

    VTK timers did not fire reliably here, so this loop handles the window's
    events itself. `seconds` stops the loop early (used for testing).
    """
    pl.show(interactive_update=True, auto_close=False)
    pl.iren.add_observer("ExitEvent", lambda *_: state.update(closed=True))
    start = last = time.perf_counter()
    while not state.get("closed"):
        pl.update(stime=5)
        now = time.perf_counter()
        if state["playing"] and now - last >= 1 / FPS:
            last = now
            advance()
        if seconds is not None and now - start > seconds:
            break
    pl.close()


def main(which="2d"):
    run(*(build_tunneling() if which == "1d" else build_double_slit()))


if __name__ == "__main__":
    main()
