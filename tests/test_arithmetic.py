"""Phase 3: the arithmetic models must match exact integer and fraction math."""
import itertools
from fractions import Fraction
import math

import numpy as np
import pytest

from qsim import arithmetic as ar
from qsim.experiments import run_tunneling


# ----------------------------------------------------- exact fixed-point reference

def exact_round(numerator, frac_bits, rounding):
    value = Fraction(numerator, 2**frac_bits)
    if rounding == "truncate":
        return math.floor(value)
    if rounding == "half_up":
        return math.floor(value + Fraction(1, 2))
    return round(value)                      # Python rounds Fraction ties to even


def exact_fit(q, n_bits, overflow):
    low, high = -(2 ** (n_bits - 1)), 2 ** (n_bits - 1) - 1
    if overflow == "saturate":
        return min(max(q, low), high)
    return (q - low) % 2**n_bits + low


def exact_fixed_multiply(a, b, c, d, frac_bits, rounding, overflow):
    n_bits = frac_bits + 2
    return (exact_fit(exact_round(a * c - b * d, frac_bits, rounding), n_bits, overflow),
            exact_fit(exact_round(a * d + b * c, frac_bits, rounding), n_bits, overflow))


def corner_and_random_words(frac_bits, n_random, rng):
    n_bits = frac_bits + 2
    low, high = -(2 ** (n_bits - 1)), 2 ** (n_bits - 1) - 1
    one = 2**frac_bits
    corners = [low, low + 1, high, high - 1, -one, one, -1, 0, 1, one // 2, -one // 2,
               one // 2 + 1, 3 * one // 2, -3 * one // 2]
    combos = np.array(list(itertools.product(corners, repeat=4)), dtype=np.int64)
    randoms = rng.integers(low, high + 1, size=(n_random, 4), dtype=np.int64)
    return np.concatenate([combos, randoms])


@pytest.mark.parametrize("frac_bits", [8, 10, 12, 16, 24])
@pytest.mark.parametrize("rounding", ar.ROUNDING_MODES)
@pytest.mark.parametrize("overflow", ar.OVERFLOW_MODES)
def test_fixed_multiply_matches_exact_math(frac_bits, rounding, overflow):
    rng = np.random.default_rng(frac_bits)
    words = corner_and_random_words(frac_bits, 3000, rng)
    a, b, c, d = words.T
    for design in ar.DESIGNS:
        re, im = ar.fixed_complex_multiply(a, b, c, d, frac_bits, rounding, overflow, design)
        for i in range(0, len(words), 7):    # every 7th case keeps the test fast
            expected = exact_fixed_multiply(*(int(v) for v in words[i]), frac_bits,
                                            rounding, overflow)
            assert (int(re[i]), int(im[i])) == expected


@pytest.mark.parametrize("rounding", ar.ROUNDING_MODES)
@pytest.mark.parametrize("overflow", ar.OVERFLOW_MODES)
def test_fixed_multiply_every_input_at_4_bits(rounding, overflow):
    frac_bits = 2                             # 4-bit words: 16^4 = 65536 cases
    values = np.arange(-8, 8, dtype=np.int64)
    a, b, c, d = (g.ravel() for g in np.meshgrid(values, values, values, values))
    for design in ar.DESIGNS:
        re, im = ar.fixed_complex_multiply(a, b, c, d, frac_bits, rounding, overflow, design)
        for i in range(len(a)):
            assert (int(re[i]), int(im[i])) == exact_fixed_multiply(
                int(a[i]), int(b[i]), int(c[i]), int(d[i]), frac_bits, rounding, overflow)


def test_exact_ties_round_as_documented():
    # 2.5, 3.5, -2.5 and -3.5 with one fractional bit dropped
    v = np.array([5, 7, -5, -7], dtype=np.int64)
    assert list(ar.round_shift(v, 1, "truncate")) == [2, 3, -3, -4]
    assert list(ar.round_shift(v, 1, "half_up")) == [3, 4, -2, -3]
    assert list(ar.round_shift(v, 1, "nearest_even")) == [2, 4, -2, -4]


def test_overflow_modes():
    q = np.array([7, 8, 9, -8, -9, 23], dtype=np.int64)       # 4-bit word holds -8..7
    assert list(ar.fit_word(q, 4, "saturate")) == [7, 7, 7, -8, -8, 7]
    assert list(ar.fit_word(q, 4, "wrap")) == [7, -8, -7, -8, 7, 7]


@pytest.mark.parametrize("frac_bits", [8, 10, 12, 16, 24])
def test_3mult_and_4mult_give_identical_bits(frac_bits):
    rng = np.random.default_rng(100 + frac_bits)
    a, b, c, d = corner_and_random_words(frac_bits, 200000, rng).T
    for rounding in ar.ROUNDING_MODES:
        for overflow in ar.OVERFLOW_MODES:
            four = ar.fixed_complex_multiply(a, b, c, d, frac_bits, rounding, overflow, "4mult")
            three = ar.fixed_complex_multiply(a, b, c, d, frac_bits, rounding, overflow, "3mult")
            assert np.array_equal(four[0], three[0]) and np.array_equal(four[1], three[1])


def test_widest_intermediate_fits_int64():
    # Worst case for the 3-multiply design at the widest word (26 bits).
    low = -(2**25)
    a = np.array([low], dtype=np.int64)
    re, im = ar.full_products(a, a, a, a, "3mult")
    assert int(re[0]) == 0 and int(im[0]) == 2 * low * low
    k1 = int(low) * (2 * int(low))
    assert abs(k1) < 2**62


def test_words_too_wide_for_int64_are_refused():
    low = np.array([-(2**31)], dtype=np.int64)          # two 32-bit words: 64 bits
    with pytest.raises(ValueError):
        ar.fixed_complex_multiply(low, low, low, low, 30, "nearest_even", "wrap", "4mult")
    # a 30-bit data word with a 32-bit phase word (62 bits) is the widest allowed
    a = np.array([-(2**29)], dtype=np.int64)
    re, im = ar.fixed_complex_multiply(a, a, low, low, 28, "truncate", "saturate", "4mult", 30)
    # exact value: re = 0, im = 2 * 2**60 / 2**30 = 2**31, which saturates to the largest word
    assert int(re[0]) == 0 and int(im[0]) == 2**29 - 1


def test_to_fixed_rounds_ties_to_even():
    x = np.array([0.5, 1.5, 2.5, -0.5, -1.5]) / 2**8
    assert list(ar.to_fixed(x, 8, "saturate")) == [0, 2, 2, 0, -2]


@pytest.mark.parametrize("frac_bits, phase_frac_bits", [(8, 30), (16, 24), (24, 30)])
def test_wider_phase_matches_exact_math(frac_bits, phase_frac_bits):
    rng = np.random.default_rng(5)
    n_bits, phase_bits = frac_bits + 2, phase_frac_bits + 2
    ab = rng.integers(-(2 ** (n_bits - 1)), 2 ** (n_bits - 1), size=(600, 2), dtype=np.int64)
    cd = rng.integers(-(2 ** (phase_bits - 1)), 2 ** (phase_bits - 1), size=(600, 2),
                      dtype=np.int64)
    ab[0], cd[0] = -(2 ** (n_bits - 1)), -(2 ** (phase_bits - 1))     # most negative words
    for rounding in ar.ROUNDING_MODES:
        for overflow in ar.OVERFLOW_MODES:
            for design in ar.DESIGNS:
                re, im = ar.fixed_complex_multiply(ab[:, 0], ab[:, 1], cd[:, 0], cd[:, 1],
                                                   frac_bits, rounding, overflow, design,
                                                   phase_frac_bits)
                for i in range(len(ab)):
                    a, b, c, d = int(ab[i, 0]), int(ab[i, 1]), int(cd[i, 0]), int(cd[i, 1])
                    expected = (
                        exact_fit(exact_round(a * c - b * d, phase_frac_bits, rounding),
                                  n_bits, overflow),
                        exact_fit(exact_round(a * d + b * c, phase_frac_bits, rounding),
                                  n_bits, overflow))
                    assert (int(re[i]), int(im[i])) == expected


def test_int32_inputs_do_not_overflow():
    top = np.array([2**25 - 1], dtype=np.int32)
    for design in ar.DESIGNS:
        re, im = ar.full_products(top, top, top, top, design)
        assert int(re[0]) == 0 and int(im[0]) == 2 * (2**25 - 1) ** 2


@pytest.mark.parametrize("overflow", ar.OVERFLOW_MODES)
@pytest.mark.parametrize("design", ar.DESIGNS)
def test_multiplier_class_matches_the_integer_functions(overflow, design):
    """Bits from the solver-facing class equal to_fixed + fixed_complex_multiply."""
    rng = np.random.default_rng(7)
    psi = rng.uniform(-0.6, 0.6, 5000) + 1j * rng.uniform(-0.6, 0.6, 5000)   # overflows at x4
    phase = np.exp(1j * rng.uniform(0, 2 * np.pi, 5000))
    for frac_bits in (8, 12, 24):
        for rounding in ar.ROUNDING_MODES:
            scale = 4.0
            m = ar.FixedPointMultiplier(frac_bits, rounding, overflow, design, {"site": scale})
            out = m(psi, phase, "site")
            a = ar.to_fixed(psi.real * scale, frac_bits, overflow)
            b = ar.to_fixed(psi.imag * scale, frac_bits, overflow)
            c = ar.to_fixed(phase.real, frac_bits, overflow)
            d = ar.to_fixed(phase.imag, frac_bits, overflow)
            re, im = ar.fixed_complex_multiply(a, b, c, d, frac_bits, rounding, overflow, design)
            assert np.array_equal(out.real * scale * 2**frac_bits, re)
            assert np.array_equal(out.imag * scale * 2**frac_bits, im)
            assert m.overflow_count > 0 and m.largest_input > 2.0


def test_bfloat16_bit_rounding_matches_exact_math():
    rng = np.random.default_rng(11)
    bits = rng.integers(0, 2**32, 20000, dtype=np.uint64).astype(np.uint32)
    x = bits.view(np.float32)
    x = x[np.isfinite(x)]
    rounded = ar._bfloat16_round(x)
    for value, got in zip(x[:4000], rounded[:4000]):
        expected = exact_float_round(Fraction(float(value)), 8, -133)
        if abs(expected) < Fraction(2) ** 128:          # otherwise it overflows to inf
            assert Fraction(float(got)) == expected


# ------------------------------------------------- exact floating-point reference

FORMAT_SPECS = {"float16": (11, -24), "bfloat16": (8, -133), "float32": (24, -149)}


def exact_float_round(value, precision, min_ulp_exponent):
    """Correctly rounded value (as a Fraction) in the given format."""
    value = Fraction(value)
    if value == 0:
        return value
    exponent = 0                              # smallest e with |value| < 2^e
    while abs(value) >= Fraction(2) ** exponent:
        exponent += 1
    while abs(value) < Fraction(2) ** (exponent - 1):
        exponent -= 1
    ulp = Fraction(2) ** max(exponent - precision, min_ulp_exponent)
    return round(value / ulp) * ulp


def exact_float_multiply(a, b, c, d, spec, design):
    r = lambda v: exact_float_round(v, *spec)
    a, b, c, d = r(a), r(b), r(c), r(d)
    if design == "4mult":
        return r(r(a * c) - r(b * d)), r(r(a * d) + r(b * c))
    k1, k2, k3 = r(c * r(a + b)), r(a * r(d - c)), r(b * r(c + d))
    return r(k1 - k3), r(k1 + k2)


def float_test_values(rng, n):
    """Values like the simulation's, plus tiny ones and exact rounding ties."""
    normal = rng.uniform(-1, 1, n)
    tiny = rng.uniform(-1, 1, n) * 10.0 ** rng.uniform(-12, 0, n)
    ties = (rng.integers(-4096, 4096, n) * 2 + 1) / 2.0 ** rng.integers(9, 26, n)
    return np.concatenate([normal, tiny, ties, [0.0, 1.0, -1.0, 0.5]])


@pytest.mark.parametrize("fmt", ["float16", "bfloat16", "float32"])
def test_float_input_conversion_is_correctly_rounded(fmt):
    x = float_test_values(np.random.default_rng(1), 1500)
    converted = ar.FLOAT_FORMATS[fmt][0](x)
    for value, got in zip(x, converted):
        assert Fraction(float(got)) == exact_float_round(float(value), *FORMAT_SPECS[fmt])


@pytest.mark.parametrize("fmt", ["float16", "bfloat16", "float32"])
@pytest.mark.parametrize("design", ar.DESIGNS)
def test_float_multiply_matches_exact_math(fmt, design):
    rng = np.random.default_rng(2)
    psi = float_test_values(rng, 400) + 1j * rng.permutation(float_test_values(rng, 400))
    angle = rng.uniform(0, 2 * np.pi, psi.size)
    phase = np.exp(1j * angle)
    out = ar.FloatMultiplier(fmt, design)(psi, phase)
    for i in range(psi.size):
        expected = exact_float_multiply(float(psi[i].real), float(psi[i].imag),
                                        float(phase[i].real), float(phase[i].imag),
                                        FORMAT_SPECS[fmt], design)
        assert (Fraction(float(out[i].real)), Fraction(float(out[i].imag))) == expected


def test_float16_and_float32_rounding_agree_with_numpy():
    x = float_test_values(np.random.default_rng(3), 5000)
    assert np.array_equal(ar.round_to_format(x, 11, -24), x.astype(np.float16).astype(float))
    assert np.array_equal(ar.round_to_format(x, 24, -149), x.astype(np.float32).astype(float))


# --------------------------------------------------------------- with the solver

def test_float64_block_reproduces_phase1_exactly():
    reference = run_tunneling()
    recorder = ar.PeakRecorder()
    again = run_tunneling(cmul=recorder)
    assert np.array_equal(reference["psi"], again["psi"])
    assert set(recorder.peaks) == {"potential", "kinetic"}
    for site, scale in recorder.scales().items():
        assert 0.5 <= recorder.peaks[site] * scale < 1.0


def test_fixed_point_with_scaling_stays_in_range_and_close():
    recorder = ar.PeakRecorder()
    reference = run_tunneling(cmul=recorder)
    multiplier = ar.FixedPointMultiplier(24, scales=recorder.scales())
    result = run_tunneling(cmul=multiplier)
    assert multiplier.overflow_count == 0
    assert 0.5 <= multiplier.largest_input < 1.0
    # The remaining error at 24 bits comes from storing the phase factors in
    # 24 bits (their magnitude is then not exactly 1), not from the multiplier.
    relative = abs(result["transmission"] - reference["transmission"]) / reference["transmission"]
    assert relative < 1e-3
