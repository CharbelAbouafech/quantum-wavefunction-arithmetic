# Custom Arithmetic Hardware for Quantum Wavefunction Simulation: How Many Bits Does the Physics Need?

Charbel Abou Afech. ECE 621, Computer Arithmetic Design, California State University, Northridge. Fall 2026.

> Draft status (Dec 14). Text and accuracy results are complete. Section VI (hardware cost) waits for the Vivado runs; every place that needs a Vivado number is marked **[VIVADO]** and holds no number. Citation numbers follow `report/sources.md` and will be renumbered in order of appearance in the Word version.

## Abstract

A split-step Fourier solver for the time-dependent Schrödinger equation spends its arithmetic on one operation: multiplying each complex sample of the wavefunction by a stored phase factor of magnitude one. This paper asks how cheap that multiplier can be before the simulated physics goes wrong. Bit-exact software models of the multiplier are placed inside two simulations with known answers, tunneling through a barrier in one dimension (8000 time steps) and a double slit in two dimensions (2000 steps), and the results are judged by conservation of probability and energy, the tunneling probability, and the fringe spacing and contrast. Fixed-point words of 10 to 26 bits, three rounding modes, two overflow modes, three floating-point formats, and the four-multiplier and three-multiplier complex products are compared. Two error sources are separated: the stored phase factor no longer has magnitude exactly one after rounding, and its error compounds at every step; and the wavefunction is rounded to the word grid five times per step. Because the first depends on how particular values happen to round, a fixed-point design whose phase word is as wide as its data word passes or fails unpredictably up to at least 26 bits. Storing the phase 4 bits wider than the data largely removes that effect: a 23-bit data word with a 27-bit phase word passes all eight versions of the tunneling experiment (the baseline and seven perturbed ones) and the double-slit experiment. 16-bit floating-point formats fail and 32-bit floating point passes. The multiplier is implemented in Verilog from radix-4 Booth recoding, a Wallace tree and a carry-lookahead adder, and matches the software model bit for bit on 3796 vectors for each of 144 configurations. **[VIVADO: one sentence with the area, delay and power of the 23×27 design and the 4-multiplier versus 3-multiplier comparison.]**

Index terms: computer arithmetic, fixed-point arithmetic, word length, rounding, Booth multiplier, Wallace tree, complex multiplication, split-step Fourier method, Schrödinger equation, FPGA.

## I. Introduction

Simulating a quantum wavefunction on a grid is a standard workload in physics and chemistry, and the split-step Fourier method is one of its standard algorithms [1], [2], [4]. Between transforms, the method does nothing but multiply each complex grid value by a complex phase factor. In a hardware accelerator the word length of these multipliers is a central design choice: an array multiplier forms one partial-product bit for every pair of operand bits [14], so its size grows with both word lengths. The question is how short the words can be.

Related fields have measured it. Fixed-point word length has been studied for a split-step solver of the nonlinear Schrödinger equation in optical-fibre receivers [32], and such a solver has been built as an ASIC [33]. FPGA accelerators exist for quantum dynamics [24] and for quantum-circuit emulation [25]–[28], and the precision needed for circuit emulation has been analysed [25], [29], [30]. Reduced-precision number formats have been tested in a weather-model prototype [34]. This search found no such study for the linear time-dependent Schrödinger equation that judges the arithmetic by physical observables and also reports the hardware cost of the multiplier.

This paper makes the following contributions.

1. A bit-exact software model of a complex fixed-point multiplier (and of float16, bfloat16 and float32 multipliers), placed inside 1D and 2D split-step solvers so that every phase multiplication uses it.
2. A measurement of which word lengths, rounding modes, overflow modes and number formats keep five physical quantities within fixed limits, with the two dominant error sources separated by experiment.
3. Evidence that near the threshold a single run cannot decide pass or fail, and a robustness test over eight versions of the experiment (the baseline and seven perturbations) that can.
4. A measured design rule: with the phase factor stored 4 bits wider than the data, a 23-bit data word is enough for these problems, while equal-width designs are unreliable up to at least 26 bits.
5. A parameterised Verilog implementation (radix-4 Booth, Wallace tree, carry-lookahead adder; four- and three-multiplier complex products) verified bit for bit against the model, **[VIVADO: and its area, delay and power on a Zynq-7000 device.]**

