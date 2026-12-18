"""Bit-exact models of the complex multiplier hardware.

Fixed point
    A number with F fractional bits is stored as the integer  value * 2^F  in
    a signed word of W = F + 2 bits (sign, one integer bit, F fraction bits),
    so it covers [-2, 2). The multiplier keeps every bit of the products and
    sums, then rounds once (drops F bits) and handles overflow once. The
    Verilog follows the same order, so the two can be compared bit for bit.

Floating point
    float16, bfloat16 and float32. Every multiply, add and subtract rounds
    to the format (round to nearest even), as real hardware would.

Complex multiply (a + jb)(c + jd), two designs
    4mult:  Re = ac - bd,           Im = ad + bc
    3mult:  k1 = c(a + b), k2 = a(d - c), k3 = b(c + d)
            Re = k1 - k3,           Im = k1 + k2
"""
import numpy as np

ROUNDING_MODES = ("truncate", "half_up", "nearest_even")
OVERFLOW_MODES = ("wrap", "saturate")
DESIGNS = ("4mult", "3mult")


# ---------------------------------------------------------------- fixed point

def word_bits(frac_bits):
    return frac_bits + 2


def fit_word(q, n_bits, overflow):
    """Forces integers into a signed n_bits word.

    wrap:     keep only the low n_bits (two's complement), which can flip the sign
    saturate: clamp to the largest or smallest value
    """
    low, high = -(1 << (n_bits - 1)), (1 << (n_bits - 1)) - 1
    if overflow == "saturate":
        return np.clip(q, low, high)
    if overflow == "wrap":
        return ((q - low) & ((1 << n_bits) - 1)) + low
    raise ValueError(overflow)


def round_shift(v, frac_bits, rounding):
    """Drops the low frac_bits bits of integers v, i.e. computes v / 2^F rounded.

    truncate:      drop the bits (always rounds toward minus infinity)
    half_up:       add half an LSB, then drop the bits
    nearest_even:  round to nearest; an exact tie goes to the even result
    """
    if rounding == "truncate":
        return v >> frac_bits
    half = 1 << (frac_bits - 1)
    if rounding == "half_up":
        return (v + half) >> frac_bits
    if rounding == "nearest_even":
        q = v >> frac_bits
        remainder = v & ((1 << frac_bits) - 1)
        round_up = (remainder > half) | ((remainder == half) & ((q & 1) == 1))
        return q + round_up
    raise ValueError(rounding)


def full_products(a, b, c, d, design):
    """(a + jb)(c + jd) on integers with no bits dropped. Returns (re, im).

    Hardware widths for W-bit inputs: the 3mult pre-adders (a + b, d - c,
    c + d) need W + 1 bits, and the final sums need up to 2W + 2 bits
    (W + WC + 2 when the phase word has WC bits). Everything here is int64,
    so W + WC must not exceed 62.
    """
    a, b, c, d = (np.asarray(v, dtype=np.int64) for v in (a, b, c, d))
    if design == "4mult":
        return a * c - b * d, a * d + b * c
    if design == "3mult":
        k1 = c * (a + b)
        k2 = a * (d - c)
        k3 = b * (c + d)
        return k1 - k3, k1 + k2
    raise ValueError(design)


def fixed_complex_multiply(a, b, c, d, frac_bits, rounding, overflow, design,
                           phase_frac_bits=None):
    """Fixed-point (a + jb)(c + jd). Inputs and outputs are int64 words.

    a, b (the wavefunction) have frac_bits fractional bits, and so does the
    result. c, d (the phase factor) have phase_frac_bits fractional bits,
    which is the number of bits dropped by the rounding. By default both
    operands use the same format.
    """
    drop = frac_bits if phase_frac_bits is None else phase_frac_bits
    if word_bits(frac_bits) + word_bits(drop) > 62:
        raise ValueError("data word + phase word is over 62 bits: the sums would overflow int64")
    re, im = full_products(a, b, c, d, design)
    n_bits = word_bits(frac_bits)
    return (fit_word(round_shift(re, drop, rounding), n_bits, overflow),
            fit_word(round_shift(im, drop, rounding), n_bits, overflow))


def to_fixed(x, frac_bits, overflow):
    """Converts float64 values to fixed-point words (round to nearest even)."""
    q = np.rint(x * (1 << frac_bits)).astype(np.int64)
    return fit_word(q, word_bits(frac_bits), overflow)


