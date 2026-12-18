# Sources for related work and references

## How the search was done (2026-12-14)

- Web search for each topic, then each candidate was opened. Bibliographic data (title, authors, venue, volume, pages, year, DOI) was confirmed from one of: the Crossref DOI registry record (`api.crossref.org/works/<DOI>`, the metadata behind the DOI landing page), the arXiv abstract page, the author's or publisher's page, or the official AMD documentation portal. Many publisher pages (SIAM, AMS, Elsevier, IEEE Xplore, Springer) refused automated access, so Crossref was used for those DOIs.
- For most papers only the abstract or metadata was read, not the full text. Summaries are limited to what the abstract or record shows, plus the well-established content of classic papers. Anything that depends on the full text (theorem numbers, section numbers, exact constants) must be checked in the paper before it is cited for that detail.
- Queries contained only technical terms.

---

## Verified sources

### 1. Split-step / split-operator Fourier method, and its time-step instabilities

**[1]** M. D. Feit, J. A. Fleck Jr., and A. Steiger, "Solution of the Schrödinger equation by a spectral method," *J. Comput. Phys.*, vol. 47, no. 3, pp. 412–433, 1982, doi: 10.1016/0021-9991(82)90091-2.
URL opened: https://api.crossref.org/works/10.1016/0021-9991(82)90091-2
Summary: Introduces split-operator FFT propagation of the time-dependent Schrödinger equation and uses the propagated packet's time signal to get eigenvalues and eigenfunctions.
Use in paper: original reference for the split-step Fourier method used by the solver.

**[2]** D. Kosloff and R. Kosloff, "A Fourier method solution for the time dependent Schrödinger equation as a tool in molecular dynamics," *J. Comput. Phys.*, vol. 52, no. 1, pp. 35–53, 1983, doi: 10.1016/0021-9991(83)90015-3.
URL opened: https://api.crossref.org/works/10.1016/0021-9991(83)90015-3
Summary: Early, widely cited Fourier (pseudo-spectral) grid method for wave-packet dynamics, applying the kinetic operator through the FFT.
Use in paper: second standard reference for Fourier-grid wave-packet propagation.

**[3]** G. Strang, "On the construction and comparison of difference schemes," *SIAM J. Numer. Anal.*, vol. 5, no. 3, pp. 506–517, 1968, doi: 10.1137/0705041.
URL opened: https://api.crossref.org/works/10.1137/0705041
Summary: Origin of the symmetric half-step / full-step / half-step operator splitting that is second-order accurate, now called Strang splitting.
Use in paper: source for Strang splitting and its second-order convergence (the error ratio near 4 when dt is halved).

**[4]** C. Leforestier, R. H. Bisseling, C. Cerjan, M. D. Feit, R. Friesner, A. Guldberg, A. Hammerich, G. Jolicard, W. Karrlein, H.-D. Meyer, N. Lipkin, O. Roncero, and R. Kosloff, "A comparison of different propagation schemes for the time dependent Schrödinger equation," *J. Comput. Phys.*, vol. 94, no. 1, pp. 59–80, 1991, doi: 10.1016/0021-9991(91)90137-A.
URL opened: https://api.crossref.org/works/10.1016/0021-9991(91)90137-A
Summary: Joint benchmark by several groups comparing split-operator, Chebyshev, Lanczos and other TDSE propagators on common test problems.
Use in paper: justifies the choice of split-operator propagation and places its accuracy among alternatives.

**[5]** J. A. C. Weideman and B. M. Herbst, "Split-step methods for the solution of the nonlinear Schrödinger equation," *SIAM J. Numer. Anal.*, vol. 23, no. 3, pp. 485–507, 1986, doi: 10.1137/0723033.
URL opened: https://api.crossref.org/works/10.1137/0723033 (content as described in later preprints found in search, e.g. arXiv:1208.0578)
Summary: Classic analysis of spectral and finite-difference split-step schemes; its von Neumann analysis shows the split-step method can become unstable when the time step exceeds a grid-dependent threshold (for the nonlinear equation on a plane-wave background).
Use in paper: prior evidence that split-step methods have a grid-dependent time-step limit.

