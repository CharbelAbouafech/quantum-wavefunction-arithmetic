"""Viewers for the saved simulation runs.

Run from the repo root:

    python -m scripts.viewer 1d       tunneling through a barrier
    python -m scripts.viewer 2d       double slit, seen from above
    python -m scripts.viewer 1d-3d    the same two as 3D surfaces (scripts/viewer3d.py)
    python -m scripts.viewer 2d-3d

Each plays on a loop. Left and Right arrows switch the number format and
Space pauses. Everything shown is a recorded result from results/frames and
the sweep CSV files.
"""
import os
import sys

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import PowerNorm
from matplotlib.patches import Rectangle

from qsim.experiments import TUNNELING
from qsim.experiments2d import DOUBLE_SLIT
from scripts.viewer3d import FORMATS_1D, FORMATS_2D, FPS, FRAMES, read_pass

INK, MUTED, RULE = "#1f2328", "#6e7781", "#d0d7de"
PURPLE, TEAL = "#440154", "#21918c"            # the two ends of viridis used for lines
GOOD, BAD = "#1a7f37", "#cf222e"

plt.rcParams.update({
    "keymap.back": [], "keymap.forward": [],   # Left and Right switch the format instead
    "font.size": 10, "text.color": INK, "axes.labelcolor": MUTED, "axes.edgecolor": RULE,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False,
    "axes.spines.right": False, "figure.facecolor": "white", "toolbar": "None",
})


def animate(fig, title, kind, formats, passed, times, draw):
    """Header, time bar, loop and keys shared by both views. draw(name, i) updates the picture."""
    formats = [f for f in formats if os.path.exists(f"{FRAMES}/{kind}_{f[0]}.npz")]
    state = dict(format=0, frame=0, playing=True)

    fig.text(0.06, 0.945, title, fontsize=15, fontweight="bold", va="center")
    badge = fig.text(0.5, 0.895, "", fontsize=8.5, fontweight="bold", color="white", va="center",
                     bbox=dict(boxstyle="round,pad=0.35", linewidth=0))
    label = fig.text(0.06, 0.895, "", fontsize=11, va="center")
    clock = fig.text(0.94, 0.945, "", fontsize=11, color=MUTED, ha="right", va="center")
    fig.text(0.94, 0.895, "◀ ▶  number format      space  pause", fontsize=8.5, color=MUTED,
             ha="right", va="center")

    bar = fig.add_axes([0.06, 0.035, 0.88, 0.006])          # how far through the run we are
    bar.set_axis_off()
    bar.add_patch(Rectangle((0, 0), 1, 1, color=RULE))
    progress = bar.add_patch(Rectangle((0, 0), 0, 1, color=PURPLE))

    def redraw():
        name, text = formats[state["format"]]
        i = state["frame"]
        draw(name, i)
        if name == "float64":
            word, colour = "REFERENCE", MUTED
        else:
            word, colour = ("PASS", GOOD) if passed[name] else ("FAIL", BAD)
        badge.set_text(word)
        badge.get_bbox_patch().set_facecolor(colour)
        label.set_text(f"{text}   ({state['format'] + 1} of {len(formats)})")
        # the badge sits just after the label, whatever its length
        end = label.get_window_extent().x1 / fig.bbox.width
        badge.set_x(end + 0.02)
        clock.set_text(f"t = {times[i]:.1f}")
        progress.set_width(i / (len(times) - 1))
        fig.canvas.draw_idle()

    def advance():
        if state["playing"]:
            state["frame"] = (state["frame"] + 1) % len(times)
            redraw()

    def on_key(event):
        if event.key == " ":
            state["playing"] = not state["playing"]
        elif event.key in ("left", "right"):
            state["format"] = (state["format"] + (1 if event.key == "right" else -1)) % len(formats)
            redraw()

    fig.canvas.mpl_connect("key_press_event", on_key)
    timer = fig.canvas.new_timer(interval=int(1000 / FPS))
    timer.add_callback(advance)
    timer.start()
    redraw()
    return fig, state, timer


def percent(value):
    return "off scale" if not np.isfinite(value) or value > 9.99 else f"{100 * value:.1f}%"