## II. Background

### A. Split-step Fourier method

In units where ħ = m = 1, the equation is i ∂ψ/∂t = −½ ∇²ψ + Vψ. One Strang step [3] of length Δt is

ψ ← e^(−iVΔt/2) · F⁻¹[ e^(−i k² Δt/2) · F[ e^(−iVΔt/2) · ψ ] ],

where F is a Fourier transform (a sine transform for the hard-wall 1D box). The three exponentials are tables of unit-magnitude complex numbers that do not change during the run. Each step applies about three complex multiplications per grid point.

Two known properties of the method shaped the test problems. First, splitting methods for the Schrödinger equation have resonant time steps at which energy is no longer conserved although the norm still is, and a time-step limit proportional to the inverse square of the largest grid wavenumber avoids them [6]; a grid-dependent step limit for split-step methods was shown earlier for the nonlinear equation [5]. A first choice of grid and time step here (Δx = 0.05, Δt = 0.005) showed this behaviour, with 3.7% energy drift and a conserved norm, and was rejected. The solvers enforce Δt < 4π/k_max². Second, a Fourier method loses accuracy at discontinuities [8], [9]. A sharp-edged wall in the 2D problem let 5.5×10⁻⁶ of the probability through a closed wall; smoothing the wall edges over three cells reduced this to 1.0×10⁻¹⁰.

### B. Quantised rotations

Rounding a unit-magnitude number to a finite word gives a number whose magnitude is slightly off one. This is the coefficient-quantisation effect known from fixed-point FFTs [17] and from CORDIC rotators [21], [23], and it has been noted for quantum-circuit emulation [30]. What matters in a time-stepping solver is that the same stored factor multiplies the same grid point or mode at every step, so a magnitude error ε becomes (1+ε)ⁿ after n steps.

### C. Complex multiplication

The product (a+ib)(c+id) needs four real multiplications in the direct form. The three-multiplication form uses k₁ = c(a+b), k₂ = a(d−c), k₃ = b(c+d), with real part k₁−k₃ and imaginary part k₁+k₂; it trades one multiplier for three pre-adders and wider operands. Its floating-point accuracy is analysed in [15], and error bounds for the direct form are given in [16].

### D. Multiplier structure

The real multipliers use radix-4 Booth recoding [11], [12] to halve the number of partial products, a Wallace tree of 3:2 counters [13] to reduce them to two rows, and a carry-lookahead adder for the final sum [14].

## III. Method

### A. Test problems and reference

Table I. Test problems.

| | 1D tunneling | 2D double slit |
|---|---|---|
| Grid | 1999 points, Δx = 0.1, hard walls | 768 × 512, Δx = 0.2, periodic |
| Time step, steps | 0.005, 8000 | 0.01, 2000 |
| Initial state | Gaussian packet, k₀ = 2, σ = 5 | Gaussian packet, k₀ = 5 |
| Obstacle | barrier of height 2.5, width 1.0 | wall with two slits 6.0 apart |
| Observable | tunneling probability | fringe spacing and contrast on a screen |

The reference uses 64-bit floating point. Before any reduced-precision run, the reference was checked against theory: 1D norm drift 1.9×10⁻¹², box energy levels to 10⁻¹³ (exact by construction, so a check of the transform and not of the splitting), tunneling probability 0.3179 against 0.3191 from the textbook plane-wave transmission formula [10] averaged over the packet (0.37%, falling to 0.003% with Richardson extrapolation in Δx), and time-step error ratio 4.11 between Δt = 0.005 and 0.0025, as expected for a second-order method (4.72 between 0.01 and 0.005, where the step is not yet small enough). In 2D: norm drift 1.1×10⁻¹², one maximum with one slit open, and a fringe spacing within 4.9% of the path-difference prediction from the raw maxima (limit 5%). The raw maxima are pulled inward by the single-slit envelope; with the envelope divided out the agreement is about 1% (0.10% for the first fringe, 1.4% for the second, with the effective screen distance known to about 1.5%). The 2D reference is therefore validated less tightly than the 1D one, but the sweeps compare each format against the reference, not against theory.

