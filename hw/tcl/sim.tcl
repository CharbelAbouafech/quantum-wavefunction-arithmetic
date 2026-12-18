# Checks the Verilog complex multiplier against the Python test vectors,
# bit for bit, in the Vivado simulator (xsim). Written for Vivado 2023.1.
#
# Run from the hw folder:
#     vivado -mode batch -nojournal -nolog -source tcl/sim.tcl
# Quick trial (smallest word size only):
#     vivado -mode batch -nojournal -nolog -source tcl/sim.tcl -tclargs trial
#
# Result: out/sim_results.csv, and a last line "SIM ALL OK" or "SIM PROBLEMS".
#
# For each run this script writes a small wrapper (tb_run.v) that sets the
# parameters, and copies the vector file to vec.hex. That way no argument
# containing "=" or a path is passed to the simulator tools, which are .bat
# files on Windows and can split such arguments.

set hw    [file normalize [file join [file dirname [info script]] ..]]
set build [file join $hw build sim]
set out   [file join $hw out]
file mkdir $build
file mkdir $out
cd $build
set trial [expr {[lsearch $argv trial] >= 0}]

proc tool {name} {
    # Full path of a simulator tool inside the Vivado installation, if known.
    if {[info exists ::env(XILINX_VIVADO)]} {
        set ext [expr {$::tcl_platform(platform) eq "windows" ? ".bat" : ""}]
        set path [file join $::env(XILINX_VIVADO) bin $name$ext]
        if {[file exists $path]} { return $path }
    }
    return $name
}

proc run_tool {args} {
    # Runs a tool. Returns what it printed; stops the script if it could not start.
    set failed [catch {exec {*}$args 2>@1} text]
    if {$failed && [regexp {couldn't execute|no such file or directory} $text]} {
        error "Could not run [lindex $args 0]: $text"
    }
    return $text
}

set sources [concat [lsort [glob [file join $hw rtl *.v]]] [list [file join $hw tb tb_complex_mult.v]]]
set text [run_tool [tool xvlog] {*}$sources]
if {[regexp {ERROR} $text]} { puts $text; error "Verilog compile failed" }

set f [open [file join $hw tb vectors manifest.csv] r]
set lines [split [string trim [read $f]] "\n"]
close $f

set csv [open [file join $out [expr {$trial ? "sim_trial.csv" : "sim_results.csv"}]] w]
puts $csv "file,W,WC,DESIGN,ROUND,SAT,expect,result,ok,detail"
set problems 0
set runs 0
foreach line [lrange $lines 1 end] {
    lassign [split [string trim $line] ","] file W WC ROUND SAT vectors expect
    if {$trial && $W != 10 && $file ne "selftest_bad.hex"} { continue }
    file copy -force [file join $hw tb vectors $file] vec.hex
    foreach DESIGN {4 3} {
        set w [open tb_run.v w]
        puts $w "`timescale 1ns/1ps"
        puts $w "module tb_run;"
        puts $w "    tb_complex_mult #(.W($W), .WC($WC), .DESIGN($DESIGN), .ROUND($ROUND), .SAT($SAT)) t ();"
        puts $w "endmodule"
        close $w
        set snap "snap_${W}_${WC}_${DESIGN}_${ROUND}_${SAT}"
        set text [run_tool [tool xvlog] tb_run.v]
        append text [run_tool [tool xelab] tb_run -s $snap]
        if {[regexp {ERROR} $text]} { puts $text }
        set text [run_tool [tool xsim] $snap -R]

        if {![regexp -line {^(PASS|FAIL)( .*)?$} $text detail result]} {
            set result "NONE"
            set detail "no PASS or FAIL line; see build/sim"
        }
        # A PASS must cover every vector. The self-test must fail on exactly its one bad vector.
        if {$result eq "PASS" && ![regexp "^PASS $vectors vectors " $detail]} { set result "SHORT" }
        if {$expect eq "FAIL" && ![regexp "^FAIL 1 of $vectors vectors wrong" $detail]} { set result "WRONGFAIL" }
        set ok [expr {$result eq $expect ? "yes" : "NO"}]
        if {$ok ne "yes"} { incr problems; puts $text }
        incr runs
        puts "$ok  $file DESIGN=$DESIGN  ->  $detail"
        puts $csv "$file,$W,$WC,$DESIGN,$ROUND,$SAT,$expect,$result,$ok,\"[string trim $detail]\""
        flush $csv
    }
}
close $csv
if {$problems == 0 && $runs > 0} {
    puts "SIM ALL OK ($runs runs; selftest_bad.hex is expected to FAIL)"
} else {
    puts "SIM PROBLEMS: $problems of $runs runs did not give the expected result"
}
