# Hardware (Verilog, Vivado 2023.1)

Copy this whole `hw` folder to the computer that has Vivado. Nothing else is needed there (no Python).
Open a Vivado Tcl shell or a terminal where `vivado` works, go to this folder, and run:

**1. Simulation** (bit-for-bit check against the Python model)

    vivado -mode batch -nojournal -nolog -source tcl/sim.tcl

The last line should be `SIM ALL OK`. `selftest_bad.hex` is expected to FAIL: it has one wrong bit on purpose, to prove the testbench can catch errors.

**2. Synthesis** (area, delay, power on the Zybo Z7-10 chip, xc7z010clg400-1)

    vivado -mode batch -nojournal -nolog -source tcl/synth.tcl

The last line should be `SYNTH DONE`.

**Quick trial first:** add `-tclargs trial` to either command. It runs only the smallest design and takes a few minutes. A trial writes `out/sim_trial.csv` or `out/synth_trial.csv`, so it does not overwrite the full results.

**Bring back:** the whole `out` folder (`sim_results.csv`, `synth_results.csv`, `reports/`). `out/sim_icarus.csv` is already there: it is the same check run with Icarus Verilog on the other PC.

## Files

| Path | Contents |
|---|---|
| `rtl/booth_wallace_mult.v` | Signed multiplier: radix-4 Booth, Wallace tree of 3:2 counters, block carry-lookahead adder |
| `rtl/cla_adder.v` | Block carry-lookahead adder (4-bit lookahead blocks) |
| `rtl/round_sat.v` | Rounding (truncate, half up, nearest even) and overflow (wrap, saturate) |
| `rtl/complex_mult.v` | Complex multiplier, 4-multiply or 3-multiply design |
| `rtl/complex_mult_top.v` | Registered wrapper used for synthesis |
| `tb/tb_complex_mult.v` | Testbench |
| `tb/vectors/` | Test vectors and expected outputs from the Python model |
| `tcl/` | Vivado scripts |
| `build/` | Vivado working files (safe to delete) |
| `out/` | Results |