### B. Arithmetic models

Fixed point. Signed two's complement with one sign bit, one integer bit and F fraction bits, so the word is W = F + 2 bits and covers [−2, 2). The data word W and the phase word W_c may differ. The four (or three) products are kept at full width, summed exactly, rounded once by dropping the phase's fraction bits, and then either wrapped or saturated to W bits. The rounding of the product is truncation, round half up, or round to nearest even [19]; this is the mode under test. Converting the wavefunction and the phase tables into the fixed-point format always uses round to nearest even. Each multiplication site (potential, kinetic) has a fixed power-of-two scale chosen so the largest value seen in the reference run lies in [0.5, 1).

Floating point. float16 and float32 [19] and bfloat16 [20], with every operation of the complex product rounded to the format (round to nearest even).

In fixed point the three-multiplier form gives the same bits as the four-multiplier form, because all products are exact integers and there is one rounding at the end. The two forms then differ only in hardware cost. In floating point they differ slightly, since every operation rounds; the accuracy of the three-multiplication form is analysed in [15].

### C. Pass limits

The limits were fixed before the sweeps: norm drift below 10⁻⁴ (largest deviation over the run), relative energy drift below 10⁻³, relative change of tunneling probability below 10⁻³, relative change of fringe spacing below 5×10⁻³, and change of fringe contrast below 5×10⁻³. A configuration passes only if every limit that applies is met.

### D. Robustness test

Each fixed-point configuration near the threshold was also run on eight versions of the 1D problem: the baseline, Δt = 0.004 and 0.006, the packet moved by one unit, k₀ = 1.98 and 2.02, and 1899 and 2099 grid points. Each version has its own 64-bit reference. The result is reported as the number of passes out of eight and as the worst metric divided by its limit.

### E. Scope

Only the multiplier is quantised; the transforms run in 64-bit floating point. A fixed-point transform would add its own error [17]. The scales are taken from the reference run, which a real system would have to know or estimate in advance.

## IV. Accuracy results

### A. Single runs

Table II. 1D tunneling, round to nearest even, saturate, phase word as wide as the data word.

| Word (bits) | Norm drift | Pass |
|---|---|---|
| 18 | 1.7×10⁻³ | no |
| 20 | 2.8×10⁻³ | no |
| 22 | 1.6×10⁻⁴ | no |
| 24 | 4.0×10⁻⁴ | no |
| 26 | 2.7×10⁻⁵ | yes |
| float32 | 2.8×10⁻⁵ | yes |
| float16 | about 1 | no |
| bfloat16 | above 10¹¹ | no |

Table III. 2D double slit, same settings.

| Word (bits) | Norm drift | Pass |
|---|---|---|
| 10 | 25 (overflow, no fringes) | no |
| 14 | 0.47 | no |
| 18 | 1.1×10⁻² | no |
| 22 | 1.3×10⁻⁵ | yes |
| 24 | 8.1×10⁻⁵ | yes |
| 26 | 1.3×10⁻⁵ | yes |
| float32 | 1.2×10⁻⁵ | yes |
| float16 | 0.29 | no |
| bfloat16 | 38 | no |

Errors fall by about 2× per added bit on average (1.7× per bit in 1D from 18 to 26 bits, 2.4× in 2D from 14 to 26), but not smoothly: in 1D the 20-bit word is worse than the 18-bit word, and in both problems the 24-bit word is worse than the 22-bit word. The 1D problem is the stricter one. This is consistent with its 8000 steps against 2000: in 1D the 22-bit word's norm drift is 3.2×10⁻⁵ at step 2000 and 1.6×10⁻⁴ at step 8000. The two problems also differ in time step, grid and scaling, so the step count is not proven to be the cause. In 2D the threshold lies between 18 and 22 bits; 20 bits was not run.

