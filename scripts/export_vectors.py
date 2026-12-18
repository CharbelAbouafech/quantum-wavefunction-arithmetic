"""Writes test vectors for the Verilog testbench from the bit-exact Python model.

Run from the repo root:  python -m scripts.export_vectors
Writes hw/tb/vectors/*.hex and hw/tb/vectors/manifest.csv.

Each line of a .hex file is one hex number packing {a, b, c, d, re, im}:
a, b, re, im are W bits and c, d are WC bits, all two's complement.
The expected re and im do not depend on the design (3 or 4 multipliers).
"""
import csv
import itertools
import os

import numpy as np

from qsim import arithmetic as ar
from qsim.experiments import TUNNELING, run_tunneling, setup_tunneling
from qsim.solver1d import sine_transform

OUT = "hw/tb/vectors"
ROUND_CODE = {"truncate": 0, "half_up": 1, "nearest_even": 2}
SAT_CODE = {"wrap": 0, "saturate": 1}

# (fractional bits of psi, fractional bits of the phase)
FORMATS = [(8, 8), (10, 10), (12, 12), (16, 16), (20, 20), (22, 22), (23, 23), (24, 24),
           (21, 25), (22, 26), (22, 30), (24, 30)]


def corner_words(n_bits):
    low, high = -(1 << (n_bits - 1)), (1 << (n_bits - 1)) - 1
    one = 1 << (n_bits - 2)
    return [low, low + 1, high, high - 1, -one, one, -1, 0, 1, one // 2, -one // 2,
            one // 2 + 1, one + one // 2, -(one + one // 2)]


def random_words(rng, n_bits, n):
    return rng.integers(-(1 << (n_bits - 1)), 1 << (n_bits - 1), n, dtype=np.int64)


def simulation_inputs(frac_bits, phase_frac_bits, psi, scales, solver, rng, n):
    """Real (psi, phase) pairs from the tunneling run, at both multiply sites."""
    parts = []
    for values, phase, site in ((psi, solver.half_potential_phase, "potential"),
                                (sine_transform(psi), solver.kinetic_phase, "kinetic")):
        # the largest values, so the words are not almost all zero
        pick = np.argsort(np.abs(values))[-4 * n:]
        pick = rng.choice(pick, n, replace=False)
        scaled = values[pick] * scales[site]
        parts.append(np.column_stack([
            ar.to_fixed(scaled.real, frac_bits, "saturate"),
            ar.to_fixed(scaled.imag, frac_bits, "saturate"),
            ar.to_fixed(phase[pick].real, phase_frac_bits, "saturate"),
            ar.to_fixed(phase[pick].imag, phase_frac_bits, "saturate")]))
    return np.concatenate(parts)


def build_inputs(frac_bits, phase_frac_bits, sim, rng):
    w, wc = frac_bits + 2, phase_frac_bits + 2
    # every corner value of each input paired with corners of the others
    corners = np.array([combo for combo in itertools.product(
        corner_words(w)[:6], corner_words(w)[:6], corner_words(wc)[:6], corner_words(wc)[:6])],
        dtype=np.int64)
    mixed = np.column_stack([rng.choice(corner_words(w), 400), rng.choice(corner_words(w), 400),
                             rng.choice(corner_words(wc), 400), rng.choice(corner_words(wc), 400)])
    randoms = np.column_stack([random_words(rng, w, 1500), random_words(rng, w, 1500),
                               random_words(rng, wc, 1500), random_words(rng, wc, 1500)])
    real = simulation_inputs(frac_bits, phase_frac_bits, *sim, rng, 300)
    return np.concatenate([corners, mixed, randoms, real])


def pack(fields_and_widths):
    word = 0
    for value, width in fields_and_widths:
        word = (word << width) | (int(value) & ((1 << width) - 1))
    return word


def write_hex(path, inputs, re, im, w, wc):
    digits = (4 * w + 2 * wc + 3) // 4
    with open(path, "w", newline="\n") as f:
        for (a, b, c, d), r, i in zip(inputs, re, im):
            f.write(f"{pack([(a, w), (b, w), (c, wc), (d, wc), (r, w), (i, w)]):0{digits}x}\n")


def main():
    os.makedirs(OUT, exist_ok=True)
    recorder = ar.PeakRecorder()
    run = run_tunneling(cmul=recorder, snapshot_times=(20.0,))     # packet at the barrier
    _, _, _, _, solver, _ = setup_tunneling()
    sim = (run["snapshots"][20.0], recorder.scales(), solver)

    manifest = []
    for frac_bits, phase_frac_bits in FORMATS:
        w, wc = frac_bits + 2, phase_frac_bits + 2
        rng = np.random.default_rng([621, frac_bits, phase_frac_bits])   # same file every time
        inputs = build_inputs(frac_bits, phase_frac_bits, sim, rng)
        a, b, c, d = inputs.T
        for rounding, overflow in itertools.product(ROUND_CODE, SAT_CODE):
            re, im = ar.fixed_complex_multiply(a, b, c, d, frac_bits, rounding, overflow,
                                               "4mult", phase_frac_bits)
            re3, im3 = ar.fixed_complex_multiply(a, b, c, d, frac_bits, rounding, overflow,
                                                 "3mult", phase_frac_bits)
            assert np.array_equal(re, re3) and np.array_equal(im, im3)
            name = f"vec_W{w}_WC{wc}_{rounding}_{overflow}.hex"
            write_hex(f"{OUT}/{name}", inputs, re, im, w, wc)
            manifest.append(dict(file=name, W=w, WC=wc, ROUND=ROUND_CODE[rounding],
                                 SAT=SAT_CODE[overflow], vectors=len(inputs), expect="PASS"))

    # Self-test: one expected bit is flipped on purpose, so the testbench must FAIL.
    w = wc = 18
    inputs = build_inputs(16, 16, sim, np.random.default_rng(621))[:500]
    a, b, c, d = inputs.T
    re, im = ar.fixed_complex_multiply(a, b, c, d, 16, "nearest_even", "saturate", "4mult")
    re = re.copy()
    re[123] ^= 1
    write_hex(f"{OUT}/selftest_bad.hex", inputs, re, im, w, wc)
    manifest.append(dict(file="selftest_bad.hex", W=w, WC=wc, ROUND=2, SAT=1,
                         vectors=len(inputs), expect="FAIL"))

    with open(f"{OUT}/manifest.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(manifest[0]))
        writer.writeheader()
        writer.writerows(manifest)
    print(f"wrote {len(manifest)} vector files to {OUT}")


if __name__ == "__main__":
    main()
