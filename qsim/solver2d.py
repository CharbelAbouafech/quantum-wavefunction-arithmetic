"""2D split-step Schrodinger solver on a periodic grid (units: hbar = m = 1).

Same three multiplications per step as the 1D solver, but the kinetic step
uses the 2D FFT. The FFT makes the edges periodic: a wave leaving one side
re-enters on the opposite side, so runs must stop before that matters.

Time step limit: (kx^2 + ky^2) dt/2 must stay below 2 pi for every mode,
so dt < 2 dx^2 / pi.
"""
import numpy as np
from scipy.fft import fft2, ifft2

from qsim.solver1d import float64_multiply


class Grid2D:
    """nx by ny points with spacing dx. Arrays are indexed [x, y].

    x starts at 0. y is centred on 0 and offset by half a cell, so the grid
    is symmetric about the line y = 0.
    """

    def __init__(self, nx, ny, dx):
        self.nx, self.ny, self.dx = nx, ny, dx
        self.x = dx * np.arange(nx)
        self.y = dx * (np.arange(ny) - ny / 2 + 0.5)
        kx = 2 * np.pi * np.fft.fftfreq(nx, dx)
        ky = 2 * np.pi * np.fft.fftfreq(ny, dx)
        self.k_squared = kx[:, None] ** 2 + ky[None, :] ** 2


def gaussian_packet_2d(grid, x0, y0, sigma_x, sigma_y, k0):
    """Gaussian packet moving in +x with wavenumber k0, normalized."""
    x, y = grid.x[:, None], grid.y[None, :]
    psi = np.exp(-((x - x0) ** 2) / (4 * sigma_x**2) - ((y - y0) ** 2) / (4 * sigma_y**2)
                 + 1j * k0 * x)
    return psi / np.sqrt(np.sum(np.abs(psi) ** 2) * grid.dx**2)


def smooth_box(n_points, first, n_cells, ramp_cells):
    """1 on n_cells points starting at index first, 0 far away.

    On each side the value falls to 0 over ramp_cells points along a sin^2
    curve. A wall with sharp edges leaks in a Fourier method, because the
    kinetic step couples grid points across the jump; smooth edges stop that.
    """
    profile = np.zeros(n_points)
    profile[first : first + n_cells] = 1.0
    ramp = np.sin(np.pi * np.arange(1, ramp_cells + 1) / (2 * (ramp_cells + 1))) ** 2
    profile[first - ramp_cells : first] = ramp
    profile[first + n_cells : first + n_cells + ramp_cells] = ramp[::-1]
    return profile


def slit_wall(grid, wall_left, wall_cells, ramp_cells, height, slit_centers, slit_cells):
    """Wall of the given height across the grid, with one opening per slit.

    The wall is full height over wall_cells points and each slit is fully
    open over slit_cells points; edges lie halfway between grid points and
    then ramp smoothly over ramp_cells points. Returns
    (V, wall_centre_x, list of (slit_low_edge, slit_high_edge)).
    """
    first = int(round(wall_left / grid.dx + 0.5))
    wall_profile = smooth_box(grid.nx, first, wall_cells, ramp_cells)
    wall_centre = grid.x[first] - grid.dx / 2 + wall_cells * grid.dx / 2
    closed = np.ones(grid.ny)
    edges = []
    for centre in slit_centers:
        low = int(round((centre - slit_cells * grid.dx / 2 - grid.y[0]) / grid.dx + 0.5))
        closed -= smooth_box(grid.ny, low, slit_cells, ramp_cells)
        edges.append((grid.y[low] - grid.dx / 2, grid.y[low + slit_cells - 1] + grid.dx / 2))
    v = height * wall_profile[:, None] * closed[None, :]
    return v, wall_centre, edges


class SplitStep2D:
    def __init__(self, grid, v, dt, cmul=float64_multiply):
        dt_limit = 4 * np.pi / np.max(grid.k_squared)
        if dt >= dt_limit:
            raise ValueError(f"dt = {dt} is too large for this grid; need dt < {dt_limit:.4g}")
        self.cmul = cmul
        self.half_potential_phase = np.exp(-1j * v * dt / 2)
        self.kinetic_phase = np.exp(-1j * grid.k_squared * dt / 2)

    def step(self, psi):
        psi = self.cmul(psi, self.half_potential_phase, "potential")
        psi_k = fft2(psi, norm="ortho", workers=-1)
        psi_k = self.cmul(psi_k, self.kinetic_phase, "kinetic")
        psi = ifft2(psi_k, norm="ortho", workers=-1)
        return self.cmul(psi, self.half_potential_phase, "potential")
