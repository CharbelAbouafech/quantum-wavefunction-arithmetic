"""Phase 6: tables and the accuracy-versus-area figure from the Vivado results.

Run from the repo root, after copying hw/out back from the Vivado device:

    python -m scripts.phase6_report

Reads hw/out/synth_results.csv and results/phase4_1d_robustness_summary.csv.
Writes results/phase6_hardware.md, results/phase6_cost.png and
results/phase6_accuracy_vs_luts.png. It only reports numbers Vivado
produced; a design with no accuracy data is left out of the trade-off figure.

For testing, a different input file and output folder can be given:
    python -m scripts.phase6_report <synth csv> <output folder>
"""
import csv
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROUND = {"0": "truncate", "1": "half up", "2": "nearest even"}
SAT = {"0": "wrap", "1": "saturate"}
COLOURS = {"4": "#0072B2", "3": "#D55E00"}
NAMES = {"4": "4 multipliers", "3": "3 multipliers"}


def read(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def table(rows):
    lines = ["| Data × phase (bits) | Multipliers | Rounding | Overflow | LUTs | Registers | "
             "Delay (ns) | Meets 3 ns | Power (W) | Dynamic (W) |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append("| {W}×{WC} | {DESIGN} | {rnd} | {sat} | {luts} | {registers} | {delay_ns} | "
                     "{met} | {total_power_w} | {dynamic_power_w} |".format(
                         rnd=ROUND[r["ROUND"]], sat=SAT[r["SAT"]],
                         met="yes" if float(r["wns_ns"]) >= 0 else "no", **r))
    return "\n".join(lines)


def main():
    source = sys.argv[1] if len(sys.argv) > 1 else "hw/out/synth_results.csv"
    out = sys.argv[2] if len(sys.argv) > 2 else "results"
    if not os.path.exists(source):
        sys.exit(f"{source} not found. Run hw/tcl/synth.tcl in Vivado and copy hw/out back first.")
    rows = read(source)
    if any(int(r["dsps"]) for r in rows):
        print("WARNING: some designs used DSP blocks; the LUT counts are not comparable.")
    main_rows = [r for r in rows if r["ROUND"] == "2" and r["SAT"] == "1"]
    variants = [r for r in rows if r["W"] == "18" and r["WC"] == "18" and r["DESIGN"] == "4"]

    with open(f"{out}/phase6_hardware.md", "w", encoding="utf-8", newline="\n") as f:
        f.write("# Hardware results (from Vivado, " + rows[0]["part"] + ")\n\n"
                "Out-of-context, placed and routed, DSP blocks disabled, clock constraint "
                + rows[0]["clock_ns"] + " ns. Delay = period - worst slack. Power: "
                + rows[0]["power_method"] + ".\n\n## Word sizes (nearest even, saturate)\n\n"
                + table(main_rows) + "\n\n## Rounding and overflow modes at 18×18, 4 multipliers\n\n"
                + table(variants) + "\n")
    print(f"wrote {out}/phase6_hardware.md")

    # Cost against multiplier size
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.4))
    for ax, (column, label) in zip(axes, [("luts", "LUTs"), ("delay_ns", "delay (ns)"),
                                          ("dynamic_power_w", "dynamic power (W)")]):
        for design in ("4", "3"):
            points = sorted((int(r["W"]) * int(r["WC"]), float(r[column]))
                            for r in main_rows if r["DESIGN"] == design)
            ax.plot(*zip(*points), color=COLOURS[design], marker="o", markersize=5,
                    linewidth=1.5, label=NAMES[design])
        ax.set_xlabel("data bits × phase bits")
        ax.set_title(label, fontsize=10, loc="left")
        ax.grid(axis="y", color="0.9", linewidth=0.6)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].legend(frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(f"{out}/phase6_cost.png", dpi=200)
    print(f"wrote {out}/phase6_cost.png")

    # Accuracy (worst of the 8 robustness runs / limit) against LUTs
    accuracy = {(r["word_bits"], r["phase_word_bits"]): r
                for r in read("results/phase4_1d_robustness_summary.csv")
                if r["rounding"] == "nearest_even"}
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    for design in ("4", "3"):
        for r in main_rows:
            acc = accuracy.get((r["W"], r["WC"]))
            if r["DESIGN"] != design or acc is None:
                continue
            x, y = float(r["luts"]), float(acc["worst_fraction_of_limit"])
            robust = acc["passes"] == acc["runs"]
            ax.plot(x, y, marker="o", markersize=7, color=COLOURS[design] if robust else "white",
                    markeredgecolor=COLOURS[design], markeredgewidth=1.5, linestyle="none")
            if design == "4":
                ax.annotate(f"{r['W']}×{r['WC']}", (x, y), textcoords="offset points",
                            xytext=(6, 5), fontsize=8, color="0.25")
    for design in ("4", "3"):
        ax.plot([], [], marker="o", linestyle="none", color=COLOURS[design], label=NAMES[design])
    ax.axhline(1, color="0.35", linewidth=1, linestyle=(0, (4, 3)))
    ax.set_yscale("log")
    ax.set_xlabel("LUTs")
    ax.set_ylabel("worst of 8 runs / limit (1D)")
    ax.set_title("filled: all 8 runs pass;  open: at least one fails", fontsize=9, loc="left",
                 color="0.3")
    ax.grid(axis="y", color="0.9", linewidth=0.6)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(f"{out}/phase6_accuracy_vs_luts.png", dpi=200)
    print(f"wrote {out}/phase6_accuracy_vs_luts.png")


if __name__ == "__main__":
    main()
