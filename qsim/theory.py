"""Exact textbook results used to check the simulation (hbar = m = 1)."""
import numpy as np


def box_energy(n, length):
    """Energy level n of a particle in a box: E_n = n^2 pi^2 / (2 L^2)."""
    return n**2 * np.pi**2 / (2 * length**2)


def transmission(energy, v0, a):
    """Transmission probability of a rectangular barrier (height v0, width a)."""
    e = np.atleast_1d(np.asarray(energy, dtype=float))
    t = np.empty_like(e)

    below = e < v0
    kappa = np.sqrt(2 * (v0 - e[below]))
    t[below] = 1 / (1 + v0**2 * np.sinh(kappa * a) ** 2 / (4 * e[below] * (v0 - e[below])))

    above = e > v0
    q = np.sqrt(2 * (e[above] - v0))
    t[above] = 1 / (1 + v0**2 * np.sin(q * a) ** 2 / (4 * e[above] * (e[above] - v0)))

    t[e == v0] = 1 / (1 + v0 * a**2 / 2)
    return t


def packet_transmission(k0, sigma, v0, a):
    """Transmission of a Gaussian packet: T(k) averaged over its momenta.

    The packet's momentum distribution |phi(k)|^2 is a Gaussian centred on k0
    with width 1 / (2 sigma). Each momentum k has energy k^2 / 2.
    """
    sigma_k = 1 / (2 * sigma)
    k = np.linspace(max(k0 - 10 * sigma_k, 1e-6), k0 + 10 * sigma_k, 200001)
    weight = np.exp(-((k - k0) ** 2) / (2 * sigma_k**2))
    return np.trapezoid(weight * transmission(k**2 / 2, v0, a), k) / np.trapezoid(weight, k)


def fringe_spacing_far_field(wavelength, distance, separation):
    """Double-slit fringe spacing lambda D / d (small angles, far screen)."""
    return wavelength * distance / separation


def fringe_position(m, wavelength, distance, separation):
    """Position of bright fringe m from the exact path difference.

    The two paths from slits at y = +-d/2 to the screen point differ by
    m wavelengths. That curve is a hyperbola, which gives
        y = a sqrt(1 + D^2 / ((d/2)^2 - a^2)),   a = m lambda / 2.
    For a far screen this reduces to m lambda D / d.
    """
    a = m * wavelength / 2
    return a * np.sqrt(1 + distance**2 / ((separation / 2) ** 2 - a**2))