In the 2D problem the 18-bit word keeps the fringe spacing and contrast inside their limits (changes of 2.7×10⁻³ and 3.7×10⁻⁴) while the norm is off by 1.1% and the energy by 3.8%. The picture looks right before the conserved quantities are right, so a visual check of the interference pattern is not a sufficient test.

### B. Two error sources

Each source was isolated by a 64-bit run that applies only that error.

Stored phase magnitude. Rounding only the phase tables reproduces the fixed-point norm drift at equal widths: 3.0×10⁻³ at 20 bits (fixed point 2.8×10⁻³), 1.3×10⁻⁴ at 22 bits (1.6×10⁻⁴), 3.8×10⁻⁴ at 24 bits (4.0×10⁻⁴) and 2.75×10⁻⁵ at 26 bits (2.7×10⁻⁵). The magnitude error alone accounts for it; the angle error alone leaves the norm at 10⁻¹² but still moves the tunneling probability (by 1.6×10⁻⁵ at 26 bits, about a fifth of the total change there). The net effect depends on the occupation-weighted average of (|stored factor| − 1) over the roughly 30 occupied modes, which is −1.2×10⁻⁸ at 24 bits and +3×10⁻⁹ at 22 bits. Its size and sign vary irregularly with the word length, which is consistent with the non-monotonic results; a model built on this average predicts the norm drift within about a factor of 2. Choosing, for each stored factor, the neighbouring grid value closest to unit magnitude did not help.

Data rounding. With the phase stored at 32 bits, what remains is the rounding of the wavefunction to the word grid. This happens five times per grid point per step: three product roundings, and two re-quantisations where the 64-bit transform output re-enters the multiplier. Rounding only the data gives 2.5×10⁻⁴ at 20 bits, 9.9×10⁻⁵ at 22, 1.1×10⁻⁵ at 24 and 3.8×10⁻⁶ at 26, within a factor of about 1.5 of the fixed-point runs with a 32-bit phase (2.7×10⁻⁴, 1.3×10⁻⁴, 8.5×10⁻⁶, 2.6×10⁻⁶). About half of it comes from the re-quantisation, which a fixed-point transform would replace with its own rounding. A random-walk estimate agrees within a factor of 1 to 3. On average this source falls about 4× per two bits, as rounding noise should, though the individual steps range from 2× to 15×.

### C. Robustness

Table IV. 1D tunneling over eight versions of the experiment, the baseline and seven perturbations (round to nearest even unless stated).

| Data word | Phase word | Passes | Worst / limit |
|---|---|---|---|
| 22 | 22 | 0/8 | 21 |
| 23 | 23 | 0/8 | 5.5 |
| 24 | 24 | 2/8 | 4.0 |
| 25 | 25 | 8/8 | 0.70 |
| 26 | 26 | 7/8 | 1.43 |
| 22 | 26 | 6/8 | 1.2 |
| 23 | 27 | 8/8 | 0.53 |
| 24 | 28 | 8/8 | 0.37 |
| 25 | 29 | 8/8 | 0.11 |
| 26 | 30 | 8/8 | 0.07 |
| 23 | 32 | 8/8 | 0.52 |
| 24 | 32 | 8/8 | 0.24 |
| 23 | 32, truncation | 7/8 | 1.02 |
| 24 | 32, truncation | 8/8 | 0.25 |

With equal widths, passing is a matter of luck up to at least 26 bits: the 25-bit word passes all eight runs but the 26-bit word fails at Δt = 0.004. With the phase 4 bits wider, every data word of 23 bits or more passes all eight runs and the margin grows steadily with the word. A 32-bit phase gives a similar result to a phase 4 bits wider (0.52 against 0.53 at 23 bits, 0.24 against 0.37 at 24 bits), so 4 extra bits largely remove the phase-magnitude error and the data rounding is most of what is left. Below 23 bits the wider phase is not enough: 22×26 passes 6 of 8 and 21×25 passes 4 of 8. Fig. 3 (`results/phase4_1d_robustness.png`) shows this.

