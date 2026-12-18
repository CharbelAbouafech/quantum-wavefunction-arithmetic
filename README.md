# Custom Arithmetic Hardware for Quantum Wavefunction Simulation

ECE 621 Computer Arithmetic Design, Fall 2026. Charbel Abou Afech.

Finds the number format, rounding mode and multiplier design that keep a quantum physics simulation correct at the lowest hardware cost.

## Setup (Windows PowerShell)

```powershell
python -m venv .venv
. .\scripts\env.ps1
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Run `. .\scripts\env.ps1` first in every new session.

## Run

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m scripts.phase1_reference
```

`phase1_reference` checks the float64 1D simulation against theory and writes `results/phase1_checks.csv` and `results/phase1_tunneling.png`.

```powershell
.\.venv\Scripts\python.exe -m scripts.phase2_reference
```

`phase2_reference` checks the float64 2D double slit against theory (about 1.5 minutes) and writes `results/phase2_checks.csv`, `results/phase2_screen.csv` and `results/phase2_double_slit.png`.

To skip the slow 2D tests, run `pytest -m "not slow"`.

## Accuracy sweeps (Phase 4)

```powershell
.\.venv\Scripts\python.exe -m scripts.phase4_sweeps 1d
.\.venv\Scripts\python.exe -m scripts.phase4_sweeps 2d
.\.venv\Scripts\python.exe -m scripts.phase4_robustness
.\.venv\Scripts\python.exe -m scripts.phase4_plots
```

- `phase4_sweeps 1d` (about 3 minutes) and `2d` (about 1 hour) run the experiments on every arithmetic configuration and write `results/phase4_1d.csv` and `results/phase4_2d.csv`. If the 2D sweep is interrupted, `phase4_sweeps 2d resume` runs only what is not yet in the CSV.
- `phase4_robustness` (about 15 minutes) repeats the 1D experiment on 8 slightly different setups and writes `results/phase4_1d_robustness*.csv`.
- `phase4_plots` builds the figures from those CSV files.

## Hardware (Phase 5)

```powershell
.\.venv\Scripts\python.exe -m scripts.export_vectors
.\.venv\Scripts\python.exe -m scripts.run_iverilog
```

- `export_vectors` writes the test vectors for the Verilog testbench into `hw/tb/vectors/`.
- `run_iverilog` checks the Verilog against them with Icarus Verilog (needs `iverilog` and `vvp` on PATH or in `..\.tools\iverilog\bin`) and writes `hw/out/sim_icarus.csv`.
- The Vivado steps are in `hw/README.md`.

## Visual demo (Phase 8)

Open `demo/index.html` in a browser. It is one file with no outside links, so it works offline.

To rebuild it after new sweeps:

```powershell
.\.venv\Scripts\python.exe -m scripts.demo_frames
.\.venv\Scripts\python.exe -m scripts.build_demo
```

- `demo_frames` (about 5 minutes) saves frames for the 23-bit design, which the sweeps do not keep.
- `build_demo` packs the frames in `results/frames/` and the sweep results into `demo/index.html`.

## Other scripts

- `.\.venv\Scripts\python.exe -m scripts.phase4_error_sources` (about 3 minutes): separates the phase-rounding and data-rounding errors; writes `results/phase4_error_sources.csv` and `results/phase4_norm_by_step.csv`.
- `.\.venv\Scripts\python.exe -m scripts.phase6_report`: after `hw/out` is copied back from Vivado, writes the hardware tables and figures (`results/phase6_*`).
- `.\.venv\Scripts\python.exe -m scripts.block_diagram`: draws the hardware block diagram, `results/hw_block_diagram.png`.

## Interactive viewer

```powershell
.\.venv\Scripts\python.exe -m scripts.viewer 1d
.\.venv\Scripts\python.exe -m scripts.viewer 2d
```

Opens a window that plays a saved run on a loop: `1d` is tunneling (a line plot, with the share of probability on each side of the barrier), `2d` is the double slit seen from above, with the pattern on the screen drawn beside it. The dashed line is always the 64-bit reference, and the badge says whether the chosen format passed. Left and Right arrows switch the number format and Space pauses. It needs `results/frames/` (made by the sweeps and `scripts/demo_frames.py`). That folder is not kept in git because it is large, so after a fresh clone run `phase4_sweeps 1d`, `phase4_sweeps 2d` and `demo_frames` first (about 1 hour in total).

`1d-3d` and `2d-3d` show the same two runs as 3D surfaces (PyVista); dragging turns the view.
