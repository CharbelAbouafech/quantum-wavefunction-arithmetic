# Running notes for the paper

All numbers here come from `results/` files. Units: hbar = m = 1.
Phases 1 to 3 were checked by two independent reviewers (Dec 14); their corrections are included.

## Phase 1: 1D reference in float64

**Method**

- Hard-wall box, length 200, 1999 interior grid points (dx = 0.1).
- Split-step (Strang): half potential, full kinetic, half potential. The kinetic step uses the orthonormal sine transform (DST-I), whose basis is zero at both walls.
- All three phase multiplications go through one replaceable `cmul` function.
- Tunneling setup: Gaussian packet at x0 = 60, sigma = 5, k0 = 2 (mean energy 2.005). Sharp barrier of height 2.5 from x = 99.95 to 100.95 (10 cells, width 1.0). dt = 0.005, run to t = 40 (8000 steps).
- Theory for the packet: T(k) averaged over the packet's momentum distribution, a Gaussian centred on k0 with width 1/(2 sigma) = 0.1.

**Results** (`results/phase1_checks.csv`, figure `results/phase1_tunneling.png`)

| Check | Measured | Theory | Error | Limit | Pass |
|---|---|---|---|---|---|
| Norm drift (max over run) | 1.9e-12 | 0 | 1.9e-12 | 1e-10 | yes |
| Box levels n = 1, 2, 3, 5, 8 | | n²π²/(2L²) | at most 8.9e-14 relative | 0.1% | yes |
| Tunneling probability | 0.317903 | 0.319090 | 0.37% | 1% | yes |
| Time step error ratio (dt 0.005 vs 0.0025) | 4.11 | 4 | | 3.5 to 4.5 | yes |
| Energy drift | | | 1.9e-12 relative | none set | |

- The box-level check is exact by construction: with V = 0 the kinetic step is exact in the sine basis. It confirms the transform and wavenumbers are wired correctly, not the accuracy of the splitting.
- T is stable in time: the reviewer measured 0.317903 at t = 35, 40, 45, 50 and 60, with 3.3e-6 probability left near the barrier at t = 40.
- The tunneling error is set by grid spacing. At dx = 0.05 (dt = 0.0025) T = 0.318785, which is 0.095% from theory. Extrapolating the two grids to dx = 0, assuming second-order error, gives 0.319079, which is 0.003% from theory.
- Averaging over the packet matters, but only the fine grid shows it. Single-energy values: T(E = 2.0) = 0.31666 and T(E = 2.005) = 0.31788. The dx = 0.05 result is 0.28% from T(2.005) and 0.095% from the packet average. At dx = 0.1 the grid error happens to cancel most of the difference, so that run alone does not show it.
- Time step ratio from dt = 0.01 to 0.005 is 4.72, outside the 3.5 to 4.5 band, while the working step dt = 0.005 gives 4.11. (Each error is measured against the run at half the step.)

**Finding: time step resonance limit**

- First attempt used dx = 0.05 with dt = 0.005. Norm stayed 1 to 1.6e-13 and T was within 0.11% of theory, but energy rose 3.7%, and the errors at dt = 0.04, 0.02, 0.01, 0.005 (each against half the step) had ratios 1.85, 1.02, 4.30 instead of 4.
- Cause: the kinetic phase k² dt/2 exceeded 2π for the fastest grid modes. A fast mode whose phase has wrapped past 2π is degenerate with a slow mode, so the barrier couples them resonantly.
- Condition: dt < 4π/k_max². In 1D that is about 4dx²/π (0.0127 at dx = 0.1). In 2D it is 2dx²/π. The solvers refuse any dt above it.
- The reviewer scanned dt at dx = 0.05. Energy drift stays below 6e-13 up to 0.97 of the limit and jumps to 5.5% at 1.04 of the limit.
- This is a resonance condition. It is necessary but not sufficient for accuracy: at 0.79 of the limit the convergence ratio is still 4.72.
- With the condition met, energy is conserved to 1.9e-12.
- Useful for the paper: norm alone did not reveal this error, so energy drift must be tracked too.

