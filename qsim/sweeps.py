"""Phase 4: run the experiments on each arithmetic configuration and score them."""
import time

import numpy as np

from qsim import arithmetic as ar
from qsim import metrics
from qsim.experiments import run_tunneling
from qsim.experiments2d import DOUBLE_SLIT, run_double_slit

# "Physics still correct" limits, fixed before any sweep was run.
LIMITS = dict(
    norm_drift=1e-4,            # largest |total probability - 1| during the run
    energy_drift=1e-3,          # relative change in energy, start to end
    transmission_change=1e-3,   # relative, against the float64 run
    spacing_change=5e-3,        # relative, against the float64 run
    contrast_change=5e-3,       # absolute, against the float64 run
)

# The proposal's word sizes, plus 18, 20 and 22 to locate the pass threshold.
FRAC_BITS = (8, 10, 12, 16, 18, 20, 22, 24)
FRAC_BITS_2D = (8, 10, 12, 16, 20, 24)
WIDE_PHASE = 30     # fractional bits when the phase factor is stored wider than psi
BASELINE = dict(format="fixed", frac_bits=16, phase_frac_bits=16, rounding="nearest_even",
                overflow="saturate", design="4mult", scale_boost=1)


def fixed(**changes):
    cfg = {**BASELINE, **changes}
    if "phase_frac_bits" not in changes:        # by default both operands match
        cfg["phase_frac_bits"] = cfg["frac_bits"]
    return cfg


def floating(fmt, design="4mult"):
    return dict(format=fmt, frac_bits="", phase_frac_bits="", rounding="nearest_even",
                overflow="", design=design, scale_boost=1)


FLOAT64 = dict(format="float64", frac_bits="", phase_frac_bits="", rounding="nearest_even",
               overflow="", design="", scale_boost=1)

CONFIGS_1D = (
    [FLOAT64]
    # every rounding mode at every word size
    + [fixed(frac_bits=f, rounding=r) for f in FRAC_BITS for r in ar.ROUNDING_MODES]
    # phase factor stored with 30 fractional bits: separates the error of the
    # stored phase from the error of rounding the product
    + [fixed(frac_bits=f, phase_frac_bits=WIDE_PHASE) for f in FRAC_BITS]
    # overflow handling: the scale is raised on purpose. x2 still fits the word
    # (peak below 2); x4 forces overflow
    + [fixed(overflow=o, scale_boost=s) for o in ar.OVERFLOW_MODES for s in (1, 2, 4)
       if not (o == "saturate" and s == 1)]
    # multiplier design
    + [fixed(design="3mult")]
    # number format
    + [floating(fmt, design) for fmt in ("float16", "bfloat16", "float32")
       for design in ar.DESIGNS]
)

CONFIGS_2D = (
    [FLOAT64]
    + [fixed(frac_bits=f) for f in FRAC_BITS_2D]
    + [fixed(frac_bits=24, phase_frac_bits=WIDE_PHASE)]
    # the cheapest candidates from the 1D sweep
    + [fixed(frac_bits=22), fixed(frac_bits=22, phase_frac_bits=WIDE_PHASE)]
    # the robust candidates from the 1D robustness study (phase 4 bits wider)
    + [fixed(frac_bits=21, phase_frac_bits=25), fixed(frac_bits=22, phase_frac_bits=26)]
    + [fixed(rounding=r) for r in ("truncate", "half_up")]
    + [fixed(design="3mult")]
    + [floating(fmt, design) for fmt in ("float16", "bfloat16", "float32")
       for design in ar.DESIGNS]
)


def config_name(cfg):
    if cfg["format"] != "fixed":
        return "_".join(str(v) for v in (cfg["format"], cfg["design"]) if v)
    name = "fixed_F{frac_bits}_{rounding}_{overflow}_{design}".format(**cfg)
    if cfg["phase_frac_bits"] != cfg["frac_bits"]:
        name += f"_phase{cfg['phase_frac_bits']}"
    return name + (f"_x{cfg['scale_boost']}" if cfg["scale_boost"] != 1 else "")


def make_multiplier(cfg, scales):
    if cfg["format"] == "float64":
        return ar.PeakRecorder()
    if cfg["format"] == "fixed":
        boosted = {site: s * cfg["scale_boost"] for site, s in scales.items()}
        return ar.FixedPointMultiplier(cfg["frac_bits"], cfg["rounding"], cfg["overflow"],
                                       cfg["design"], boosted, cfg["phase_frac_bits"])
    return ar.FloatMultiplier(cfg["format"], cfg["design"])


def _common(cfg, multiplier, run, seconds):
    if isinstance(multiplier, ar.PeakRecorder):
        run["multiplier_scales"] = multiplier.scales()   # used by the later runs
    energy_drift = abs(run["energy_end"] - run["energy_start"]) / abs(run["energy_start"])
    return {
        **cfg,
        "word_bits": cfg["frac_bits"] + 2 if cfg["format"] == "fixed" else "",
        "norm_drift": run["norm_drift"],
        "energy_drift": energy_drift,
        "overflow_count": getattr(multiplier, "overflow_count", ""),
        "largest_input": getattr(multiplier, "largest_input", ""),
        "seconds": round(seconds, 1),
    }


def _passes(row, keys):
    return all(np.isfinite(row[k]) and row[k] < LIMITS[k] for k in keys)


def run_1d(cfg, reference, scales, snapshot_times=()):
    """One 1D tunneling run. reference is the float64 run (None for float64 itself)."""
    multiplier = make_multiplier(cfg, scales)
    start = time.time()
    run = run_tunneling(cmul=multiplier, snapshot_times=snapshot_times)
    row = _common(cfg, multiplier, run, time.time() - start)
    ref = reference or run
    box = run["box"]
    row["l2_error"] = float(np.sqrt(np.sum(np.abs(run["psi"] - ref["psi"]) ** 2) * box.dx))
    row["transmission"] = run["transmission"]
    row["transmission_change"] = abs(run["transmission"] - ref["transmission"]) / ref["transmission"]
    row["pass"] = _passes(row, ("norm_drift", "energy_drift", "transmission_change"))
    return row, run


def run_2d(cfg, reference, scales, **run_options):
    """One 2D double-slit run. reference is the float64 run (None for float64 itself)."""
    multiplier = make_multiplier(cfg, scales)
    start = time.time()
    run = run_double_slit("both", cmul=multiplier, **run_options)
    row = _common(cfg, multiplier, run, time.time() - start)
    ref = reference or run
    grid = run["grid"]
    row["l2_error"] = float(np.sqrt(np.sum(np.abs(run["psi"] - ref["psi"]) ** 2) * grid.dx**2))
    row["crossed_screen"] = run["crossed_screen"]
    window = DOUBLE_SLIT["fringe_window"]
    ref_fringes = metrics.fringe_measurements(grid.y, ref["pattern"], window)
    try:
        fringes = metrics.fringe_measurements(grid.y, run["pattern"], window)
        spacing, contrast = fringes["spacing"], fringes["contrast"]
    except IndexError:          # the pattern has no usable fringes
        spacing, contrast = np.nan, np.nan
    row["spacing"] = spacing
    row["spacing_change"] = abs(spacing - ref_fringes["spacing"]) / ref_fringes["spacing"]
    row["contrast"] = contrast
    row["contrast_change"] = abs(contrast - ref_fringes["contrast"])
    row["pass"] = _passes(row, ("norm_drift", "energy_drift", "spacing_change",
                                "contrast_change"))
    return row, run
