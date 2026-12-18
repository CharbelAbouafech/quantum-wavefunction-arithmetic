# Synthesises, places and routes the complex multiplier at several word sizes
# and collects area, delay and power. Written for Vivado 2023.1.
#
# Run from the hw folder:
#     vivado -mode batch -nojournal -nolog -source tcl/synth.tcl
# Quick trial (one small design):
#     vivado -mode batch -nojournal -nolog -source tcl/synth.tcl -tclargs trial
#
# Result: out/synth_results.csv and the full reports in out/reports/.
#
# Every run uses the same part, the same clock constraint and the same
# settings. DSP blocks are turned off (-max_dsp 0), so the Booth/Wallace
# multipliers are built from LUTs and are what gets measured.

set part   xc7z010clg400-1   ;# Zybo Z7-10
set period 3.0               ;# clock constraint in ns, same for every run. It is tighter than
                             ;# any of these designs can meet, so every run gets the same effort.

set hw    [file normalize [file join [file dirname [info script]] ..]]
set build [file join $hw build synth]
set out   [file join $hw out]
set reports [file join $out reports]
file mkdir $build
file mkdir $reports
cd $build
set trial [expr {[lsearch $argv trial] >= 0}]

if {[llength [get_parts -quiet $part]] == 0} {
    error "Part $part is not installed. Add Zynq-7000 device support to Vivado, then run again."
}

# W WC DESIGN ROUND SAT
set configs {}
foreach {W WC} {10 10  12 12  14 14  18 18  22 22  23 27  24 28  25 25  26 26  24 32} {
    foreach DESIGN {4 3} { lappend configs [list $W $WC $DESIGN 2 1] }
}
# cost of the rounding and overflow choices, at one word size
lappend configs {18 18 4 0 1} {18 18 4 1 1} {18 18 4 2 0}
if {$trial} { set configs {{10 10 4 2 1}} }

proc field {text pattern} {
    if {[regexp $pattern $text -> value]} { return $value }
    return ""
}

set csv_name [file join $out [expr {$trial ? "synth_trial.csv" : "synth_results.csv"}]]
set csv [open $csv_name w]
puts $csv "W,WC,DESIGN,ROUND,SAT,part,clock_ns,luts,registers,carry4,dsps,wns_ns,delay_ns,total_power_w,dynamic_power_w,power_method"
foreach cfg $configs {
    lassign $cfg W WC DESIGN ROUND SAT
    set name "cmul_W${W}_WC${WC}_D${DESIGN}_R${ROUND}_S${SAT}"
    puts "==== $name ===="
    create_project -in_memory -part $part
    read_verilog [lsort [glob [file join $hw rtl *.v]]]
    synth_design -top complex_mult_top -part $part -mode out_of_context -max_dsp 0 \
        -generic "W=$W" -generic "WC=$WC" -generic "DESIGN=$DESIGN" \
        -generic "ROUND=$ROUND" -generic "SAT=$SAT"
    create_clock -name clk -period $period [get_ports clk]
    set_property HD.CLK_SRC BUFGCTRL_X0Y0 [get_ports clk]   ;# clock arrives on a clock buffer
    opt_design
    place_design
    route_design

    set util_file  [file join $reports "${name}_utilization.rpt"]
    set time_file  [file join $reports "${name}_timing.rpt"]
    set power_file [file join $reports "${name}_power.rpt"]
    report_utilization -file $util_file
    report_timing_summary -file $time_file
    report_power -file $power_file

    set f [open $util_file r];  set util [read $f];  close $f
    set f [open $power_file r]; set power [read $f]; close $f
    set luts   [field $util {\|\s*Slice LUTs\*?\s*\|\s*(\d+)}]
    set regs   [field $util {\|\s*Slice Registers\s*\|\s*(\d+)}]
    set carry  [field $util {\|\s*CARRY4\s*\|\s*(\d+)}]
    set dsps   [field $util {\|\s*DSPs\s*\|\s*(\d+)}]
    if {$carry eq ""} { set carry 0 }
    set wns    [get_property SLACK [get_timing_paths -max_paths 1 -setup]]
    set delay  [expr {$period - $wns}]
    set total  [field $power {Total On-Chip Power \(W\)\s*\|\s*(<?[0-9.]+)}]
    set dyn    [field $power {Dynamic \(W\)\s*\|\s*(<?[0-9.]+)}]
    if {$dsps ne "" && $dsps != 0} { puts "WARNING: $name used $dsps DSP blocks" }

    puts $csv "$W,$WC,$DESIGN,$ROUND,$SAT,$part,$period,$luts,$regs,$carry,$dsps,$wns,$delay,$total,$dyn,vectorless (Vivado default switching activity)"
    flush $csv
    close_project
}
close $csv
puts "SYNTH DONE: [llength $configs] designs, results in $csv_name"