The 23×27 and 24×28 designs also pass the 2D problem (norm drift 9.0×10⁻⁶ and 1.3×10⁻⁵, energy drift 5.1×10⁻⁵ and 2.3×10⁻⁵; one run each).

### D. Rounding mode, overflow and multiplier form

Rounding mode. Truncation is far worse at small words (norm drift 4.1×10⁻² against 1.7×10⁻³ at 18 bits in 1D) because its error has one sign [14], [17]. Between those sizes and the threshold the picture is mixed: at 20 bits truncation has the lowest norm drift of the three modes (6.2×10⁻⁴ against 2.8×10⁻³), while its error against the reference wavefunction is about 5× larger at 22 to 26 bits. At the threshold the difference is about one bit: with a wide phase, truncation needs a 24-bit data word where round to nearest even needs 23. Round half up and round to nearest even agree closely from 18 bits up.

Overflow. Wrap and saturate were compared at 18 bits in 1D. With the planned scaling nothing overflows and the two give identical results. No run at 14 bits or above recorded an overflow in either problem (all used saturation), so saturation logic was never exercised in normal operation. When the scale is deliberately raised 4×, both fail: saturation clips 6797 values (norm drift 0.68, energy drift 0.66), and wrapping affects only 258 values but does more damage to the energy (norm drift 0.72, energy drift 21).

Multiplier form. In fixed point the choice between three and four multipliers cannot affect accuracy (Section III-B); the 18-bit runs confirm identical results. In float32 the two differ slightly (norm drift 2.6×10⁻⁵ for three multiplications against 2.8×10⁻⁵ for four in 1D).

Floating point. float32 passes both problems with about the accuracy of the 26-bit fixed-point word. float16 and bfloat16 fail decisively: with 11 or 8 significand bits the phase factors are far from unit magnitude. bfloat16 does not merely lose accuracy; its norm grows without bound. This is specific to long unitary time stepping and says nothing about other uses of these formats [20]; bfloat16 also failed in a shallow-water model [34].

## V. Hardware design and verification

The complex multiplier `complex_mult` has parameters for the data word W, the phase word W_c, the form (4 or 3 multipliers), the rounding mode and the overflow mode.

- `booth_wallace_mult`: signed W_a × W_b multiplier. The second operand is recoded in radix 4, giving ⌈W_b/2⌉ partial products. A negative digit uses the inverted multiple, and the "+1" corrections are collected in one extra row. Every partial product is sign-extended to the full width, which is simple but costs area compared with the usual sign-extension reduction. The rows are reduced by layers of 3:2 counters to two rows.
- `cla_adder`: 4-bit lookahead blocks with the carry rippling between blocks. This is a block carry-lookahead adder, not a logarithmic-depth one.
- `round_sat`: one rounding step from the guard, sticky and least significant bits, then wrap or saturate.
- The pre-adders of the three-multiplier form, the final add and subtract, and the rounding increment use the Verilog `+` and `−` operators. No `*` operator is used.

Verification. Test vectors are generated by the software model: corner values, random values, and real (data, phase) pairs taken from the tunneling run at both multiplication sites, 3796 per configuration. A self-checking testbench compares every output bit, and the run script accepts a pass only if the reported count equals the number of vectors in the file. It was run in Icarus Verilog (version 12) for 12 word-size pairs from 10×10 to 26×32, three rounding modes, two overflow modes and both forms: 144 runs, all matching on all 3796 vectors. A control file with one flipped bit is reported as exactly one failure, which shows that the testbench detects errors. **[VIVADO: the same check in the Vivado 2023.1 simulator.]**

## VI. Hardware cost

**[VIVADO: this section needs the synthesis results.]** Planned content, with no numbers until the runs come back:

