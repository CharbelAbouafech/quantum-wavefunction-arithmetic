"""Phase 4: is a pass robust, or luck?

Near the pass threshold the result depends on how the particular phase
values happen to round, so one run cannot settle it. This script runs each
fixed-point configuration on 8 slightly different versions of the 1D
tunneling experiment (time step, packet position, packet speed, grid size).
Each version has its own float64 reference.

Run from the repo root:  python -m scripts.phase4_robustness
Writes results/phase4_1d_robustness.csv (every run) and
results/phase4_1d_robustness_summary.csv (one row per configuration).
"""
import csv

from qsim import sweeps
from qsim.experiments import TUNNELING

VARIANTS = [
    ("baseline", {}),
    ("dt=0.004", dict(dt=0.004)),
    ("dt=0.006", dict(dt=0.006)),
    ("x0=61", dict(x0=61.0)),
    ("k0=1.98", dict(k0=1.98)),
    ("k0=2.02", dict(k0=2.02)),
    ("n_points=1899", dict(n_points=1899)),
    ("n_points=2099", dict(n_points=2099)),
]

FRAC_BITS = (18, 19, 20, 21, 22, 23, 24)
CONFIGS = (
    [sweeps.fixed(frac_bits=f) for f in FRAC_BITS]
    + [sweeps.fixed(frac_bits=f, phase_frac_bits=f + 4) for f in FRAC_BITS]
    + [sweeps.fixed(frac_bits=f, phase_frac_bits=sweeps.WIDE_PHASE) for f in FRAC_BITS]
    + [sweeps.fixed(frac_bits=f, phase_frac_bits=sweeps.WIDE_PHASE, rounding="truncate")
       for f in FRAC_BITS]
    # the other rounding modes at the three sizes that pass all 8 runs
    + [sweeps.fixed(frac_bits=f, phase_frac_bits=p, rounding=r)
       for f, p in ((21, 25), (22, 26), (23, 23)) for r in ("half_up", "truncate")]
)
METRICS = ("norm_drift", "energy_drift", "transmission_change")


def main():
    original = dict(TUNNELING)
    rows = []
    for variant, changes in VARIANTS:
        TUNNELING.clear()
        TUNNELING.update(original, **changes)
        _, reference = sweeps.run_1d(sweeps.FLOAT64, None, {})
        scales = reference["multiplier_scales"]
        for cfg in CONFIGS:
            row, _ = sweeps.run_1d(cfg, reference, scales)
            rows.append({"variant": variant, "name": sweeps.config_name(cfg), **row})
        print(variant, "done", flush=True)
    TUNNELING.clear()
    TUNNELING.update(original)

    with open("results/phase4_1d_robustness.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    summary = []
    for cfg in CONFIGS:
        name = sweeps.config_name(cfg)
        runs = [r for r in rows if r["name"] == name]
        worst = {m: max(r[m] for r in runs) for m in METRICS}
        summary.append({
            "name": name, "frac_bits": cfg["frac_bits"], "word_bits": cfg["frac_bits"] + 2,
            "phase_frac_bits": cfg["phase_frac_bits"],
            "phase_word_bits": cfg["phase_frac_bits"] + 2, "rounding": cfg["rounding"],
            "passes": sum(bool(r["pass"]) for r in runs), "runs": len(runs),
            **{f"worst_{m}": worst[m] for m in METRICS},
            # how far the worst run is from its limit (below 1 means inside the limit)
            "worst_fraction_of_limit": max(worst[m] / sweeps.LIMITS[m] for m in METRICS),
        })
    with open("results/phase4_1d_robustness_summary.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(summary[0]))
        writer.writeheader()
        writer.writerows(summary)
    for s in summary:
        print("{name:48s} passes {passes}/{runs}  worst norm={worst_norm_drift:.2e} "
              "energy={worst_energy_drift:.2e} T={worst_transmission_change:.2e} "
              "worst/limit={worst_fraction_of_limit:.2f}".format(**s))


if __name__ == "__main__":
    main()
