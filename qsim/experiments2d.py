"""The standard 2D double-slit experiment, shared by tests, scripts and sweeps."""
import numpy as np

from qsim import metrics
from qsim.solver1d import float64_multiply
from qsim.solver2d import Grid2D, SplitStep2D, gaussian_packet_2d, slit_wall

DOUBLE_SLIT = dict(
    nx=768, ny=512, dx=0.2,                 # 153.6 by 102.4
    x0=25.0, sigma_x=4.0, sigma_y=10.0, k0=5.0,   # wavelength 2 pi / 5 = 1.257
    wall_left=50.0, wall_cells=6, wall_height=80.0,   # wall 1.2 thick
    wall_ramp_cells=3,                      # smooth edges, 0.6 on each side
    slit_separation=6.0, slit_cells=8,      # slits 1.6 wide at y = +-3
    screen_x=90.4,
    dt=0.01, t_end=20.0,
    fringe_window=20.0,                     # part of the screen that is analysed
)


def run_double_slit(slits="both", cmul=float64_multiply, snapshot_times=(), n_steps=None,
                    snapshot_reduce=None):
    """Runs the experiment with slits = "both", "one" or "none".

    Returns the pattern on the screen: the probability current through the
    screen column, summed over the whole run. snapshot_reduce, if given, is
    applied to each snapshot before it is stored (to save memory).
    """
    p = DOUBLE_SLIT
    grid = Grid2D(p["nx"], p["ny"], p["dx"])
    half = p["slit_separation"] / 2
    centers = {"both": (-half, half), "one": (half,), "none": ()}[slits]
    v, wall_centre, slit_edges = slit_wall(grid, p["wall_left"], p["wall_cells"],
                                           p["wall_ramp_cells"], p["wall_height"],
                                           centers, p["slit_cells"])
    psi = gaussian_packet_2d(grid, p["x0"], 0.0, p["sigma_x"], p["sigma_y"], p["k0"])
    solver = SplitStep2D(grid, v, p["dt"], cmul)
    if n_steps is None:
        n_steps = int(round(p["t_end"] / p["dt"]))
    screen_column = int(round(p["screen_x"] / p["dx"]))
    snapshot_steps = {int(round(t / p["dt"])): t for t in snapshot_times}

    energy_start = metrics.energy_2d(grid, v, psi)
    norm_drift = 0.0
    pattern = np.zeros(grid.ny)
    peak_crossed = 0.0      # largest net probability that has crossed the screen so far
    snapshots = {}
    for step in range(n_steps + 1):
        norm_drift = max(norm_drift, abs(metrics.norm_2d(grid, psi) - 1))
        if step in snapshot_steps:
            snapshots[snapshot_steps[step]] = (snapshot_reduce(psi) if snapshot_reduce
                                               else psi.copy())
        # Trapezoid rule in time: half weight for the first and last sample.
        weight = 0.5 if step in (0, n_steps) else 1.0
        pattern += weight * p["dt"] * metrics.flux_through_column(grid, psi, screen_column)
        peak_crossed = max(peak_crossed, np.sum(pattern) * grid.dx)
        if step < n_steps:
            psi = solver.step(psi)

    return dict(
        grid=grid, v=v, psi=psi, snapshots=snapshots, slit_edges=slit_edges,
        screen_distance=grid.x[screen_column] - wall_centre,
        pattern=pattern,
        crossed_screen=np.sum(pattern) * grid.dx,     # net, by the end of the run
        peak_crossed=peak_crossed,
        norm_drift=norm_drift,
        energy_start=energy_start, energy_end=metrics.energy_2d(grid, v, psi),
    )
