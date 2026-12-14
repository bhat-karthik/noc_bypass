# =============================================================================
# File      syn/genus/setup.tcl                                 Tracker: F65 (E11)
# Purpose   The settings every E11 synthesis shares. Edit the library line
#           once (or set the environment variable GPDK045_LIB); the rest are
#           the E11 defaults.
# =============================================================================

# gpdk045 standard cells (gsclib045), slow corner: timing is signed off at the
# slow corner, and area does not depend on the corner. Run
#   bash syn/genus/find_gpdk045.sh
# to list the liberty files on the machine. Typical names:
#   .../gsclib045/timing/slow_vdd1v0_basicCells.lib     (GPDK045 kit)
#   /home/install/FOUNDRY/lan/flow/t1u1/reference_libs/GPDK045/gsclib045_all_v4.4/gsclib045/timing/slow_vdd1v0_basicCells.lib  (many college installs)
if {[info exists ::env(GPDK045_LIB)] && $::env(GPDK045_LIB) ne ""} {
  set LIB_FILE $::env(GPDK045_LIB)
} else {
  set LIB_FILE /home/install/FOUNDRY/lan/flow/t1u1/reference_libs/GPDK045/gsclib045_all_v4.4/gsclib045/timing/slow_vdd1v0_basicCells.lib
}

# Clock: 1 GHz, the low end of the 1-2 GHz that [1] gives for NoCs ([1] does
# not state its own synthesis clock). Every design uses the same target, so
# the area and power comparison is fair; timing.rpt shows the slack, and
# syn/tools/collect_syn.py turns it into a maximum frequency.
set CLK_PERIOD_NS      1.0
set CLK_UNCERTAINTY_NS 0.05
set CLK_TRANSITION_NS  0.05

# Link ports: a link runs from the LT register of one tile to the input unit of
# the next (D27), so each side gets part of the cycle. IO_BUDGET is the share
# of the period given to the outside on every input and output.
set IO_BUDGET   0.30
set OUT_LOAD_PF 0.01
set DRIVE_CELL  BUFX2   ;# a gsclib045 buffer; "" to leave inputs ideal

# Effort for syn_generic, syn_map and syn_opt: low, medium or high.
set EFFORT medium