## Phase 2: 2D double slit in float64

**Method**

- Periodic grid, 768 by 512 points, dx = 0.2 (153.6 by 102.4). Kinetic step by 2D FFT. dt = 0.01 (limit 0.0255), run to t = 20 (2000 steps).
- Packet: x0 = 25, y0 = 0, sigma_x = 4, sigma_y = 10, k0 = 5 (wavelength 1.2566, energy 12.51).
- Wall: height 80, full height from x = 49.9 to 51.1, then sin² ramps of 3 cells (0.6) on every edge. Two slits, each fully open over 1.6, centred at y = ±3 (d = 6).
- Screen: column at x = 90.4, so D = 39.9 from the wall centre. Because the wall with its ramps is 2.4 thick, D is uncertain by about ±0.6 (±1.5%).
- The pattern is the probability current through the screen column, summed over the run (8th-order difference for the x derivative, which reads about 0.12% low at this wavelength).
- Analysed part of the screen: |y| ≤ 20. A 1024 by 1024 run by the reviewer changed the pattern there by at most 2.4e-6 of its peak, so the periodic edges do not affect it by t = 20.
- Theory uses the exact path difference (a hyperbola) instead of λD/d, because the first bright fringe is at 12°, where sin θ and tan θ differ by 2.2%.

**Results** (`results/phase2_checks.csv`, `results/phase2_screen.csv`, figure `results/phase2_double_slit.png`)

| Check | Measured | Theory | Error | Limit | Pass |
|---|---|---|---|---|---|
| Norm drift (worst of 3 runs) | 1.05e-12 | 0 | | 1e-10 | yes |
| Fringe spacing, raw maxima vs path difference | 8.148 | 8.569 | 4.9% | 5% | yes (narrowly) |
| Closed wall: largest forward probability through screen | 1.0e-10 | 0 | | 1e-8 | yes |
| One slit: number of maxima on screen | 1 | 1 | | | yes |

Recorded without a limit:

| Quantity | Measured | Prediction | Difference |
|---|---|---|---|
| Raw spacing vs (one-slit envelope × interference) model | 8.148 | 8.174 | 0.32% |
| Spacing with envelope divided out, m = 1 | 8.561 | 8.569 | 0.10% |
| Position with envelope divided out, m = 2 | 18.70 | 18.45 | 1.4% |
| Raw spacing vs λD/d | 8.148 | 8.357 | 2.5% |
| Fringe contrast | 0.9834 | | |
| Probability through screen by t = 20, two slits | 0.1706 | | |
| Probability through screen by t = 20, one slit | 0.0851 | | |
| Energy drift, two slits | 6.7e-12 relative | | |

- The raw maxima are not expected to sit on the path-difference positions. Each slit alone gives a broad hump (peak at y = 3.08 for the slit at y = 3), and that falling envelope pulls the maxima toward the centre. The plan's 5% check therefore passes only narrowly and is not the strongest evidence.
- The stronger evidence is the model built from the measured one-slit pattern: (one slit + its mirror image) × (1 + cos of the exact phase difference). It predicts the raw spacing to 0.32%.
- Dividing the envelope out is approximate. It gives 0.10% at m = 1 but 1.4% at m = 2, and D itself is uncertain by ±1.5%. Quote "about 1%", not 0.10%.
- The through-screen totals are "by t = 20", not totals for all time. The two-slit to one-slit ratio is 2.004.
- Closed wall: the net flow by t = 20 is −7.2e-11. The forward part peaks at 1.0e-10; after t ≈ 12 the tail of the reflected packet, which re-enters through the periodic right edge, crosses the screen backwards. Both are far below the limit and far below the pattern (peak about 1e-2).

**Finding: sharp walls leak in a Fourier method**

