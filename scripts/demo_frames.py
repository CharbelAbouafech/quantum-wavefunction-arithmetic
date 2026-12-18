"""Saves demo frames for the headline design (23-bit word, 27-bit phase word).

The sweeps only kept frames for some configurations. This adds the robust
design found in Phase 4, for both experiments, in the same file format.

Run from the repo root:  python -m scripts.demo_frames   (about 5 minutes)
"""
import numpy as np

from qsim import sweeps
from qsim.experiments import TUNNELING
from qsim.experiments2d import DOUBLE_SLIT
from scripts.phase4_sweeps import FRAME_DIR, reduce_density

DESIGN = sweeps.fixed(frac_bits=21, phase_frac_bits=25)


def main():
    name = sweeps.config_name(DESIGN)

    times = tuple(np.arange(0, TUNNELING["t_end"] + 0.25, 0.5))
    _, reference = sweeps.run_1d(sweeps.FLOAT64, None, {})
    row, run = sweeps.run_1d(DESIGN, reference, reference["multiplier_scales"],
                             snapshot_times=times)
    frames = np.array([run["snapshots"][t][::4] for t in times], dtype=np.complex64)
    np.savez_compressed(f"{FRAME_DIR}/1d_{name}.npz", frames=frames,
                        x=run["box"].x[::4], times=np.array(times))
    print("1D", name, "norm drift", row["norm_drift"], "pass", row["pass"], flush=True)

    times = tuple(np.arange(0, DOUBLE_SLIT["t_end"] + 0.25, 0.5))
    _, reference = sweeps.run_2d(sweeps.FLOAT64, None, {})
    row, run = sweeps.run_2d(DESIGN, reference, reference["multiplier_scales"],
                             snapshot_times=times, snapshot_reduce=reduce_density)
    np.savez_compressed(f"{FRAME_DIR}/2d_{name}.npz", times=np.array(times),
                        frames=np.array([run["snapshots"][t] for t in times]))
    print("2D", name, "norm drift", row["norm_drift"], "pass", row["pass"], flush=True)


if __name__ == "__main__":
    main()
