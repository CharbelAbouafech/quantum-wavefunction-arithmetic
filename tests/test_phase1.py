"""Phase 1: the float64 reference must agree with exact theory."""
import pytest

from qsim import theory
from qsim.experiments import (TUNNELING, measured_box_energy, run_tunneling,
                              time_step_errors)


@pytest.fixture(scope="module")
def tunneling():
    return run_tunneling()


def test_norm_stays_one(tunneling):
    assert tunneling["norm_drift"] < 1e-10


@pytest.mark.parametrize("n", [1, 2, 3, 5, 8])
def test_box_energy_levels(n):
    exact = theory.box_energy(n, 10.0)
    assert abs(measured_box_energy(n) - exact) / exact < 1e-3


def test_tunneling_probability(tunneling):
    p = TUNNELING
    width = tunneling["edges"][1] - tunneling["edges"][0]
    exact = theory.packet_transmission(p["k0"], p["sigma"], p["barrier_height"], width)
    assert abs(tunneling["transmission"] - exact) / exact < 0.01


def test_second_order_in_time():
    coarse, fine = time_step_errors([0.005, 0.0025])
    assert 3.5 < coarse / fine < 4.5


def test_too_large_time_step_is_rejected():
    from qsim.experiments import setup_tunneling
    with pytest.raises(ValueError):
        setup_tunneling(dt=0.02)