- With a sharp-edged wall the closed-wall run let 5.5e-6 through, far above the 1e-8 limit and far above true tunneling through this wall.
- Halving dt gave 4.0e-6, doubling the height 1.6e-5, doubling the thickness 2.8e-7.
- The reviewer reproduced these in a 1D model and showed that exact time evolution (no splitting) leaks the same amount, so this comes from the spatial discretisation, not the time step.
- Cause: the Fourier second derivative is non-local, with coupling that falls only as 1/n² with distance in grid points, and a sampled discontinuous wall is under-resolved (the decay length inside the wall, 0.086, is smaller than dx = 0.2). The leak falls algebraically with thickness (about thickness⁻⁴), not exponentially.
- Fix: sin² ramps of 3 cells on the wall edges. Forward leakage fell to 1.0e-10. Smoothing matters more than thickness: a sharp wall 9 cells thick still leaks 6.4e-7.
- The 1D barrier is still sharp, because its theory formula is for a sharp barrier.

## Phase 3: bit-exact arithmetic models

**Method** (`qsim/arithmetic.py`)

- Fixed point: signed two's-complement words of W = F + 2 bits (sign, one integer bit, F fraction bits), range [−2, 2).
- Order of operations, which the Verilog must copy: full-width products and sums, one rounding that drops the phase's fractional bits, one overflow step to W bits.
- Rounding: truncate (arithmetic shift), half up, nearest even. Overflow: wrap, saturate.
- Designs: 4mult (ac − bd, ad + bc) and 3mult (k1 = c(a+b), k2 = a(d−c), k3 = b(c+d); Re = k1 − k3, Im = k1 + k2).
- Hardware widths: the 3mult pre-adders need W + 1 bits, and the final sums need up to W + WC + 2 bits (2W + 2 when the phase word has the same width).
- The wavefunction is scaled by a fixed power of two per step type so its peak sits in [0.5, 1): ×2 before the potential multiply and ×0.5 before the kinetic multiply in 1D. The scales come from the float64 run.
- Inputs are always converted with round to nearest even; the rounding mode under test applies only to the product.
- Optional wider phase: the phase factor can be stored with more fractional bits than the wavefunction (an asymmetric multiplier). This was added to separate the error of the stored phase from the error of rounding the product.
- Floating point: float16, bfloat16 (8 significand bits) and float32, rounding to nearest even after every multiply, add and subtract. Subnormals are kept; hardware that flushes them to zero would differ on tiny values.

**Verification** (`tests/test_arithmetic.py`, 67 tests)

- Fixed point matches exact integer and fraction math: corner cases and random inputs at F = 8, 10, 12, 16 and 24 and at the wide-phase pairs (8, 30), (16, 24) and (24, 30), every rounding and overflow mode, both designs; every possible input at 4-bit words (65,536 cases).
- 3mult and 4mult give identical bits in fixed point. This is an algebraic identity on full-width integers, checked on 200,000 random inputs per F, and by the reviewer on 1,000,000.
- No int64 overflow: the largest intermediate is 2^51 at 26×26 and 2^57 at 26×32. The model refuses any pair of words whose widths add up to more than 62 bits. The other word sizes used in the hardware (such as 23×27 and 24×28) are checked against the Verilog through the Icarus vectors.
- Floating point matches exact fraction math, including ties and tiny values. The reviewer tested 30,000 random bit-pattern pairs per format and 26,000 add/subtract pairs with large exponent gaps: 0 mismatches.
- The solver with a float64 multiply block reproduces Phase 1 bit for bit.
- The independent reviewer found no input on which the models give wrong bits. Hardening added after the review: int64 casts, a direct bit test of the solver-facing class, a direct bfloat16 rounding test.

## Phase 4: accuracy sweeps

**Limits, fixed before the sweeps** (`qsim/sweeps.py`), against the float64 run: norm drift < 1e-4; energy drift < 0.1%; tunneling probability change < 0.1% relative; fringe spacing change < 0.5%; fringe contrast change < 0.005.