**[6]** E. Faou and T. Jézéquel, "Resonant time steps and instabilities in the numerical integration of Schrödinger equations," *Differential Integral Equations*, vol. 28, no. 3/4, pp. 221–238, 2015, doi: 10.57262/die/1423055225. Preprint: arXiv:1311.2099.
URLs opened: https://api.crossref.org/works/10.57262/die/1423055225 ; https://arxiv.org/abs/1311.2099 ; https://ar5iv.arxiv.org/html/1311.2099
Summary: Proves that splitting methods for the linear and cubic Schrödinger equations show strong instabilities that break energy conservation at resonant time steps. For the fully discrete method, a CFL-type condition of the form tau*K^2 < C (K the largest grid frequency) removes the small-divisor resonances, and an example shows that violating it causes drift in a higher norm while the L2 norm is conserved.
Use in paper: main citation for the "time step resonance limit" in Phase 1. The constant depends on how they scale the Laplacian and tau; check it against dt < 4*pi/k_max^2 before claiming exact agreement.

**[7]** A. Debussche and E. Faou, "Modified energy for split-step methods applied to the linear Schrödinger equation," *SIAM J. Numer. Anal.*, vol. 47, no. 5, pp. 3705–3719, 2009, doi: 10.1137/080744578. Preprint: arXiv:0901.1190.
URLs opened: https://api.crossref.org/works/10.1137/080744578 ; https://arxiv.org/abs/0901.1190
Summary: Shows that a split-step scheme for the linear Schrödinger equation, with the Laplacian step done by the midpoint rule, exactly solves a modified equation and conserves a modified energy that is close to the true energy for smooth solutions.
Use in paper: background on energy behaviour of split-step schemes. Note its Laplacian step differs from the exact exponential used here.

### 2. Pseudo-spectral methods and non-smooth potentials

**[8]** L. N. Trefethen, *Spectral Methods in MATLAB*. Philadelphia, PA, USA: SIAM, 2000, doi: 10.1137/1.9780898719598.
URL opened: https://api.crossref.org/works/10.1137/1.9780898719598
Summary: Standard short textbook on Fourier and Chebyshev spectral collocation, including how the smoothness of a function sets the convergence rate of its spectral approximation.
Use in paper: textbook source that spectral accuracy relies on smoothness and is lost for discontinuous data, and that Fourier differentiation is global (non-local). Cite the specific chapter after checking the book.

**[9]** D. Gottlieb and C.-W. Shu, "On the Gibbs phenomenon and its resolution," *SIAM Rev.*, vol. 39, no. 4, pp. 644–668, 1997, doi: 10.1137/S0036144596301390.
URL opened: https://api.crossref.org/works/10.1137/S0036144596301390
Summary: Review of how spectral approximations of discontinuous functions suffer Gibbs oscillations and loss of accuracy, and of ways to recover accuracy.
Use in paper: supports the explanation that a sharp-edged wall is poorly represented by a Fourier method and that smoothing the edges restores accuracy.

### 3. Textbook quantum mechanics

**[10]** D. J. Griffiths and D. F. Schroeter, *Introduction to Quantum Mechanics*, 3rd ed. Cambridge, U.K.: Cambridge Univ. Press, 2018, doi: 10.1017/9781316995433.
URL opened: https://api.crossref.org/works/10.1017/9781316995433
Summary: Standard undergraduate quantum mechanics text, including scattering from one-dimensional potentials and transmission through finite barriers.
Use in paper: source for the rectangular-barrier transmission coefficient T(E). Only the bibliographic record was confirmed; find the exact section or problem number in the book. No verified source for the double-slit fringe condition was found (see "Not verified").

### 4. Computer arithmetic

**[11]** A. D. Booth, "A signed binary multiplication technique," *Q. J. Mech. Appl. Math.*, vol. 4, no. 2, pp. 236–240, 1951, doi: 10.1093/qjmam/4.2.236.
URL opened: https://api.crossref.org/works/10.1093/qjmam/4.2.236
Summary: Original recoding method for multiplying signed two's-complement numbers by scanning pairs of multiplier bits.
Use in paper: origin of Booth recoding.

