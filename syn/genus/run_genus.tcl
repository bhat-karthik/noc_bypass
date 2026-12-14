# =============================================================================
# File      syn/genus/run_genus.tcl                             Tracker: F65 (E11)
# Purpose   Synthesize one E11 top (syn/rtl/syn_tops.sv) with Cadence Genus on
#           gpdk045 and write its reports: area per block, timing, QoR, gates
#           and power. The RTL list is sim/files_rtl.f, the same list every
#           simulator compiles.
# Usage     from the repository root (syn/genus/run_all.sh does this for all):
#             env TOP=syn_tile_b_v4 genus -batch -files syn/genus/run_genus.tcl \
#                 -log syn/genus/runs/syn_tile_b_v4/genus
#           Environment variables (all optional):
#             TOP         top to synthesize (default syn_tile_b_v4); rr_arbiter
#                         is a one-minute smoke test of the setup
#             TAG         added to the run folder name, e.g. power
#             SAIF        SAIF file from sim/vivado/run.tcl -saif (power.tcl)
#             SAIF_SCOPE  the SAIF instance that holds u_tile (syn/README.md)
#             PERIOD_NS   overrides CLK_PERIOD_NS of setup.tcl
#             KEEP        1 = stay in Genus at the end instead of exiting
# Output    syn/genus/runs/<TOP>[_<TAG>]/: area.rpt, area_d3.rpt, timing.rpt,
#           qor.rpt, gates.rpt, power.rpt, power_hier.rpt, clocks.rpt,
#           check_design.rpt, timing_intent.rpt, constraints.sdc, <TOP>.v
#           (netlist), <TOP>.sdc, summary.txt
#           Every step prints "run_genus: <seconds> s <step>"; a failed report
#           prints a WARNING and the run goes on, a failed read, elaboration or
#           synthesis step stops it with ERROR.
# =============================================================================

set ROOT [file normalize [pwd]]
if {![file exists $ROOT/sim/files_rtl.f]} {
  puts "run_genus: ERROR: start Genus in the repository root (no sim/files_rtl.f in $ROOT)"
  exit 1
}
source $ROOT/syn/genus/setup.tcl
source $ROOT/syn/genus/power.tcl

proc env_or {name default} {
  if {[info exists ::env($name)] && $::env($name) ne ""} { return $::env($name) }
  return $default
}
set TOP    [env_or TOP syn_tile_b_v4]
set TAG    [env_or TAG ""]
set PERIOD [env_or PERIOD_NS $CLK_PERIOD_NS]
set SAIF   [env_or SAIF ""]
set RUN    $ROOT/syn/genus/runs/$TOP[expr {$TAG eq "" ? "" : "_$TAG"}]
file mkdir $RUN
set T0 [clock seconds]

