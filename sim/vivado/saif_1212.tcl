# =============================================================================
# File      sim/vivado/saif_1212.tcl                              Tracker: F67 (E11)
# Project   Demand-adaptive buffer reservation scheduler (MVE433P, RVCE)
# Purpose   Switching activity for Genus power (syn/README.md, "Power"): one
#           design's 8x8 mesh under uniform traffic at half the 8x8 knee
#           (0.06660 packets/node/cycle), seed 1, recording tile (3,3); the
#           SAIF is then copied to syn/saif/<testbench>.saif for the EDA
#           machine. run_1212.bat runs tb_mesh, tb_mesh_b, tb_mesh_c and
#           tb_mesh_d in windows 1-4 (about 10 min each; D about 1 h, as it
#           warms up five epochs).
# Usage     vivado -mode batch -notrace -nojournal -nolog -source sim/vivado/saif_1212.tcl -tclargs tb_mesh_d
# =============================================================================
set sf_here [file dirname [file normalize [info script]]]
set sf_root [file normalize [file join $sf_here .. ..]]
set sf_tb   [lindex $argv 0]
switch -- $sf_tb {
  tb_mesh   { set argv {-test tb_mesh   -seed 1 -define TB_MESH_N=8 -plus "+TEST=PERF +PATTERN=uniform +RATE=0.06660" -saif /tb_mesh/u_bench/dut/g_row[3]/g_col[3]/u_tile} }
  tb_mesh_b { set argv {-test tb_mesh_b -seed 1 -define TB_MESH_N=8 -plus "+TEST=PERF +PATTERN=uniform +RATE=0.06660" -saif /tb_mesh_b/u_bench/dut/g_row[3]/g_col[3]/u_tile} }
  tb_mesh_c { set argv {-test tb_mesh_c -seed 1 -define TB_MESH_N=8 -define TB_EPOCH=32768 -plus "+TEST=PERF +PATTERN=uniform +RATE=0.06660" -saif /tb_mesh_c/u_bench/dut/g_row[3]/g_col[3]/u_tile} }
  tb_mesh_d { set argv {-test tb_mesh_d -seed 1 -define TB_MESH_N=8 -define TB_EPOCH=32768 -plus "+TEST=PERF +PATTERN=uniform +RATE=0.06660" -saif /tb_mesh_d/u_bench/dut/g_row[3]/g_col[3]/u_tile} }
  default   { error "saif_1212.tcl: give tb_mesh, tb_mesh_b, tb_mesh_c or tb_mesh_d after -tclargs" }
}
set sf_t0 [clock seconds]
source -notrace [file join $sf_here run.tcl]
# run.tcl leaves the SAIF in work/<testbench><define suffix>/<testbench>.saif
set sf_src [file join $sf_here work "$sf_tb$nb_wsuf" "$sf_tb.saif"]
if {![string match "* PASS *" " [lindex $nb_summary 0] "]} {
  puts "saif_1212.tcl: ERROR: the run did not PASS, no SAIF copied (see [file dirname $sf_src]/simulate.log)"
} elseif {![file exists $sf_src] || [file mtime $sf_src] < $sf_t0} {
  puts "saif_1212.tcl: ERROR: no new SAIF at $sf_src"
} else {
  file mkdir [file join $sf_root syn saif]
  set sf_dst [file join $sf_root syn saif "$sf_tb.saif"]
  file copy -force $sf_src $sf_dst
  puts [format "saif_1212.tcl: %s written (%.1f MB); copy syn/saif/ to the EDA machine" $sf_dst [expr {[file size $sf_dst] / 1e6}]]
}
