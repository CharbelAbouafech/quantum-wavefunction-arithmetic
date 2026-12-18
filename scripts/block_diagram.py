"""Block diagram of the hardware in hw/rtl, for the paper.

Run from the repo root:  python -m scripts.block_diagram
Writes results/hw_block_diagram.png.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch

LINE, FILL, MULT, TEXT = "#30363d", "#f3f4f6", "#dbe9f6", "#1f2328"


def box(ax, x, y, w, h, text, fill=FILL, size=9):
    """A box centred at (x, y)."""
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.08",
                                facecolor=fill, edgecolor=LINE, linewidth=1))
    ax.text(x, y, text, ha="center", va="center", fontsize=size, color=TEXT)


def op(ax, x, y, symbol):
    ax.add_patch(Circle((x, y), 0.22, facecolor="white", edgecolor=LINE, linewidth=1, zorder=3))
    ax.text(x, y, symbol, ha="center", va="center", fontsize=11, color=TEXT, zorder=4)


def wire(ax, *points, label=None, label_at=0.5, dy=0.12):
    """A wire through the points, ending in an arrowhead."""
    xs, ys = zip(*points)
    ax.plot(xs[:-1], ys[:-1], color=LINE, linewidth=1, solid_capstyle="round")
    ax.annotate("", xy=points[-1], xytext=points[-2],
                arrowprops=dict(arrowstyle="-|>", color=LINE, linewidth=1, shrinkA=0, shrinkB=0))
    if label:
        (x0, y0), (x1, y1) = points[0], points[1]
        ax.text(x0 + (x1 - x0) * label_at, y0 + (y1 - y0) * label_at + dy, label, ha="center",
                fontsize=8, color=TEXT)


def frame(ax, title, xlim, ylim):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, loc="left", fontsize=10, color=TEXT)


def outputs(ax, x, re_y, im_y):
    """Round/saturate blocks and the two outputs, fed from (x, re_y) and (x, im_y)."""
    for y, name in ((re_y, "Re"), (im_y, "Im")):
        wire(ax, (x + 0.22, y), (x + 0.9, y))
        box(ax, x + 1.8, y, 1.8, 0.66, "round +\noverflow", size=7.5)
        wire(ax, (x + 2.7, y), (x + 3.4, y))
        ax.text(x + 3.5, y, name, va="center", fontsize=9, color=TEXT)


def four_multiplier(ax):
    frame(ax, "(a) Four-multiplier form:  (a + ib)(c + id)", (-0.3, 10.2), (-0.5, 4.5))
    rows = [(3.9, "a × c"), (2.9, "b × d"), (1.3, "a × d"), (0.3, "b × c")]
    for y, text in rows:
        left, right = text.split(" × ")
        ax.text(0.2, y + 0.13, left, ha="right", va="center", fontsize=9)
        ax.text(0.2, y - 0.13, right, ha="right", va="center", fontsize=9)
        wire(ax, (0.3, y + 0.13), (1.2, y + 0.13))
        wire(ax, (0.3, y - 0.13), (1.2, y - 0.13))
        box(ax, 2.45, y, 2.5, 0.66, "Booth-Wallace\nmultiplier", fill=MULT, size=7.5)
    for (top, bottom), symbol in (((3.9, 2.9), "−"), ((1.3, 0.3), "+")):
        mid = (top + bottom) / 2
        wire(ax, (3.7, top), (4.8, top), (4.8, mid + 0.22))
        wire(ax, (3.7, bottom), (4.8, bottom), (4.8, mid - 0.22))
        op(ax, 4.8, mid, symbol)
    outputs(ax, 4.8, 3.4, 0.8)
    ax.text(-0.25, -0.4, "a, b: wavefunction (W bits).  c, d: phase factor (Wc bits).  Re, Im: W bits.",
            fontsize=8, color=TEXT)


def three_multiplier(ax):
    frame(ax, "(b) Three-multiplier form", (-0.3, 11.2), (-0.5, 4.5))
    rows = [(3.8, "a", "b", "+", "c", "k1"), (2.1, "d", "c", "−", "a", "k2"),
            (0.4, "c", "d", "+", "b", "k3")]
    for y, first, second, symbol, other, name in rows:
        ax.text(0.2, y + 0.35, first, ha="right", va="center", fontsize=9)
        ax.text(0.2, y + 0.05, second, ha="right", va="center", fontsize=9)
        wire(ax, (0.3, y + 0.35), (1.0, y + 0.35), (1.0, y + 0.42))
        wire(ax, (0.3, y + 0.05), (1.0, y + 0.05), (1.0, y - 0.02))
        op(ax, 1.0, y + 0.2, symbol)
        wire(ax, (1.22, y + 0.2), (2.3, y + 0.2))
        ax.text(0.2, y - 0.3, other, ha="right", va="center", fontsize=9)
        wire(ax, (0.3, y - 0.3), (2.3, y - 0.3))
        box(ax, 3.55, y - 0.05, 2.5, 0.75, "Booth-Wallace\nmultiplier", fill=MULT, size=7.5)
        ax.text(4.95, y + 0.1, name, fontsize=9, color=TEXT)
    # Re = k1 - k3, Im = k1 + k2
    wire(ax, (4.8, 3.75), (6.9, 3.75), (6.9, 3.42))
    wire(ax, (4.8, 0.35), (6.1, 0.35), (6.1, 3.2), (6.68, 3.2))
    op(ax, 6.9, 3.2, "−")
    wire(ax, (5.6, 3.75), (5.6, 1.15), (6.9, 1.15), (6.9, 1.28))
    wire(ax, (4.8, 2.05), (5.3, 2.05), (5.3, 1.5), (6.68, 1.5))
    op(ax, 6.9, 1.5, "+")
    ax.plot([5.6], [3.75], marker="o", markersize=3, color=LINE)
    outputs(ax, 6.9, 3.2, 1.5)
    ax.text(-0.25, -0.4, "Re = k1 − k3,  Im = k1 + k2.  One multiplier fewer, three extra "
            "adders, operands one bit wider.", fontsize=8, color=TEXT)


def inside(ax):
    frame(ax, "(c) Inside one Booth-Wallace multiplier, and the output stage", (-0.9, 17.5),
          (-2.0, 1.7))
    ax.text(0.0, 1.0, "phase\noperand", ha="center", va="center", fontsize=8)
    ax.text(0.0, -0.1, "wavefunction\noperand", ha="center", va="center", fontsize=8)
    stages = [(2.4, 1.0, 2.2, "radix-4 Booth\nrecoder"),
              (5.7, 0.45, 2.8, "partial products\nWc/2 rows + 1\ncorrection row"),
              (9.4, 0.45, 3.0, "Wallace tree\n3:2 counter layers\ndown to 2 rows"),
              (13.0, 0.45, 2.6, "carry-lookahead\nadder\n(4-bit blocks)")]
    for x, y, w, text in stages:
        box(ax, x, y, w, 1.0 if y == 0.45 else 0.7, text, fill=MULT, size=8)
    wire(ax, (0.7, 1.0), (1.3, 1.0))
    wire(ax, (3.5, 1.0), (3.9, 1.0), (3.9, 0.7), (4.3, 0.7))
    wire(ax, (0.9, -0.1), (3.9, -0.1), (3.9, 0.2), (4.3, 0.2))
    wire(ax, (7.1, 0.45), (7.9, 0.45))
    wire(ax, (10.9, 0.45), (11.7, 0.45))
    wire(ax, (14.3, 0.45), (15.1, 0.45))
    ax.text(15.25, 0.45, "product\n(W + Wc bits)", va="center", fontsize=8)

    ax.text(0.0, -1.3, "sum of\nproducts", ha="center", va="center", fontsize=8)
    wire(ax, (0.8, -1.3), (1.6, -1.3))
    box(ax, 4.3, -1.3, 5.4, 0.8, "round once: drop Wc − 2 bits\n(truncate / half up / nearest even)",
        size=8)
    wire(ax, (7.0, -1.3), (7.8, -1.3))
    box(ax, 9.9, -1.3, 4.2, 0.8, "overflow: fit to W bits\n(wrap / saturate)", size=8)
    wire(ax, (12.0, -1.3), (12.8, -1.3))
    ax.text(12.95, -1.3, "Re or Im  (W bits)", va="center", fontsize=8)


def main():
    fig = plt.figure(figsize=(12, 7.6))
    grid = fig.add_gridspec(2, 2, height_ratios=(1.45, 1), width_ratios=(1, 1.1), hspace=0.08,
                            wspace=0.04)
    four_multiplier(fig.add_subplot(grid[0, 0]))
    three_multiplier(fig.add_subplot(grid[0, 1]))
    inside(fig.add_subplot(grid[1, :]))
    fig.savefig("results/hw_block_diagram.png", dpi=200, bbox_inches="tight", facecolor="white")
    print("wrote results/hw_block_diagram.png")


if __name__ == "__main__":
    main()