proc step {msg} {
  puts [format "run_genus: %5d s  %s" [expr {[clock seconds] - $::T0}] $msg]
}
proc fail {msg} {
  puts "run_genus: ERROR: $msg"
  puts "run_genus: send syn/genus/runs/$::TOP/genus.log"
  exit 1
}
# One report into one file; a report that fails is logged, not fatal.
proc rpt {file args} {
  if {[catch {uplevel #0 [concat $args [list > $::RUN/$file]]} err]} {
    puts "run_genus: WARNING: '[join $args]' failed: $err"
    return 0
  }
  return 1
}

step "top $TOP, period $PERIOD ns, library $LIB_FILE"
catch {puts "run_genus: [get_db program_short_name] [get_db program_version]"}

# ---------------------------------------------------------------- 1. library
if {![file exists $LIB_FILE]} {
  fail "library not found: $LIB_FILE (edit syn/genus/setup.tcl or set GPDK045_LIB; bash syn/genus/find_gpdk045.sh lists candidates)"
}
if {[catch {read_libs $LIB_FILE} err]} {
  puts "run_genus: read_libs failed ($err); trying set_db library"
  if {[catch {set_db library $LIB_FILE} err]} { fail "cannot read the library: $err" }
}

# ---------------------------------------------------------------- 2. settings
catch {set_db information_level 7}
catch {set_db hdl_error_on_blackbox true}      ;# a missing module stops elaboration
if {[catch {set_db auto_ungroup none} err]} {   ;# keep the hierarchy: area per block
  puts "run_genus: WARNING: auto_ungroup: $err"
}
foreach a {syn_generic_effort syn_map_effort syn_opt_effort} {
  if {[catch {set_db $a $EFFORT} err]} { puts "run_genus: WARNING: $a: $err" }
}

# ---------------------------------------------------------------- 3. RTL
set files {}
set fh [open $ROOT/sim/files_rtl.f r]
foreach line [split [read $fh] "\n"] {
  set l [string trim $line]
  if {$l eq "" || [string match "//*" $l]} { continue }
  lappend files $ROOT/$l
}
close $fh
lappend files $ROOT/syn/rtl/syn_tops.sv
step "reading [llength $files] RTL files"
# SYNTHESIS hides the simulation-only checks (D23; they also sit inside
# synopsys translate_off). Try the stylus form, then the older ones.
if {[catch {read_hdl -language sv -define SYNTHESIS $files} err]} {
  puts "run_genus: read_hdl -language sv: $err"
  if {[catch {read_hdl -sv -define SYNTHESIS $files} err]} {
    puts "run_genus: read_hdl -sv -define: $err"
    if {[catch {read_hdl -sv $files} err]} { fail "read_hdl: $err" }
    puts "run_genus: WARNING: read without -define SYNTHESIS (translate_off still hides the checks)"
  }
}

# ---------------------------------------------------------------- 4. elaborate
step "elaborating $TOP"
if {[catch {elaborate $TOP} err]} { fail "elaborate $TOP: $err" }
rpt check_design.rpt check_design -all

if {$SAIF ne ""} {
  step "reading switching activity: $SAIF"
  e11_read_saif $SAIF [env_or SAIF_SCOPE ""]
}

# ---------------------------------------------------------------- 5. constraints
set fh [open $ROOT/syn/genus/constraints.sdc r]
set sdc [read $fh]
close $fh
set io [format %.3f [expr {$IO_BUDGET * $PERIOD}]]
set sdc [string map [list @PERIOD@ $PERIOD @UNC@ $CLK_UNCERTAINTY_NS @TRAN@ $CLK_TRANSITION_NS \
                          @IN_DLY@ $io @OUT_DLY@ $io @LOAD@ $OUT_LOAD_PF] $sdc]
if {$DRIVE_CELL ne ""} {
  append sdc "set_driving_cell -lib_cell $DRIVE_CELL \[remove_from_collection \[all_inputs\] \[get_ports {clk_i rst_ni}\]\]\n"
}
set fh [open $RUN/constraints.sdc w]
puts -nonewline $fh $sdc
close $fh
step "constraints: $RUN/constraints.sdc"
if {[catch {read_sdc $RUN/constraints.sdc} err]} { puts "run_genus: WARNING: read_sdc: $err" }
rpt clocks.rpt report_clocks
if {![catch {set p [get_db clocks .period]}]} {
  puts "run_genus: clock period as Genus holds it: $p (expected [expr {round($PERIOD * 1000)}] ps)"
}

# ---------------------------------------------------------------- 6. synthesize
step "syn_generic"
if {[catch {syn_generic} err]} { fail "syn_generic: $err" }
step "syn_map"
if {[catch {syn_map} err]} { fail "syn_map: $err" }
step "syn_opt"
if {[catch {syn_opt} err]} { fail "syn_opt: $err" }

# ---------------------------------------------------------------- 7. reports
step "reports"
rpt area.rpt     report_area
rpt area_d3.rpt  report_area -depth 3
rpt timing.rpt   report_timing -max_paths 10
rpt qor.rpt      report_qor
rpt gates.rpt    report_gates
rpt power.rpt    report_power
if {![rpt power_hier.rpt report_power -by_hierarchy -levels 4]} {
  rpt power_hier.rpt report_power -depth 4
}
rpt timing_intent.rpt check_timing_intent
rpt messages.rpt report_messages
rpt $TOP.v   write_hdl
rpt $TOP.sdc write_sdc

set fh [open $RUN/summary.txt w]
puts $fh "top       $TOP"
puts $fh "period_ns $PERIOD"
puts $fh "library   $LIB_FILE"
puts $fh "saif      [expr {$SAIF eq "" ? "none" : $SAIF}]"
puts $fh "effort    $EFFORT"
puts $fh "runtime_s [expr {[clock seconds] - $T0}]"
catch {puts $fh "tool      [get_db program_short_name] [get_db program_version]"}
close $fh
step "done: $RUN"
if {[env_or KEEP 0] ne "1"} { exit }