**[12]** O. L. MacSorley, "High-speed arithmetic in binary computers," *Proc. IRE*, vol. 49, no. 1, pp. 67–91, 1961, doi: 10.1109/JRPROC.1961.287779.
URL opened: https://api.crossref.org/works/10.1109/JRPROC.1961.287779
Summary: Survey of fast adder and multiplier techniques of its time; usually cited as the source of modified (radix-4) Booth recoding.
Use in paper: radix-4 Booth recoding, which halves the number of partial products. Crossref lists the author as "O. Macsorley"; check the middle initial in the paper.

**[13]** C. S. Wallace, "A suggestion for a fast multiplier," *IEEE Trans. Electron. Comput.*, vol. EC-13, no. 1, pp. 14–17, 1964, doi: 10.1109/PGEC.1964.263830.
URL opened: https://api.crossref.org/works/10.1109/PGEC.1964.263830
Summary: Proposes reducing partial products with a tree of carry-save (3:2) adders, giving logarithmic-depth reduction before one carry-propagate addition.
Use in paper: origin of the Wallace tree in `booth_wallace_mult`.

**[14]** M. D. Ercegovac and T. Lang, *Digital Arithmetic*. San Francisco, CA, USA: Morgan Kaufmann, 2004.
URL opened: https://web.cs.ucla.edu/digital_arithmetic/index.html (authors' book page)
Summary: Comprehensive textbook on number systems, adders including carry-lookahead, multipliers with recoding and reduction trees, and rounding.
Use in paper: general textbook reference for carry-lookahead adders, Booth/Wallace multipliers and rounding hardware. Library catalogues give 2003 or 2004; the ISBN (978-1-55860-798-9) was seen only in a search result.

### 5. Complex multiplication with three real multiplications

**[15]** N. J. Higham, "Stability of a method for multiplying complex matrices with three real matrix multiplications," *SIAM J. Matrix Anal. Appl.*, vol. 13, no. 3, pp. 681–687, 1992, doi: 10.1137/0613043.
URL opened: https://api.crossref.org/works/10.1137/0613043
Summary: Floating-point error analysis of the three-multiplication (3M) complex product, which is known to be less accurate than the usual four-multiplication product, mainly in the imaginary part.
Use in paper: prior accuracy analysis of the 3-multiplier design; explains why the float32 3mult and 4mult runs differ slightly. Only the record was opened; confirm the exact statement in the paper before quoting it.

**[16]** R. P. Brent, C. Percival, and P. Zimmermann, "Error bounds on complex floating-point multiplication," *Math. Comp.*, vol. 76, pp. 1469–1481, 2007, doi: 10.1090/S0025-5718-07-01931-X.
URL opened: https://maths-people.anu.edu.au/~brent/pub/pub221.html (author's page; DOI seen in the AMS search result, whose page refused automated access)
Summary: Proves a tight relative error bound of sqrt(5) times the unit roundoff for the conventional complex product in floating point; the extended report (INRIA RR-6068, Dec. 2006) also covers Karatsuba-style multiplication.
Use in paper: reference error bound for complex multiplication in float32/float16; the report supports discussion of the 3-multiplication variant.

### 6. Finite word length, rounding, floating-point formats

**[17]** A. V. Oppenheim and C. J. Weinstein, "Effects of finite register length in digital filtering and the fast Fourier transform," *Proc. IEEE*, vol. 60, no. 8, pp. 957–976, 1972, doi: 10.1109/PROC.1972.8820.
URL opened: https://api.crossref.org/works/10.1109/PROC.1972.8820
Summary: Classic tutorial on round-off noise, coefficient quantisation and overflow in fixed- and floating-point digital filters and FFTs.
Use in paper: the round-off noise model (independent errors of about half an LSB accumulating like a random walk) and coefficient (twiddle/phase) quantisation as a separate error source.

