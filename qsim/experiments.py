"""The standard 1D experiments, shared by the tests, scripts and sweeps."""
import numpy as np

from qsim import metrics
from qsim.solver1d import (Box1D, SplitStep1D, barrier, box_eigenstate,
                           float64_multiply, gaussian_packet)

# Tunneling setup: a packet with mean energy k0^2/2 = 2.0 hits a barrier of
# height 2.5, so most of it is below the barrier and must tunnel.
TUNNELING = dict(
    length=200.0, n_points=1999,      # dx = 0.1
    x0=60.0, sigma=5.0, k0=2.0,       # initial packet
    barrier_left=100.0, barrier_cells=10, barrier_height=2.5,  # width = 1.0
    dt=0.005, t_end=40.0,
)


def setup_tunneling(dt=None, cmul=float64_multiply):
    """Returns (box, v, edges, psi0, solver, n_steps) for the tunneling run."""
    p = TUNNELING
    dt = p["dt"] if dt is None else dt
    box = Box1D(p["length"], p["n_points"])
    v, left_edge, right_edge = barrier(box, p["barrier_left"], p["barrier_cells"],
                                       p["barrier_height"])
    psi0 = gaussian_packet(box, p["x0"], p["sigma"], p["k0"])
    solver = SplitStep1D(box, v, dt, cmul)
    n_steps = int(round(p["t_end"] / dt))
    return box, v, (left_edge, right_edge), psi0, solver, n_steps


def run_tunneling(dt=None, cmul=float64_multiply, snapshot_times=()):
    """Runs the tunneling experiment and records norm and energy at every step."""
    box, v, edges, psi, solver, n_steps = setup_tunneling(dt, cmul)
    dt = TUNNELING["dt"] if dt is None else dt
    snapshot_steps = {int(round(t / dt)): t for t in snapshot_times}
    norms = np.empty(n_steps + 1)
    snapshots = {}
    energy_start = metrics.energy(box, v, psi)
    for step in range(n_steps + 1):
        norms[step] = metrics.norm(box, psi)
        if step in snapshot_steps:
            snapshots[snapshot_steps[step]] = psi.copy()
        if step < n_steps:
            psi = solver.step(psi)
    return dict(
        box=box, v=v, edges=edges, psi=psi, snapshots=snapshots,
        norm_drift=np.max(np.abs(norms - 1)),
        energy_start=energy_start, energy_end=metrics.energy(box, v, psi),
        transmission=metrics.probability_right_of(box, psi, edges[1]),
    )


def measured_box_energy(n, length=10.0, n_points=199, dt=0.002, n_steps=5000,
                        cmul=float64_multiply):
    """Energy of box level n, measured from how fast its phase rotates.

    An eigenstate evolves as psi(t) = exp(-i E t) psi(0), so the overlap
    <psi(0)|psi(t)> rotates at rate E.
    """
    box = Box1D(length, n_points)
    psi0 = box_eigenstate(box, n)
    solver = SplitStep1D(box, np.zeros(n_points), dt, cmul)
    psi = psi0
    overlap_before = 1.0
    total_phase = 0.0
    for _ in range(n_steps):
        psi = solver.step(psi)
        overlap = np.sum(np.conj(psi0) * psi) * box.dx
        total_phase += np.angle(overlap * np.conj(overlap_before))
        overlap_before = overlap
    return -total_phase / (n_steps * dt)


def time_step_errors(dts):
    """Error of the final wavefunction at each dt, against the run at dt/2."""
    errors = []
    for dt in dts:
        box, _, _, psi0, solver, n = setup_tunneling(dt)
        _, _, _, _, finer, n_finer = setup_tunneling(dt / 2)
        diff = solver.run(psi0, n) - finer.run(psi0, n_finer)
        errors.append(np.sqrt(np.sum(np.abs(diff) ** 2) * box.dx))
    return errors
