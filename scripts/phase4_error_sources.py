"""Phase 4: separates the two error sources of the fixed-point multiplier.

Each run is the float64 1D tunneling simulation with exactly one error added:

  phase            the phase factor rounded to F fraction bits
  phase_magnitude  exact angle, magnitude of the rounded factor
  phase_angle      angle of the rounded factor, magnitude exactly 1
  data_in          psi rounded to the F-bit grid as it enters the multiplier
  data_out         the product rounded to the F-bit grid
  data             both

It also records how far the norm has drifted by step 2000 and by the end
for some real fixed-point runs.

Run from the repo root:  python -m scripts.phase4_error_sources   (about 3 minutes)
Writes results/phase4_error_sources.csv and results/phase4_norm_by_step.csv.
"""
import csv

import numpy as np

from qsim import metrics, sweeps
from qsim.experiments import run_tunneling, setup_tunneling

FRAC_BITS = (16, 18, 20, 22, 24)


def round_complex(z, scale):
    return (np.rint(z.real * scale) + 1j * np.rint(z.imag * scale)) / scale


def one_error(kind, frac_bits, scales):
    def cmul(psi, phase, site=None):
        if kind.startswith("phase"):
            rounded = round_complex(phase, 2.0**frac_bits)
            if kind == "phase_magnitude":
                rounded = phase * np.abs(rounded)       # |phase| is 1
            elif kind == "phase_angle":
                rounded = rounded / np.abs(rounded)
            return psi * rounded
        grid = scales[site] * 2.0**frac_bits
        if kind in ("data_in", "data"):
            psi = round_complex(psi, grid)
        product = psi * phase
        return round_complex(product, grid) if kind in ("data_out", "data") else product
    return cmul


def norm_by_step(cfg, scales):
    box, v, edges, psi, solver, n_steps = setup_tunneling(cmul=sweeps.make_multiplier(cfg, scales))
    drift = []
    for step in range(n_steps + 1):
        drift.append(abs(metrics.norm(box, psi) - 1))
        if step < n_steps:
            psi = solver.step(psi)
    return max(drift[:2001]), max(drift)


def write(path, rows):
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print("wrote", path)


def main():
    _, reference = sweeps.run_1d(sweeps.FLOAT64, None, {})
    scales = reference["multiplier_scales"]
    rows = []
    for frac_bits in FRAC_BITS:
        for kind in ("phase", "phase_magnitude", "phase_angle", "data_in", "data_out", "data"):
            run = run_tunneling(cmul=one_error(kind, frac_bits, scales))
            change = abs(run["transmission"] - reference["transmission"]) / reference["transmission"]
            rows.append(dict(error=kind, frac_bits=frac_bits, word_bits=frac_bits + 2,
                             norm_drift=run["norm_drift"], transmission_change=change))
            print("F={frac_bits} {error:16s} norm={norm_drift:.3g} T={transmission_change:.3g}"
                  .format(**rows[-1]), flush=True)
    write("results/phase4_error_sources.csv", rows)

    rows = []
    for cfg in (sweeps.fixed(frac_bits=20), sweeps.fixed(frac_bits=22),
                sweeps.fixed(frac_bits=20, phase_frac_bits=sweeps.WIDE_PHASE)):
        early, whole = norm_by_step(cfg, scales)
        rows.append(dict(name=sweeps.config_name(cfg), norm_drift_by_step_2000=early,
                         norm_drift_whole_run=whole))
        print(rows[-1], flush=True)
    write("results/phase4_norm_by_step.csv", rows)


if __name__ == "__main__":
    main()
