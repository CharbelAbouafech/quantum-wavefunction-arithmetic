"""Quantities measured from a wavefunction."""
import numpy as np

from qsim.solver1d import sine_transform


def norm(box, psi):
    """Total probability. Must stay 1."""
    return np.sum(np.abs(psi) ** 2) * box.dx


def energy(box, v, psi):
    """Total energy <psi|H|psi> = kinetic + potential."""
    psi_k = sine_transform(psi)
    kinetic = np.sum(np.abs(psi_k) ** 2 * box.k**2 / 2) * box.dx
    potential = np.sum(v * np.abs(psi) ** 2) * box.dx
    return kinetic + potential


def probability_right_of(box, psi, x_edge):
    """Probability of finding the particle at x > x_edge."""
    return np.sum(np.abs(psi[box.x > x_edge]) ** 2) * box.dx


# ---- 2D ----

def norm_2d(grid, psi):
    return np.sum(np.abs(psi) ** 2) * grid.dx**2


def energy_2d(grid, v, psi):
    from scipy.fft import fft2
    psi_k = fft2(psi, norm="ortho", workers=-1)
    kinetic = np.sum(np.abs(psi_k) ** 2 * grid.k_squared / 2) * grid.dx**2
    potential = np.sum(v * np.abs(psi) ** 2) * grid.dx**2
    return kinetic + potential


# 8th-order central difference weights for d/dx, for neighbours 1..4.
_DERIVATIVE_WEIGHTS = (4 / 5, -1 / 5, 4 / 105, -1 / 280)


def flux_through_column(grid, psi, column):
    """Probability current in +x at one x column, for every y.

    j_x = Im(conj(psi) d psi/dx). Summed over y and time it gives the
    probability that has crossed the column.
    """
    dpsi_dx = sum(w * (psi[column + n] - psi[column - n])
                  for n, w in enumerate(_DERIVATIVE_WEIGHTS, start=1)) / grid.dx
    return np.imag(np.conj(psi[column]) * dpsi_dx)


def find_maxima(y, values):
    """Positions and heights of local maxima, refined with a parabola fit."""
    i = np.flatnonzero((values[1:-1] > values[:-2]) & (values[1:-1] >= values[2:])) + 1
    left, mid, right = values[i - 1], values[i], values[i + 1]
    shift = 0.5 * (left - right) / (left - 2 * mid + right)
    return y[i] + shift * (y[1] - y[0]), mid - 0.25 * (left - right) * shift


def centre_maximum(peak_y):
    """Index of the maximum closest to y = 0. It must have a maximum on each side."""
    if len(peak_y) == 0:
        raise IndexError("no maxima inside the window")
    centre = int(np.argmin(np.abs(peak_y)))
    if centre == 0 or centre == len(peak_y) - 1:
        # without this check, centre - 1 = -1 would silently pick the last maximum
        raise IndexError("the centre maximum has no maximum on both sides")
    return centre


def fringe_measurements(y, pattern, window):
    """Fringe spacing and contrast of a screen pattern, using |y| <= window.

    spacing  = half the distance between the two maxima next to the centre one
    contrast = (max - min) / (max + min), from the central maximum and the
               average of the two minima beside it

    Raises IndexError if the centre maximum has no maximum on each side.
    """
    inside = np.abs(y) <= window
    y, pattern = y[inside], pattern[inside]
    peak_y, peak_height = find_maxima(y, pattern)
    centre = centre_maximum(peak_y)
    dip_y, dip_height = find_maxima(y, -pattern)
    dip_height = -dip_height
    below = dip_height[dip_y < peak_y[centre]][-1]
    above = dip_height[dip_y > peak_y[centre]][0]
    low = (below + above) / 2
    return dict(
        peak_positions=peak_y,
        spacing=(peak_y[centre + 1] - peak_y[centre - 1]) / 2,
        contrast=(peak_height[centre] - low) / (peak_height[centre] + low),
    )


def envelope_model(y, one_slit, wavelength, distance, separation):
    """Two-slit pattern predicted from the measured one-slit pattern.

    (one slit + its mirror image) * (1 + cos(phase difference)), with the
    phase difference from the exact path lengths to each screen point.
    """
    path_difference = (np.sqrt(distance**2 + (y + separation / 2) ** 2)
                       - np.sqrt(distance**2 + (y - separation / 2) ** 2))
    return (one_slit + one_slit[::-1]) * (1 + np.cos(2 * np.pi * path_difference / wavelength))


def envelope_corrected_spacing(y, two_slits, one_slit, window):
    """Fringe spacing with the single-slit envelope divided out.

    Each slit alone gives a broad hump, which pulls the two-slit maxima
    toward the centre. Dividing by the sum of the two single-slit patterns
    (one slit and its mirror image) leaves only the interference term.
    """
    inside = np.abs(y) <= window
    ratio = two_slits / (one_slit + one_slit[::-1])
    peak_y, _ = find_maxima(y[inside], ratio[inside])
    centre = centre_maximum(peak_y)
    return (peak_y[centre + 1] - peak_y[centre - 1]) / 2, peak_y
