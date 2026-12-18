"""1D split-step Schrodinger solver in a hard-wall box (units: hbar = m = 1).

One time step is
    psi <- exp(-i V dt/2) psi          half potential step
    psi <- S^-1[ exp(-i k^2 dt/2) S[psi] ]   kinetic step
    psi <- exp(-i V dt/2) psi          half potential step
where S is the sine transform (DST-I). The sine transform is used instead of
the FFT because its basis functions sin(n pi x / L) are zero at both walls.

Time step limit: the kinetic phase k^2 dt/2 must stay below 2 pi for every
mode on the grid, so dt < 4 pi / k_max^2 (about 4 dx^2 / pi). Above this limit
a potential can couple slow modes to fast modes whose phase has wrapped
around, and the energy drifts even though the norm stays 1.

All three multiplications by a phase go through `cmul`, so the arithmetic can
be replaced by a bit-exact hardware model without touching the solver.
"""
import numpy as np
from scipy.fft import dst


def float64_multiply(a, b, site=None):
    """Reference complex multiply: plain float64.

    `site` is "potential" or "kinetic". Hardware models use it to pick the
    scale for that step; float64 does not need it.
    """
    return a * b


class Box1D:
    """Grid of n_points interior points in a box with walls at 0 and length."""

    def __init__(self, length, n_points):
        self.length = length
        self.n_points = n_points
        self.dx = length / (n_points + 1)
        self.x = self.dx * np.arange(1, n_points + 1)
        # Wavenumbers of the sine modes sin(k_n x), n = 1..n_points.
        self.k = np.pi * np.arange(1, n_points + 1) / length


def sine_transform(psi):
    """Orthonormal DST-I. It is its own inverse and preserves sum(|psi|^2)."""
    return dst(psi, type=1, norm="ortho")


def gaussian_packet(box, x0, sigma, k0):
    """Gaussian packet at x0 moving with wavenumber k0; |psi|^2 has width sigma."""
    psi = np.exp(-((box.x - x0) ** 2) / (4 * sigma**2) + 1j * k0 * box.x)
    return psi / np.sqrt(np.sum(np.abs(psi) ** 2) * box.dx)


def box_eigenstate(box, n):
    """n-th energy eigenstate of the empty box, normalized."""
    return np.sqrt(2 / box.length) * np.sin(box.k[n - 1] * box.x) + 0j


def barrier(box, left, n_cells, height):
    """Rectangular barrier covering n_cells grid points.

    The edges are placed halfway between grid points, so the width is exactly
    n_cells * dx. Returns (V, left_edge, right_edge).
    """
    first = int(round(left / box.dx + 0.5)) - 1  # array index of first point
    v = np.zeros(box.n_points)
    v[first : first + n_cells] = height
    left_edge = box.x[first] - box.dx / 2
    return v, left_edge, left_edge + n_cells * box.dx


class SplitStep1D:
    def __init__(self, box, v, dt, cmul=float64_multiply):
        dt_limit = 4 * np.pi / box.k[-1] ** 2
        if dt >= dt_limit:
            raise ValueError(f"dt = {dt} is too large for this grid; need dt < {dt_limit:.4g}")
        self.cmul = cmul
        self.half_potential_phase = np.exp(-1j * v * dt / 2)
        self.kinetic_phase = np.exp(-1j * box.k**2 * dt / 2)

    def step(self, psi):
        psi = self.cmul(psi, self.half_potential_phase, "potential")
        psi_k = sine_transform(psi)
        psi_k = self.cmul(psi_k, self.kinetic_phase, "kinetic")
        psi = sine_transform(psi_k)
        return self.cmul(psi, self.half_potential_phase, "potential")

    def run(self, psi, n_steps):
        for _ in range(n_steps):
            psi = self.step(psi)
        return psi