**[18]** A. V. Oppenheim and R. W. Schafer, *Discrete-Time Signal Processing*, 3rd ed. Upper Saddle River, NJ, USA: Prentice Hall, 2010.
URL opened: https://au.mathworks.com/academia/books/discrete-time-signal-processing-oppenheim.html
Summary: Standard DSP textbook (ISBN 978-0-13-198842-2). The page opened confirms the bibliographic data but does not list chapter contents; the book's treatment of quantisation effects in filter structures must be checked in the book.
Use in paper: textbook reference for quantisation noise models.

**[19]** *IEEE Standard for Floating-Point Arithmetic*, IEEE Std 754-2019, 2019, doi: 10.1109/IEEESTD.2019.8766229.
URL opened: https://api.crossref.org/works/10.1109/IEEESTD.2019.8766229
Summary: Current floating-point standard (approved 2019-06-13), defining binary16 and binary32, subnormals, and rounding attributes including round-to-nearest-ties-to-even.
Use in paper: definition of float16, float32 and round-to-nearest-even.

**[20]** D. Kalamkar, D. Mudigere, N. Mellempudi, D. Das, K. Banerjee, S. Avancha, D. T. Vooturi, N. Jammalamadaka, J. Huang, H. Yuen, J. Yang, J. Park, A. Heinecke, E. Georganas, S. Srinivasan, A. Kundu, M. Smelyanskiy, B. Kaul, and P. Dubey, "A study of BFLOAT16 for deep learning training," arXiv:1905.12322, 2019.
URL opened: https://arxiv.org/abs/1905.12322
Summary: Describes bfloat16 (float32 exponent range, 8-bit significand) and shows that deep-learning training in it matches float32 results without changing hyper-parameters.
Use in paper: source for the bfloat16 format, and for the contrast that a format adequate for training networks is not adequate here.

### 7. Rotation hardware and quantised rotations

**[21]** J. E. Volder, "The CORDIC trigonometric computing technique," *IRE Trans. Electron. Comput.*, vol. EC-8, no. 3, pp. 330–334, 1959, doi: 10.1109/TEC.1959.5222693.
URL opened: https://api.crossref.org/works/10.1109/TEC.1959.5222693
Summary: Introduces CORDIC, which rotates vectors with shifts and adds only; each micro-rotation lengthens the vector, so a constant gain has to be compensated.
Use in paper: alternative hardware for applying e^{i theta}, and the classic case of a rotation that is not exactly unit-gain.

**[22]** J. S. Walther, "A unified algorithm for elementary functions," in *Proc. AFIPS Spring Joint Comput. Conf.*, 1971, p. 379, doi: 10.1145/1478786.1478840.
URL opened: https://api.crossref.org/works/10.1145/1478786.1478840
Summary: Generalises CORDIC to circular, linear and hyperbolic modes so one iteration computes many elementary functions.
Use in paper: CORDIC background. Crossref gives only the first page (379).

**[23]** Y. H. Hu, "The quantization effects of the CORDIC algorithm," *IEEE Trans. Signal Process.*, vol. 40, no. 4, pp. 834–844, 1992, doi: 10.1109/78.127956.
URL opened: https://api.crossref.org/works/10.1109/78.127956
Summary: Analyses errors of finite-word-length CORDIC, i.e. angle approximation and rounding in the fixed-point datapath.
Use in paper: prior work on word-length effects in hardware rotations; supports the statement that quantised rotations are not exactly unitary and that this is a known hardware issue.

### 8. Closely related prior work

