"""Checks the Verilog against the Python test vectors with Icarus Verilog.

Run from the repo root:  python -m scripts.run_iverilog
Writes hw/out/sim_icarus.csv. The same check runs in Vivado with hw/tcl/sim.tcl.

Needs iverilog and vvp, either on PATH or in ../.tools/iverilog/bin.
"""
import csv
import glob
import os
import re
import shutil
import subprocess
import sys

LOCAL_BIN = os.path.abspath("../.tools/iverilog/bin")
BUILD = "hw/build/icarus"


def find(tool):
    return shutil.which(tool) or shutil.which(tool, path=LOCAL_BIN) or sys.exit(f"{tool} not found")


def main():
    iverilog, vvp = find("iverilog"), find("vvp")
    os.makedirs(BUILD, exist_ok=True)
    os.makedirs("hw/out", exist_ok=True)
    sources = sorted(glob.glob("hw/rtl/*.v")) + ["hw/tb/tb_complex_mult.v"]
    with open("hw/tb/vectors/manifest.csv", newline="") as f:
        manifest = list(csv.DictReader(f))

    results, problems = [], 0
    for row in manifest:
        for design in (4, 3):
            image = f"{BUILD}/tb.vvp"
            params = dict(W=row["W"], WC=row["WC"], DESIGN=design, ROUND=row["ROUND"],
                          SAT=row["SAT"])
            compile_cmd = [iverilog, "-g2005", "-Wall", "-o", image]
            for key, value in params.items():
                compile_cmd += ["-P", f"tb_complex_mult.{key}={value}"]
            compiled = subprocess.run(compile_cmd + sources, capture_output=True, text=True)
            output = compiled.stdout + compiled.stderr
            if compiled.returncode == 0:
                run = subprocess.run([vvp, image, f"+vec=hw/tb/vectors/{row['file']}"],
                                     capture_output=True, text=True)
                output = run.stdout + run.stderr
            match = re.search(r"^(PASS|FAIL)( .*)?$", output, re.MULTILINE)
            result, detail = (match.group(1), match.group(0)) if match else ("NONE", output[-300:])
            # A PASS must cover every vector; the self-test must fail on exactly one vector.
            if result == "PASS" and not detail.startswith(f"PASS {row['vectors']} vectors "):
                result = "SHORT"
            if row["expect"] == "FAIL" and not detail.startswith(
                    f"FAIL 1 of {row['vectors']} vectors wrong"):
                result = "WRONGFAIL"
            ok = result == row["expect"]
            problems += not ok
            if not ok:
                print(output)
            print("ok " if ok else "NO ", row["file"], f"DESIGN={design}", "->", detail.strip())
            results.append(dict(file=row["file"], **params, expect=row["expect"],
                                result=result, ok="yes" if ok else "NO", detail=detail.strip()))

    with open("hw/out/sim_icarus.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)
    if problems == 0:
        print(f"SIM ALL OK ({len(results)} runs; selftest_bad.hex is expected to FAIL)")
    else:
        print(f"SIM PROBLEMS: {problems} of {len(results)} runs did not give the expected result")


if __name__ == "__main__":
    main()
