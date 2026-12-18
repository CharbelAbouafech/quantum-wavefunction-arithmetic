"""Edge cases of the fringe measurement."""
import numpy as np
import pytest

from qsim import metrics

Y = np.linspace(-20, 20, 4001)


def test_fringes_of_a_clean_pattern():
    result = metrics.fringe_measurements(Y, 1 + 0.5 * np.cos(2 * np.pi * Y / 4), 18)
    assert result["spacing"] == pytest.approx(4.0, abs=1e-6)
    assert result["contrast"] == pytest.approx(0.5, abs=1e-6)


def test_centre_maximum_without_a_left_neighbour_is_refused():
    # a dip at -15 but no maximum left of the centre one inside the window
    pattern = np.where(Y < 0, 1 + np.cos(2 * np.pi * Y / 30), 1 + np.cos(2 * np.pi * Y / 4))
    with pytest.raises(IndexError):
        metrics.fringe_measurements(Y, pattern, 18)


def test_pattern_without_maxima_is_refused():
    with pytest.raises(IndexError):
        metrics.fringe_measurements(Y, np.linspace(1, 2, Y.size), 18)
