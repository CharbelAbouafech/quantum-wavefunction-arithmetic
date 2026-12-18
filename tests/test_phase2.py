"""Phase 2: the float64 2D double slit must agree with theory.

These run three full 2D simulations (about 1.5 minutes).
Skip them with:  pytest -m "not slow"
"""
import numpy as np
import pytest

from qsim import metrics, theory
from qsim.experiments2d import DOUBLE_SLIT, run_double_slit

pytestmark = pytest.mark.slow
P = DOUBLE_SLIT


@pytest.fixture(scope="module")
def runs():
    return {slits: run_double_slit(slits) for slits in ("both", "one", "none")}


def test_norm_stays_one(runs):
    assert max(run["norm_drift"] for run in runs.values()) < 1e-10


def test_fringe_spacing(runs):
    both = runs["both"]
    exact = theory.fringe_position(1, 2 * np.pi / P["k0"], both["screen_distance"],
                                   P["slit_separation"])
    y = both["grid"].y
    raw = metrics.fringe_measurements(y, both["pattern"], P["fringe_window"])["spacing"]
    assert abs(raw - exact) / exact < 0.05
    corrected, _ = metrics.envelope_corrected_spacing(y, both["pattern"],
                                                      runs["one"]["pattern"], P["fringe_window"])
    assert abs(corrected - exact) / exact < 0.05


def test_closed_wall_does_not_leak(runs):
    assert runs["none"]["peak_crossed"] < 1e-8


def test_one_slit_has_no_fringes(runs):
    y = runs["one"]["grid"].y
    inside = np.abs(y) <= P["fringe_window"]
    peaks, _ = metrics.find_maxima(y[inside], runs["one"]["pattern"][inside])
    assert len(peaks) == 1