- Setup: Vivado 2023.1, device xc7z010clg400-1 (Zynq-7000) [39], out-of-context synthesis followed by placement and routing, DSP blocks disabled so that the hand-built multipliers are mapped to look-up tables [37], [38], registered inputs and outputs, 3 ns clock constraint; delay reported as period minus worst slack; vectorless power estimate.
- Table V: LUTs, flip-flops, delay and power after routing for ten word-size pairs (10×10, 12×12, 14×14, 18×18, 22×22, 23×27, 24×28, 25×25, 26×26, 24×32), four- and three-multiplier forms.
- Table VI: cost of the rounding and overflow modes at 18×18, four-multiplier form.
- Fig. 4: accuracy (worst / limit from Table IV) against LUTs, the central trade-off figure.
- Questions to answer from the data: what the 23×27 design costs against 25×25 (which also passed all eight runs, and has almost the same operand-bit product, 625 against 621), 26×26 and 24×32; whether widening the phase, which is the Booth-recoded operand and so adds partial-product rows, is cheaper than widening both words; whether the three-multiplier form saves area on this device once its pre-adders and wider operands are counted; what nearest-even rounding and saturation cost.
- Caveat to state: the synthesis tool re-optimises the logic, so the mapped circuit need not keep the Booth and Wallace structure literally.

## VII. Discussion

The result that most affects a hardware design is the split between the two error sources. The data-rounding error behaves like noise and falls predictably with the word length. The phase-magnitude error does not: it depends on a signed average of rounding residues that changes unpredictably with the word length, the time step and the grid. A designer who tests one configuration at equal widths can therefore be misled in either direction. Widening the phase word targets the unpredictable source directly. Whether it is also the cheaper fix in hardware is a question for Section VI. Keeping coefficients at a different precision from the data is common practice [17], [35]; the contribution here is the measured threshold for this class of solver.

The thresholds are specific to these problems and limits. The phase-magnitude error grows with the number of steps, so a longer run needs a wider phase. The integer bit of the data word is used only so that a phase of exactly one fits; since the data is scaled below one, a data-only format without it would save one bit.

Limitations: the transforms are not quantised; the scales use knowledge from the reference run; the 2D robustness of the final designs rests on single runs; **[VIVADO: and the hardware numbers are for one FPGA family with DSP blocks disabled.]**

## VIII. Conclusion

For a split-step Schrödinger solver, a fixed-point complex multiplier with a 23-bit data word and a 27-bit phase word kept probability, energy, the tunneling probability and the interference pattern within the chosen limits in every test, including the baseline and seven perturbed versions of an 8000-step run. Equal-width designs were unreliable up to at least 26 bits because of the compounding magnitude error of the stored phase factors. 16-bit floating-point formats failed and 32-bit floating point passed. Round to nearest even is worth about one bit over truncation at the threshold, and saturation was never needed with the scaling used. Since the three- and four-multiplier forms give identical bits in fixed point, the choice between them rests on hardware cost alone. **[VIVADO: closing sentence on cost.]**

## References

As listed in `report/sources.md`: [1]–[7], [8]–[9], [10], [11]–[14], [15]–[16], [17], [19], [20], [21], [23], [24]–[30], [32]–[35], [37]–[39]. Not cited in this draft: [7], [18], [22], [31], [36].

## Figures

- Fig. 1: `results/phase1_tunneling.png` and `results/phase2_double_slit.png` (the two test problems).
- Fig. 2: `results/phase4_1d_wordsize.png` and `results/phase4_2d_wordsize.png` (single runs).
- Fig. 3: `results/phase4_1d_robustness.png`.
- Fig. 4: accuracy against LUTs **[VIVADO]**.
- Fig. 5: `results/hw_block_diagram.png` (hardware block diagram, Section V; made by `scripts/block_diagram.py`).

## Provenance of numbers not in a results file

- The phase-only, magnitude-only, angle-only and data-only runs are in `results/phase4_error_sources.csv`, and the step-2000 norm drift is in `results/phase4_norm_by_step.csv` (both from `scripts/phase4_error_sources.py`).
- Still from one-off experiments recorded only in `report/notes.md`: the 3.7% energy drift of the rejected first configuration, the 5.5×10⁻⁶ sharp-wall leakage, the Richardson value, the occupation-weighted averages and the random-walk agreement. Mark these as supplementary or drop them if space is short.
- Section VI will be filled by `scripts/phase6_report.py` from `hw/out/synth_results.csv`.