def view_1d():
    passed = read_pass("results/phase4_1d.csv", "results/phase4_1d_robustness.csv")
    reference = np.load(f"{FRAMES}/1d_float64.npz")
    x, times = reference["x"], reference["times"]
    density = {"float64": np.abs(reference["frames"]) ** 2}
    left = TUNNELING["barrier_left"]
    step = x[1] - x[0]

    fig = plt.figure(figsize=(10.5, 5.8))
    fig.canvas.manager.set_window_title("Tunneling")
    ax = fig.add_axes([0.06, 0.13, 0.88, 0.69])
    top = 1.25 * density["float64"].max()
    ax.axvspan(left, left + 1.0, color="#8c959f", linewidth=0)
    ax.text(left + 0.5, top * 0.985, "barrier", ha="center", va="top", fontsize=8.5, color=MUTED,
            bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
    ref_line, = ax.plot(x, density["float64"][0], color=TEAL, linewidth=1.2, linestyle=(0, (4, 2)),
                        label="64-bit reference")
    line, = ax.plot(x, density["float64"][0], color=PURPLE, linewidth=1.8, label="this format")
    fill = [ax.fill_between(x, density["float64"][0], color=PURPLE, alpha=0.12, linewidth=0)]
    stayed = ax.text(left - 4, top * 0.8, "", ha="right", fontsize=10)
    tunneled = ax.text(left + 5, top * 0.8, "", ha="left", fontsize=10)
    ax.set_xlim(x[0], x[-1])
    ax.set_ylim(0, top)
    ax.set_xlabel("position x")
    ax.set_ylabel("probability density")
    ax.grid(axis="y", color=RULE, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.legend(loc="upper right", frameon=False, fontsize=9)

    def draw(name, i):
        if name not in density:
            density[name] = np.abs(np.load(f"{FRAMES}/1d_{name}.npz")["frames"]) ** 2
        shown = np.nan_to_num(density[name][i], nan=0.0, posinf=1e30)
        ref_line.set_ydata(density["float64"][i])
        line.set_ydata(shown)
        fill[0].remove()
        fill[0] = ax.fill_between(x, np.minimum(shown, top), color=PURPLE, alpha=0.12, linewidth=0)
        stayed.set_text(f"left of the barrier\n{percent(shown[x < left].sum() * step)}")
        tunneled.set_text(f"tunneled through\n{percent(shown[x > left + 1.0].sum() * step)}")

    return animate(fig, "Quantum tunneling", "1d", FORMATS_1D, passed, times, draw)


def view_2d():
    p = DOUBLE_SLIT
    passed = read_pass("results/phase4_2d.csv")
    reference = np.load(f"{FRAMES}/2d_float64.npz")
    times, frames = reference["times"], {"float64": reference["frames"]}
    peak = reference["frames"].max(axis=(1, 2))     # each frame is relative to its reference peak
    n_x, n_y = reference["frames"].shape[1:]
    half_y = n_y * 2 * p["dx"] / 2
    y = np.linspace(-half_y, half_y, n_y, endpoint=False) + p["dx"]
    column = int(round((p["screen_x"] - 20) / (2 * p["dx"])))

    fig = plt.figure(figsize=(10.5, 6.6))
    fig.canvas.manager.set_window_title("Double slit")
    grid = fig.add_gridspec(1, 3, width_ratios=(1, 0.2, 0.022), left=0.06, right=0.94,
                            bottom=0.12, top=0.83, wspace=0.05)
    ax, side, colour_ax = (fig.add_subplot(g) for g in grid)

    image = ax.imshow(np.zeros((n_y, n_x)), origin="lower", cmap="viridis", norm=PowerNorm(0.6, 0, 1),
                      extent=(20, 110, -half_y, half_y), aspect="auto", interpolation="bilinear")
    half, gap = p["slit_separation"] / 2, p["slit_cells"] * p["dx"] / 2
    for low, high in ((-half_y, -half - gap), (-half + gap, half - gap), (half + gap, half_y)):
        ax.fill_between([p["wall_left"], p["wall_left"] + 1.2], low, high, color="#8c959f",
                        linewidth=0)
    ax.axvline(p["screen_x"], color="white", linewidth=0.8, linestyle=(0, (2, 3)), alpha=0.8)
    ax.text(p["wall_left"] - 1, half_y - 2, "wall", color="white", fontsize=8.5, ha="right",
            va="top", rotation=90)
    ax.text(p["screen_x"] - 1, half_y - 2, "screen", color="white", fontsize=8.5, ha="right",
            va="top", rotation=90)
    ax.set_xlabel("position x")
    ax.set_ylabel("position y")
    for spine in ax.spines.values():
        spine.set_visible(False)

    side.set_title("on the screen", fontsize=9, color=MUTED, loc="left")
    ref_line, = side.plot(y * 0, y, color=TEAL, linewidth=1.2, linestyle=(0, (4, 2)))
    line, = side.plot(y * 0, y, color=PURPLE, linewidth=1.6)
    fill = [side.fill_betweenx(y, y * 0, color=PURPLE, alpha=0.12, linewidth=0)]
    side.set_ylim(-half_y, half_y)
    side.set_xlim(0, 1.05)
    side.set_xticks([])
    side.tick_params(labelleft=False, length=0)
    side.spines["bottom"].set_visible(False)

    bar = fig.colorbar(image, cax=colour_ax, ticks=[0, 0.1, 0.25, 0.5, 0.75, 1])
    bar.set_label("probability density / peak", color=MUTED)
    bar.outline.set_visible(False)

    def draw(name, i):
        if name not in frames:
            frames[name] = np.load(f"{FRAMES}/2d_{name}.npz")["frames"]
        shown = np.clip(np.nan_to_num(frames[name][i], posinf=1e30) / peak[i], 0, 1)
        image.set_data(shown.T)
        # the screen curve is relative to the reference's largest value on the screen now
        scale = max(frames["float64"][i, column].max(), 1e-3 * peak[i])
        ref_line.set_xdata(frames["float64"][i, column] / scale)
        curve = np.clip(np.nan_to_num(frames[name][i, column], posinf=1e30) / scale, 0, 1.05)
        line.set_xdata(curve)
        fill[0].remove()
        fill[0] = side.fill_betweenx(y, curve, color=PURPLE, alpha=0.12, linewidth=0)

    return animate(fig, "Double slit", "2d", FORMATS_2D, passed, times, draw)


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "1d"
    if which in ("1d-3d", "2d-3d"):
        from scripts import viewer3d
        return viewer3d.main(which[:2])
    views = {"1d": view_1d, "2d": view_2d}
    if which not in views:
        sys.exit("Use:  python -m scripts.viewer 1d | 2d | 1d-3d | 2d-3d")
    keep = views[which]()
    plt.show()


if __name__ == "__main__":
    main()