**Changes to the planned sweep, made after the first 1D results**

- Added F = 18, 20, 22, because of the planned sizes only F = 24 passed.
- Added a "wide phase" series: the phase factor stored with 30 fractional bits (a 32-bit word) while psi keeps F bits. It separates two error sources (below).

### 1D tunneling (`results/phase4_1d.csv`, 45 runs, figure `results/phase4_1d_wordsize.png`)

Fixed point, saturate, 4mult, phase stored with the same F bits as psi:

| F (word) | Rounding | Norm drift | Energy drift | T change | Pass |
|---|---|---|---|---|---|
| 8 (10) | nearest even | 2.1 | 2.1 | 1.7 | no |
| 10 (12) | nearest even | 1.4 | 1.4 | 1.6e-2 | no |
| 12 (14) | nearest even | 1.3 | 1.5 | 1.9 | no |
| 16 (18) | nearest even | 1.7e-3 | 9.6e-3 | 9.8e-3 | no |
| 18 (20) | nearest even | 2.8e-3 | 2.5e-3 | 1.7e-4 | no |
| 20 (22) | nearest even | 1.6e-4 | 3.1e-4 | 1.7e-4 | no |
| 22 (24) | nearest even | 4.0e-4 | 3.8e-4 | 2.7e-4 | no |
| 24 (26) | nearest even | 2.7e-5 | 1.9e-5 | 8.1e-5 | yes |
| 24 (26) | half up | 2.7e-5 | 1.6e-5 | 7.7e-5 | yes |
| 24 (26) | truncate | 3.0e-5 | 1.6e-5 | 8.9e-5 | yes |

With the phase stored in 30 fractional bits, a 32-bit phase word (nearest even):

| F (word) | Norm drift | Energy drift | T change | Pass |
|---|---|---|---|---|
| 16 (18) | 1.7e-3 | 7.1e-3 | 1.5e-3 | no |
| 18 (20) | 2.7e-4 | 1.0e-3 | 4.2e-4 | no |
| 20 (22) | 1.3e-4 | 1.9e-4 | 9.0e-5 | no (norm 1.3e-4 vs limit 1e-4) |
| 22 (24) | 8.5e-6 | 3.1e-6 | 6.9e-6 | yes |
| 24 (26) | 2.6e-6 | 2.6e-7 | 1.1e-6 | yes |

Floating point:

| Format | Design | Norm drift | Energy drift | T change | Pass |
|---|---|---|---|---|---|
| float32 | 4mult | 2.8e-5 | 1.6e-5 | 6.3e-5 | yes |
| float32 | 3mult | 2.6e-5 | 1.6e-5 | 7.0e-5 | yes |
| float16 | 4mult | 1.05 | 1.2 | 1.2 | no |
| float16 | 3mult | 1.35 | 2.2 | 1.9 | no |
| bfloat16 | 4mult | 1.4e11 | 1.8e13 | 2.1e11 | no |
| bfloat16 | 3mult | 1.6e22 | 3.7e24 | 2.5e22 | no |

**Findings (1D)** (single runs; see the robustness study below before drawing a threshold)