class FixedPointMultiplier:
    """Complex multiply for the solvers, done in fixed point.

    scales: {"potential": s1, "kinetic": s2}. The wavefunction is multiplied
    by this power of two before it enters the multiplier and divided by it
    afterwards, so its largest value uses the top of the word.

    Inputs (wavefunction and phase) are always converted with round to
    nearest even; `rounding` applies only to the product. overflow_count
    counts wavefunction inputs and results that did not fit the word.
    """

    def __init__(self, frac_bits, rounding="nearest_even", overflow="saturate",
                 design="4mult", scales=None, phase_frac_bits=None):
        self.frac_bits = frac_bits
        # The phase factor may be stored with more bits than the wavefunction.
        self.phase_frac_bits = frac_bits if phase_frac_bits is None else phase_frac_bits
        self.rounding = rounding
        self.overflow = overflow
        self.design = design
        self.scales = scales or {}
        self.largest_input = 0.0   # largest scaled |real or imaginary part| seen
        self.overflow_count = 0    # values that did not fit the word

    def _count_overflow(self, *unfitted):
        n_bits = word_bits(self.frac_bits)
        low, high = -(1 << (n_bits - 1)), (1 << (n_bits - 1)) - 1
        for q in unfitted:
            self.overflow_count += int(np.count_nonzero((q < low) | (q > high)))

    def __call__(self, psi, phase, site=None):
        f = self.frac_bits
        scale = self.scales.get(site, 1.0)
        one = 1 << f
        a_raw = np.rint(psi.real * (scale * one)).astype(np.int64)
        b_raw = np.rint(psi.imag * (scale * one)).astype(np.int64)
        self.largest_input = max(self.largest_input,
                                 float(max(np.abs(a_raw).max(), np.abs(b_raw).max())) / one)
        self._count_overflow(a_raw, b_raw)
        n_bits = word_bits(f)
        a = fit_word(a_raw, n_bits, self.overflow)
        b = fit_word(b_raw, n_bits, self.overflow)
        fc = self.phase_frac_bits
        c = to_fixed(phase.real, fc, self.overflow)
        d = to_fixed(phase.imag, fc, self.overflow)

        re, im = full_products(a, b, c, d, self.design)
        re = round_shift(re, fc, self.rounding)
        im = round_shift(im, fc, self.rounding)
        self._count_overflow(re, im)
        out = np.empty(psi.shape, dtype=np.complex128)
        out.real = fit_word(re, n_bits, self.overflow) / (scale * one)
        out.imag = fit_word(im, n_bits, self.overflow) / (scale * one)
        return out


# ------------------------------------------------------------- floating point

def round_to_format(x, precision, min_ulp_exponent):
    """Rounds float64 values to a format with `precision` significand bits.

    Round to nearest even. min_ulp_exponent is the exponent of the smallest
    positive (subnormal) number of the format, so tiny values lose precision
    exactly as they do in the real format.
    """
    _, exponent = np.frexp(x)                     # |x| = m * 2^exponent, m in [0.5, 1)
    ulp_exponent = np.maximum(exponent - precision, min_ulp_exponent)
    return np.ldexp(np.rint(np.ldexp(x, -ulp_exponent)), ulp_exponent)


def _float16_round(x):
    # Operands are float16 values held in float64, where each product and sum
    # is exact (or far from a rounding boundary), so this is a single rounding.
    return x.astype(np.float16).astype(np.float64)


def _float32_round(x):
    return x.astype(np.float32, copy=False)       # float32 ops are already rounded


def _bfloat16_round(x):
    """Rounds float32 values to 8 significand bits, ties to even.

    bfloat16 is the top 16 bits of a float32, so this rounds away the low 16
    bits of the bit pattern.
    """
    bits = np.ascontiguousarray(x, dtype=np.float32).view(np.uint32)
    lsb = (bits >> np.uint32(16)) & np.uint32(1)
    bits = (bits + np.uint32(0x7FFF) + lsb) & np.uint32(0xFFFF0000)
    return bits.view(np.float32)


# name: (convert a float64 input, round after each operation)
FLOAT_FORMATS = {
    "float16": (_float16_round, _float16_round),
    "bfloat16": (lambda x: round_to_format(x, 8, -133).astype(np.float32), _bfloat16_round),
    "float32": (lambda x: x.astype(np.float32), _float32_round),
}


def float_complex_multiply(a, b, c, d, rnd, design):
    """(a + jb)(c + jd) where every operation is rounded by rnd."""
    if design == "4mult":
        return rnd(rnd(a * c) - rnd(b * d)), rnd(rnd(a * d) + rnd(b * c))
    if design == "3mult":
        k1 = rnd(c * rnd(a + b))
        k2 = rnd(a * rnd(d - c))
        k3 = rnd(b * rnd(c + d))
        return rnd(k1 - k3), rnd(k1 + k2)
    raise ValueError(design)


class FloatMultiplier:
    """Complex multiply for the solvers, done in a low-precision float format."""

    def __init__(self, fmt, design="4mult"):
        self.fmt = fmt
        self.design = design
        self.convert, self.rnd = FLOAT_FORMATS[fmt]

    def __call__(self, psi, phase, site=None):
        re, im = float_complex_multiply(
            self.convert(psi.real), self.convert(psi.imag),
            self.convert(phase.real), self.convert(phase.imag), self.rnd, self.design)
        out = np.empty(psi.shape, dtype=np.complex128)
        out.real, out.imag = re, im
        return out


# ------------------------------------------------------------------- scaling

class PeakRecorder:
    """float64 multiply that records the largest input magnitude at each site."""

    def __init__(self):
        self.peaks = {}

    def __call__(self, psi, phase, site=None):
        self.peaks[site] = max(self.peaks.get(site, 0.0), float(np.abs(psi).max()))
        return psi * phase

    def scales(self):
        """Power-of-two scale per site that puts the peak in [0.5, 1)."""
        if min(self.peaks.values()) <= 0:
            raise ValueError("a site saw only zeros, so it has no scale")
        return {site: 2.0 ** -(np.floor(np.log2(peak)) + 1)
                for site, peak in self.peaks.items()}
