# =============================================================================
# File      syn/genus/constraints.sdc                           Tracker: F66 (E11)
# Purpose   Timing constraints of every E11 top. A template: run_genus.tcl
#           fills the @...@ fields from setup.tcl and writes the result to
#           syn/genus/runs/<top>/constraints.sdc before reading it. Times in
#           ns and loads in pF (the gpdk045 liberty units).
# =============================================================================

# One clock for the whole tile (D27: every router stage ends in a register)
create_clock -name clk -period @PERIOD@ [get_ports clk_i]
set_clock_uncertainty -setup @UNC@ [get_clocks clk]
set_clock_transition @TRAN@ [get_clocks clk]

# Asynchronous, active-low reset from a reset synchronizer outside the tile
set_false_path -from [get_ports rst_ni]

# Links and NI ports: the neighbouring tile (or the core) registers the other
# end, so it takes IO_BUDGET of the period on each side
set_input_delay  @IN_DLY@  -clock clk [remove_from_collection [all_inputs] [get_ports {clk_i rst_ni}]]
set_output_delay @OUT_DLY@ -clock clk [all_outputs]
set_load @LOAD@ [all_outputs]