1. Errors fall by roughly 1.5× to 4× per added bit, but not smoothly.
2. Two separate error sources, each isolated by a float64 run that applies only that error (reviewer's experiments):
   - *Stored phase magnitude.* A phase factor rounded to F bits no longer has magnitude exactly 1. The same factor multiplies the same grid point or mode at every step, so its magnitude error compounds over 8000 steps. Rounding only the phase factors reproduces the fixed-point norm drift: 3.0e-3 at F = 18 (fixed point 2.8e-3), 1.3e-4 at F = 20 (1.6e-4), 3.8e-4 at F = 22 (4.0e-4), 2.75e-5 at F = 24 (2.7e-5). The magnitude error alone gives all of that norm drift; the angle error alone gives none (1e-12), but it does change the tunneling probability (1.6e-5 at F = 24, about 20% of the total there).
   - *Rounding psi to the word grid.* Five roundings per grid point per step: three product roundings, plus two re-quantisations of the transform output at the kinetic and second-potential multiplier inputs (the first potential input arrives already on the grid). Each adds an error of about half an LSB whatever the size of psi there. This is what remains with the 30-fractional-bit phase; rounding only psi reproduces those rows (2.5e-4 at F = 18, 9.9e-5 at F = 20, 1.1e-5 at F = 22, 3.8e-6 at F = 24). Between 30% and 63% of it comes from the input re-quantisation, depending on F. A random-walk estimate, sqrt(steps × sum of LSB² × dx / 3), matches within 1× to 3×.
   - Which one dominates depends on F. At F = 16 the two series are equal (1.68e-3 vs 1.66e-3), so widening the phase does not help there: rounding only the phase gives 1.2e-3 and rounding only psi gives 1.5e-3, which are comparable. At F = 22 and 24 with a same-width phase, the stored phase dominates.
3. Results are not monotonic in F (same-width F = 22 is worse than F = 20). The quantity that matters is the average of (|stored phase| − 1) over the roughly 30 occupied modes, weighted by their occupation; it is about −1.2e-8 at F = 22 and +3e-9 at F = 20, effectively random in F. A model built on it predicts the norm drift within about 2× and predicts F = 22 worse than F = 20. Picking, for each phase factor, the neighbouring grid value closest to magnitude 1 did not help.
4. Rounding mode (single runs): truncation is much worse at F ≤ 16 (norm drift 4.1e-2 vs 1.7e-3 at F = 16; overflow and a 76× norm error at F = 8) because its error always has the same sign. Above that the picture is mixed: at F = 18 truncation has the lowest norm drift (6.2e-4 vs 2.8e-3), while its error against float64 (l2) is about 5× larger at F = 20 to 24. Half up and nearest even agree closely from F = 16 up, and differ at F = 8 and 10.
5. Overflow (tested at F = 16): with the planned scaling nothing overflows, so wrap and saturate give identical results. With the scale raised 4× on purpose both fail: saturate 6797 overflow events, norm drift 0.68; wrap 258 events, norm drift 0.72 and energy drift 21×. Raising the scale 2× caused no overflow and slightly lower error (norm 1.25e-3 vs 1.68e-3), as expected from using one more bit. The only other overflows were at F = 8 (1D truncate, and 2D).
6. Design: in fixed point the 3mult run is bit-identical to the 4mult run, by construction (exact integer products, one rounding at the end). In floating point the two differ slightly (float32: 2.6e-5 vs 2.8e-5 norm drift) because every operation rounds.
7. float32 passes with about the same accuracy as F = 24 fixed point. float16 and bfloat16 fail decisively: with 11 or 8 significand bits the phase factors are far from magnitude 1, and bfloat16 grows without bound.

### Robustness study (`results/phase4_1d_robustness.csv`, summary in `results/phase4_1d_robustness_summary.csv`)

Near the threshold a single run cannot settle pass or fail, because the result depends on how particular phase values round. Each configuration was therefore run on 8 versions of the 1D experiment: baseline, dt = 0.004, dt = 0.006, x0 = 61, k0 = 1.98, k0 = 2.02, 1899 grid points, 2099 grid points. Each version has its own float64 reference. 34 configurations × 8 = 272 runs, nearest even unless stated. "Worst / limit" is the worst metric over the 8 runs divided by its limit (below 1 is inside).

| psi word (F) | Phase word | Passes | Worst / limit |
|---|---|---|---|
| 20 (18) | 20, same | 0/8 | 40 |
| 22 (20) | 22, same | 0/8 | 21 |
| 23 (21) | 23, same | 0/8 | 5.5 |
| 24 (22) | 24, same | 2/8 | 4.0 |
| 25 (23) | 25, same | 8/8 | 0.70 |
| 26 (24) | 26, same | 7/8 | 1.43 (fails at dt = 0.004) |
| 21 (19) | 25 | 4/8 | 1.5 |
| 22 (20) | 26 | 6/8 | 1.2 |
| 23 (21) | 27 | 8/8 | 0.53 |
| 24 (22) | 28 | 8/8 | 0.37 |
| 25 (23) | 29 | 8/8 | 0.11 |
| 26 (24) | 30 | 8/8 | 0.07 |
| 22 (20) | 32 | 7/8 | 1.3 |
| 23 (21) | 32 | 8/8 | 0.52 |
| 24 (22) | 32 | 8/8 | 0.24 |
| 23 (21) | 32, truncate | 7/8 | 1.02 |
| 24 (22) | 32, truncate | 8/8 | 0.25 |
| 23 (21) | 27, half up | 8/8 | 0.53 |
| 23 (21) | 27, truncate | 6/8 | 1.72 (fails at dt = 0.004 and k0 = 2.02) |
| 24 (22) | 28, half up | 8/8 | 0.29 |
| 24 (22) | 28, truncate | 8/8 | 0.22 |
| 25 (23) | 25, same, half up | 8/8 | 0.74 |
| 25 (23) | 25, same, truncate | 8/8 | 0.78 |

The table leaves out some of the 34 configurations; all of them are in `results/phase4_1d_robustness_summary.csv`.

What the paper may claim from this:

- With a same-width phase, passing is a matter of luck up to at least 26 bits: the 25-bit word passes all 8 but the 26-bit word fails one. No same-width design here can be called safe at these limits.
- With the phase 4 bits wider than psi, every word of 23 bits or more passes all 8 runs, with a margin that grows steadily with word size. Making the phase wider than that (32 bits) changes little: the remaining error is psi rounding.
- So the smallest robust configuration found is a 23-bit psi word with a 27-bit phase. Half up does as well as nearest even there (8/8, 0.53). With truncation 23×27 fails 2 of the 8 runs and 24×28 passes all 8, so truncation needs one more bit.
- The 25×25 design passes all 8 runs with every rounding mode (0.70 to 0.78 of the limit). It is still not called robust here, because its neighbours fail (24×24 passes 2 of 8 and 26×26 fails one), which is the sign of a lucky size. Whether 23×27 or 25×25 is cheaper is a hardware question for Phase 6.
- These thresholds are for this problem: 8000 steps and these limits.

Limits of this study, to state in the paper:

- Only the multiplier is quantised. The sine transform and FFT run in float64; a fixed-point transform would add error.
- The power-of-two scales come from the float64 run's peak, which real hardware would have to know in advance or estimate.
- The word format has one integer bit so that a phase of exactly 1 fits. Since psi is scaled to peak below 1, psi itself wastes that bit; a psi-only format without it would save one bit (the reviewer confirmed F = 20 at double scale equals F = 21).
- "Tunneling change" includes the effect of norm drift.

### 2D double slit (`results/phase4_2d.csv`, 21 runs, `results/phase4_2d_screen.csv`, figure `results/phase4_2d_wordsize.png`)

Scales from the float64 run: psi peak 0.63 after scaling at the potential step; no overflow except at F = 8.

| Configuration | Norm drift | Energy drift | Spacing change | Contrast change | Pass |
|---|---|---|---|---|---|
| fixed F = 8 (10-bit) | 25 | 37 | no fringes found | | no |
| fixed F = 10 (12-bit) | 1.2 | 2.8 | 0.28 | 1.05 | no |
| fixed F = 12 (14-bit) | 0.47 | 2.3 | 0.27 | 3.5e-2 | no |
| fixed F = 16 (18-bit) | 1.1e-2 | 3.8e-2 | 2.7e-3 | 3.7e-4 | no |
| fixed F = 20 (22-bit) | 1.3e-5 | 1.5e-4 | 1.7e-4 | 1.7e-5 | yes |
| fixed F = 21 (23-bit), 27-bit phase word | 9.0e-6 | 5.1e-5 | 3.0e-5 | 1.1e-5 | yes |
| fixed F = 22 (24-bit), 28-bit phase word | 1.3e-5 | 2.3e-5 | 1.4e-5 | 6.0e-6 | yes |
| fixed F = 22 (24-bit) | 8.1e-5 | 7.1e-5 | 2.9e-5 | 1.1e-6 | yes |
| fixed F = 22, 32-bit phase word | 5.2e-6 | 1.6e-5 | 1.4e-5 | 6.0e-6 | yes |
| fixed F = 24 (26-bit) | 1.3e-5 | 1.4e-5 | 3.3e-7 | 4.7e-7 | yes |
| fixed F = 24, 32-bit phase word | 1.6e-6 | 6.5e-7 | 4.6e-6 | 1.3e-7 | yes |
| fixed F = 16, truncate | 3.7e-2 | 3.0e-2 | 4.7e-5 | 5.4e-4 | no |
| fixed F = 16, half up | 1.1e-2 | 3.9e-2 | 2.3e-4 | 4.3e-5 | no |
| fixed F = 16, 3mult | identical to 4mult | | | | no |
| float32, 4mult | 1.2e-5 | 1.2e-5 | 3.5e-7 | 6.5e-7 | yes |
| float32, 3mult | 1.1e-5 | 1.1e-5 | 1.8e-6 | 5.5e-9 | yes |
| float16, 4mult | 0.29 | 0.29 | 7.4e-3 | 2.3e-2 | no |
| float16, 3mult | 0.26 | 0.27 | 3.5e-3 | 2.6e-2 | no |
| bfloat16, 4mult | 38 | 42 | 0.17 | 0.15 | no |
| bfloat16, 3mult | 92 | 199 | 0.90 | 0.98 | no |

All rounding modes use saturate; nearest even unless stated. Overflow was swept in 1D only.

**Findings (2D)** (single runs)

1. Same ordering as 1D: float32 passes, float16 and bfloat16 fail, and fixed point fails at 18 bits and passes at 22, 24 and 26 bits. The threshold lies somewhere between 18 and 22 bits; 20 was not run.
2. 2D is also non-monotonic near the threshold: the 24-bit same-width word (norm drift 8.1e-5) is worse than the 22-bit word (1.3e-5) and only 1.2× inside the limit.
3. The 22-bit same-width word passes in 2D but never in 1D (0 of 8). This is consistent with the step count: the 2D run has 2000 steps and the 1D run 8000, and in 1D the same configuration's norm drift is 3.2e-5 at step 2000 and 1.6e-4 at step 8000. The 2D run also differs in dt, grid, phase values and scale, so this is not proof.
4. Fringe geometry is more robust than conservation. At F = 16 the fringe spacing and contrast are within their limits (2.7e-3 and 3.7e-4), but norm drifts 1.1% and energy 3.8%, so the run fails. The interference pattern looks right before the conserved quantities are right.
5. Truncation at F = 16 has the largest norm drift (3.7e-2 vs 1.1e-2).
6. The fixed-point 3mult run is bit-identical to 4mult in 2D as well.

### Overall result of Phase 4

- Decisive: float16 and bfloat16 fail; fixed-point words of 20 bits or fewer fail; float32 passes.
- The 1D experiment (8000 steps) is the stricter one and sets the word size.
- A same-width phase cannot be called safe at any size tested (up to 26 bits).
- A phase 4 bits wider than psi is robust from a 23-bit psi word (23×27 multiplier), with nearest-even or half-up rounding. 24×28 has more margin (0.37 of the limit against 0.53).
- Both pass in 2D as well, far inside every limit (23×27: norm 9.0e-6, energy 5.1e-5; 24×28: norm 1.3e-5, energy 2.3e-5). The 2D check is a single run each.
- Hardware comparison (Phase 6): 23×27, 24×28 and 26×26, each in 4mult and 3mult, plus smaller sizes to show how cost grows. float32 hardware is outside the Verilog scope of this project.

Figures: `results/phase4_1d_wordsize.png`, `results/phase4_2d_wordsize.png`, `results/phase4_1d_robustness.png`.

## Phase 5: Verilog (`hw/`)

**Design**

- `booth_wallace_mult`: signed WA × WB multiplier. Radix-4 Booth recoding of the second operand (WB/2 partial products, WB sign-extended to an even width). A negative digit uses the inverted value in the partial product, and all the "+1" corrections share one extra row. Partial products are sign-extended to full width, which is simple but costs area compared with the usual sign-extension trick.
- Wallace tree: layers of 3:2 counters applied row-wise (a carry-save adder tree with Wallace grouping), down to two rows.
- Final adder: a block carry-lookahead adder: 4-bit lookahead blocks with the carry rippling between blocks. It is not a log-depth adder; its delay grows with width / 4.
- `round_sat`: one rounding (truncate, half up, nearest even from guard, sticky and LSB bits) and one overflow step (wrap or saturate).
- `complex_mult`: 4mult (four multipliers, one subtract, one add) or 3mult (three multipliers, three pre-adders of W + 1 or WC + 1 bits, two more adders). The pre-adders, the final add/subtract and the rounding increment use the Verilog `+` and `-` operators; only the multipliers are built by hand. No `*` is used anywhere.
- The wavefunction word (W) and phase word (WC) are separate parameters, so asymmetric multipliers such as 23×27 can be built.

**Verification**

- Test vectors come from the Python model (`scripts/export_vectors.py`): corner values, random values, and real (psi, phase) pairs from the tunneling run at both multiply sites. 3796 vectors per file.
- The testbench checks every output bit and must see every vector. A self-test file with one flipped bit must fail on exactly that vector.
- Icarus Verilog 12 on this PC (`hw/out/sim_icarus.csv`): 72 vector files (12 formats × 3 rounding modes × 2 overflow modes) × 2 designs = 144 runs, all PASS with 3796 of 3796 vectors; the 2 self-test runs FAIL on exactly 1 of 500, as intended. Formats (W×WC): 10×10, 12×12, 14×14, 18×18, 22×22, 24×24, 25×25, 26×26, 23×27, 24×28, 24×32, 26×32. The Verilog needed no fix.
- Python test suite: 83 tests pass.
- Before a simulator was available, an independent reviewer mirrored the Verilog text in Python and matched 83,080 vectors.
- Still to do: the same check in the Vivado 2023.1 simulator (`hw/tcl/sim.tcl`).

## Phase 8: visual demo (`demo/index.html`)

- One offline HTML file built by `scripts/build_demo.py` from recorded sweep frames; the page computes nothing itself.
- 1D scene: probability density for the reference and one chosen format, with the running total probability and the amount past the barrier.
- 2D scene: reference and chosen format side by side, plus the screen pattern. Each frame is shaded against the reference's peak in that frame (square-root scale), so brightness is comparable between the two panels but not between frames.
- Differences from the plan: the 2D frames hold |psi|² only, so there is no phase colouring; the 2D menu has only the formats whose frames were kept (10, 14, 18-bit words and the 23×27 design).

## Reproducibility of the error-source experiments

`scripts/phase4_error_sources.py` reruns the reviewer's one-error-at-a-time experiments and writes them to `results/phase4_error_sources.csv` and `results/phase4_norm_by_step.csv`. All values match the ones quoted in the Phase 4 findings. `scripts/phase6_report.py` is ready for the Vivado results; it was dry-run only on made-up numbers kept in `.tmp/phase6_dryrun` (never use those).