**[24]** J. M. Rodríguez-Borbón, A. Kalantar, S. S. R. K. C. Yamijala, M. B. Oviedo, W. Najjar, and B. M. Wong, "Field programmable gate arrays for enhancing the speed and energy efficiency of quantum dynamics simulations," *J. Chem. Theory Comput.*, vol. 16, no. 4, pp. 2085–2098, 2020, doi: 10.1021/acs.jctc.9b01284.
URLs opened: https://api.crossref.org/works/10.1021/acs.jctc.9b01284 ; https://www.osti.gov/pages/biblio/1596516
Summary: Offloads the most expensive repeated kernels of real-time electron-dynamics simulations to an FPGA and reports higher speed and about 4x lower energy than CPU/GPU.
How it differs: FPGA acceleration of quantum dynamics aimed at throughput and energy; the abstract reports no word-length or rounding study and no split-step solver. (The OSTI page shows vol. 15, no. 5, which conflicts with Crossref; use Crossref's vol. 16, no. 4.)

**[25]** T. H. Vu, V. T. D. Le, H. L. Pham, Q. C. Nguyen, and Y. Nakashima, "FQsun: A configurable wave function-based quantum emulator for power-efficient quantum simulations," *IEEE Access*, vol. 13, pp. 93271–93286, 2025, doi: 10.1109/ACCESS.2025.3573313. Preprint: arXiv:2411.04471.
URLs opened: https://api.crossref.org/works/10.1109/ACCESS.2025.3573313 ; https://arxiv.org/abs/2411.04471
Summary: FPGA (ZCU102) state-vector quantum-circuit emulator built in five number-precision versions, compared for fidelity, mean-square error and power-delay product; the 32-bit versions are the most accurate. (Search snippets name 16/32-bit float and 16/24/32-bit fixed point; the abstract itself does not list them.)
How it differs: a precision-versus-hardware study, but for gate circuits rather than a PDE solver with thousands of repeated unit-modulus phase multiplications; no rounding-mode or phase-width study is mentioned.

**[26]** S. Liang, Y. Lu, C. Guo, W. Luk, and P. H. J. Kelly, "PCQ: Parallel compact quantum circuit simulation," in *Proc. IEEE 32nd Annu. Int. Symp. Field-Programmable Custom Comput. Mach. (FCCM)*, 2024, pp. 24–31, doi: 10.1109/FCCM60383.2024.00013.
URLs opened: https://api.crossref.org/works/10.1109/FCCM60383.2024.00013 ; https://spiral.imperial.ac.uk/entities/publication/29b2a1fd-2379-4176-a8b6-7437d555e95c
Summary: FPGA dataflow architecture for state-vector circuit simulation with a compact computation format; a search snippet says it includes fixed-point quantisation fidelity experiments across qubit counts (not in the abstract opened).
How it differs: circuit simulation and throughput focus; not a TDSE solver; no rounding-mode or phase-width study shown. (The Imperial repository lists four authors, Crossref five; use Crossref.)

**[27]** C. Conti, D. Volpe, M. Graziano, M. Zamboni, and G. Turvani, "AMARETTO: Enabling efficient quantum algorithm emulation on low-tier FPGAs," in *Proc. 31st IEEE Int. Conf. Electron., Circuits Syst. (ICECS)*, 2024, doi: 10.1109/ICECS61496.2024.10848965. Preprint: arXiv:2411.09320.
URL opened: https://arxiv.org/abs/2411.09320
Summary: Instruction-based quantum-algorithm emulator on a low-cost FPGA (Kria KV260) that emulates 16 qubits. (Search snippets describe a 20-bit fixed-point format with round-to-nearest-even; not in the abstract.)
How it differs: gate-level emulation with one chosen format, not a sweep of word length and rounding against conservation limits.

**[28]** A. U. Khalid, Z. Zilic, and K. Radecka, "FPGA emulation of quantum circuits," in *Proc. IEEE Int. Conf. Comput. Design (ICCD)*, 2004, pp. 310–315, doi: 10.1109/ICCD.2004.1347938.
URL opened: https://api.crossref.org/works/10.1109/ICCD.2004.1347938
Summary: Early FPGA emulator of quantum circuits (only metadata confirmed).
How it differs: circuit emulation, not a wave-equation solver. Year from the conference name; Crossref's issued date is empty.

**[29]** S. Choi, K. Lee, J. Choi, and W. Lee, "Asymptotic error bounds and fractional-bit design for fixed-point Grover's quantum algorithm emulation," arXiv:2504.01430, 2025.
URL opened: https://arxiv.org/abs/2504.01430
Summary: Analyses truncation error in fixed-point emulation of Grover's search, finds the error grows as O(2^(n-f)) for n qubits and f fractional bits, and gives the minimum f for a target error.
How it differs: closest in spirit to the word-length analysis (fractional bits versus accumulated error), but for one circuit algorithm, truncation only, and without hardware cost. Preprint.

**[30]** S. I. Betelu, "The limits of quantum circuit simulation with low precision arithmetic," arXiv:2005.13392, 2020.
URL opened: https://arxiv.org/abs/2005.13392
Summary: Stores amplitudes in a B-bit polar form with a normalisation step to reduce rounding error, and models how rounding error accumulates over G gates to find how many gates can be simulated before it dominates.
How it differs: models accumulated rounding error in unitary evolution (a closely related idea) but for random circuits in software, with a polar format and no hardware. Preprint.

**[31]** A. Cicero, M. A. Maleki, M. W. Azhar, A. F. Kockum, and P. Trancoso, "Simulation of quantum computers: Review and acceleration opportunities," *ACM Trans. Quantum Comput.*, vol. 7, no. 3, 2025, doi: 10.1145/3762672. Preprint: arXiv:2410.12660.
URL opened: https://arxiv.org/abs/2410.12660
Summary: Review of classical simulation of quantum computers and of algorithmic and hardware acceleration methods.
How it differs: survey; a single citation for the FPGA/hardware quantum-simulation landscape.

**[32]** T. Sherborne, B. Banks, D. Semrau, R. I. Killey, P. Bayvel, and D. Lavery, "On the impact of fixed point hardware for optical fiber nonlinearity compensation algorithms," *J. Lightw. Technol.*, vol. 36, no. 20, pp. 5016–5022, 2018, doi: 10.1109/JLT.2018.2868115.
URLs opened: https://api.crossref.org/works/10.1109/JLT.2018.2868115 ; https://arxiv.org/abs/1804.08545
Summary: Models digital back-propagation (split-step solution of the nonlinear Schrödinger equation for optical fibre) and a lower-complexity alternative in fixed point, showing that quantisation noise at every operation changes which algorithm performs best at bit depths up to 13 bits.
How it differs: the closest prior work found, a fixed-point word-length study of a split-step Schrödinger-type solver. It differs in equation (nonlinear fibre propagation, few steps), metric (signal SNR, not norm, energy or tunnelling), and does not study rounding modes, a wider phase word, or a synthesised multiplier.

**[33]** C. Fougstedt, C. Häger, L. Svensson, H. D. Pfister, and P. Larsson-Edefors, "ASIC implementation of time-domain digital backpropagation with deep-learned chromatic dispersion filters," arXiv:1806.07223, 2018.
URL opened: https://arxiv.org/abs/1806.07223
Summary: Implements time-domain digital back-propagation in 28-nm CMOS with learned, quantised dispersion filters, improving bit-error rate and cutting power by more than 40%.
How it differs: real hardware for a split-step solver with quantised coefficients, but in optical communications with time-domain filters instead of FFT phase multiplications. Final venue not confirmed; cite as arXiv.

**[34]** M. Klöwer, P. D. Düben, and T. N. Palmer, "Number formats, error mitigation, and scope for 16-bit arithmetics in weather and climate modeling analyzed with a shallow water model," *J. Adv. Model. Earth Syst.*, vol. 12, no. 10, e2020MS002246, 2020, doi: 10.1029/2020MS002246.
URL opened: https://pmc.ncbi.nlm.nih.gov/articles/PMC7685161
Summary: Runs a shallow-water PDE model in Float16, BFloat16 and posits; posits beat Float16, BFloat16 stalls the flow, and mixed precision with rescaling keeps errors low.
How it differs: a low-precision study of a PDE solver, but a fluid model in software with no hardware cost. Its BFloat16 failure and the role of rescaling parallel Phase 4.

**[35]** N. J. Higham and T. Mary, "Mixed precision algorithms in numerical linear algebra," *Acta Numer.*, vol. 31, pp. 347–414, 2022, doi: 10.1017/S0962492922000022.
URL opened: https://api.crossref.org/works/10.1017/S0962492922000022
Summary: Survey of algorithms that combine low and high precision, with their rounding-error analysis.
How it differs: general mixed-precision background; supports framing "wide phase, narrow data" as a mixed-precision design.

**[36]** C. Rubio-González, C. Nguyen, H. D. Nguyen, J. Demmel, W. Kahan, K. Sen, D. H. Bailey, C. Iancu, and D. Hough, "Precimonious: Tuning assistant for floating-point precision," in *Proc. Int. Conf. High Perform. Comput., Netw., Storage Anal. (SC)*, 2013, pp. 1–12, doi: 10.1145/2503210.2503296.
URL opened: https://api.crossref.org/works/10.1145/2503210.2503296
Summary: Automatic search that lowers the floating-point precision of program variables while meeting an accuracy requirement.
How it differs: automated precision tuning of floating-point software; this project sweeps fixed-point words by hand and adds hardware cost.

### 9. FPGA vendor documentation

**[37]** AMD (Xilinx), *7 Series DSP48E1 Slice User Guide*, UG479 (v1.10), Mar. 27, 2018.
URL opened: https://docs.amd.com/v/u/en-US/ug479_7Series_DSP48E1
Summary: Reference for the DSP48E1 multiply-accumulate block of 7-series devices (the multiplier width is not on the page opened; check the PDF).
Use in paper: describes the hard multipliers that were disabled, explaining why LUT-based cost is reported.

**[38]** AMD (Xilinx), *7 Series FPGAs Configurable Logic Block User Guide*, UG474 (v1.9), 2025.
URL opened: https://docs.amd.com/r/en-US/ug474_7Series_CLB/Using-Carry-Logic
Summary: Describes 7-series slices, including the dedicated carry chains that run through SLICEL/SLICEM columns.
Use in paper: explains that Verilog `+`/`-` map onto dedicated carry chains, which affects how the hand-built CLA compares with inferred adders.

**[39]** AMD (Xilinx), *Zynq-7000 SoC Data Sheet: Overview*, DS190 (v1.11.1), Jul. 2, 2018.
URL opened: https://docs.amd.com/v/u/en-US/ds190-Zynq-7000-Overview
Summary: Family overview listing the resources of each Zynq-7000 device.
Use in paper: device resource totals for utilisation percentages.

Count by category: 1: 7; 2: 2; 3: 1; 4: 4; 5: 2; 6: 4; 7: 3; 8: 13; 9: 3. Total 39.

---

## Not verified

- L. Dadda, "Some schemes for parallel multipliers," *Alta Frequenza*, vol. 34, pp. 349–356, 1965. No page could be opened (IEEE ETHW milestone page refused access); month given as March or May in different citations; no DOI.
- A. Weinberger and J. L. Smith, "A logic for high-speed addition," NBS Circular 591, Sec. 1, 1958. The NIST PDF was reached but its scanned pages could not be read; title, authors and pages (3–12) come from search snippets only.
- B. Parhami, *Computer Arithmetic: Algorithms and Hardware Designs*, 2nd ed., Oxford Univ. Press, 2010 (ISBN 978-0-19-532848-6 per search snippet). Author's page failed (certificate error); publisher page refused connection.
- I. Koren, *Computer Arithmetic Algorithms*, 2nd ed. Not opened.
- J. P. Boyd, *Chebyshev and Fourier Spectral Methods*, 2nd ed., Dover, 2001. Author's page refused access (403); details from search snippets only.
- M. R. Santoro, G. Bewick, and M. A. Horowitz, "Rounding algorithms for IEEE multipliers," in *Proc. 9th Symp. Comput. Arithmetic*, pp. 176–183, doi: 10.1109/ARITH.1989.72824. Crossref record opened, but it gives no year (1989 is implied only by the DOI). Useful for round-to-nearest-even hardware from guard and sticky bits.
- A primary source for the three-multiplication trick (Gauss; Karatsuba and Ofman, 1962; Knuth, TAOCP vol. 2) was not opened. Cite Higham [15] and Brent et al. [16] for the method and its accuracy instead.
- A textbook source for the double-slit path-difference fringe condition (e.g. an optics text) was not opened.
- Seen only in search results, not opened: E. Faou, L. Gauckler, and C. Lubich on plane-wave stability of the split-step Fourier method (2014); T. Lakoba on split-step instability on a soliton background (arXiv:1008.4974); a lossy-compression study of Schrödinger-style quantum circuit simulation (arXiv:2401.11088).

---

## Closest prior work and how this project differs

This search found no prior work that does the same thing: a word-length and rounding-mode study of a split-step Fourier solver for the linear time-dependent Schrödinger equation, judged by norm and energy conservation and a physical observable, combined with the hardware cost of the multiplier ("none found in this search", not "none exists"). The closest work comes from three directions. (a) Optical-fibre digital back-propagation solves the nonlinear Schrödinger equation by split-step Fourier and has been studied in fixed point, with bit depth versus SNR [32], and built as an ASIC [33]. This is the closest numerical-hardware analogue, but it targets a different equation with few steps and a communications metric, and it does not separate stored-phase magnitude error from data rounding or compare rounding modes. (b) FPGA state-vector quantum-circuit emulators compare fixed- and floating-point word lengths for fidelity and power [25]–[29], and error accumulation in low-precision unitary evolution has been modelled [29], [30]; these deal with gate circuits, not a PDE with thousands of identical repeated phase multiplications. (c) FPGA acceleration of quantum dynamics exists [24], but its abstract shows no precision study. Low-precision PDE studies [34] and mixed-precision work [35], [36] are general background. The paper can state its contribution as: for a TDSE split-step solver, measuring how the non-unit magnitude of stored phase factors compounds over thousands of steps; showing that a phase word a few bits wider than the data word makes results robust; comparing rounding and overflow modes and 3- versus 4-multiplier designs bit-exactly; and linking this to LUT-only FPGA cost.

---

## Claims the paper should avoid

1. **Do not present the time-step resonance limit as a new finding.** Faou and Jézéquel [6] prove resonant time steps and energy-breaking instabilities for Schrödinger splitting methods and give a CFL-type condition tau*K^2 < C for the fully discrete method; Weideman and Herbst [5] showed a grid-dependent time-step limit for split-step methods. Present the Phase 1 result as an observation consistent with these, cite them, and check the constant before saying it is the same condition. The observation that the norm stays exact while energy breaks also matches [6].
2. **Do not claim the sharp-wall leakage mechanism is new.** Loss of spectral accuracy with discontinuous coefficients, and the cure of smoothing, are textbook material [8], [9]. The leakage numbers and "smoothing matters more than thickness" are the project's own data, but cite the mechanism.
3. **Do not present the non-unit magnitude of a quantised rotation as a new insight.** Coefficient (twiddle) quantisation in FFTs [17] and finite-word-length CORDIC errors [21], [23] are long known, and Betelu [30] normalises a polar amplitude format to limit rounding error in unitary evolution. What is new here is measuring how it compounds in a TDSE solver over 8000 steps and the wider-phase remedy.
4. **Do not claim the first fixed-point or word-length study of a split-step Fourier Schrödinger solver.** Sherborne et al. [32] did this for the nonlinear Schrödinger equation in fibre optics. Say "for the linear TDSE in a quantum-simulation setting".
5. **Do not claim the first FPGA hardware for quantum dynamics or quantum simulation.** See [24]–[28], [31].
6. **Do not present "3mult and 4mult are bit-identical in fixed point" as a finding.** It follows directly from exact integer products and one final rounding. The small floating-point difference between them is consistent with Higham's analysis of the 3M method [15].
7. **Do not present truncation bias as a discovery.** That truncation error has one sign while round-to-nearest-even is unbiased is standard ([14], [17], [19]).
8. **Do not state "bfloat16 is unsuitable" in general.** It is adequate for deep-learning training [20]; the failure here is specific to long unitary time stepping, consistent with Klöwer et al. [34], where BFloat16 stalled a shallow-water model.
9. **Frame "store the phase wider than the data" as a measured design rule, not a new principle.** Keeping coefficients at a different precision from data is common in DSP and mixed-precision practice [17], [35]. No source applying it to TDSE solvers was found, so the measured thresholds are fair to report, but the idea itself should not be claimed as novel.
