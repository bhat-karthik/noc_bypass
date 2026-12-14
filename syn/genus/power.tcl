# =============================================================================
# File      syn/genus/power.tcl                                 Tracker: F67 (E11)
# Purpose   Switching activity for the power reports. run_genus.tcl calls
#           e11_read_saif right after elaboration when SAIF is set: the SAIF
#           was recorded on one mesh tile by sim/vivado/run.tcl -saif, and RTL
#           names match best before synthesis renames anything. Without a SAIF
#           Genus uses its default activity (fine to compare designs, not for
#           absolute numbers).
#           The testbench clock is 100 MHz (mesh_bench: always #5), so SAIF
#           toggle rates are per 10 ns; collect_syn.py scales the dynamic power
#           to the 1 GHz target and keeps the raw numbers too.
# =============================================================================

proc e11_read_saif {file scope} {
  if {![file exists $file]} {
    puts "power: ERROR: SAIF not found: $file"
    return 0
  }
  # The scope is the SAIF instance whose child is u_tile, e.g.
  # tb_mesh_d/u_bench/dut/g_row[3]/g_col[3]. SAIF writers spell generate
  # blocks in different ways, so try a few.
  set scopes [list $scope]
  lappend scopes [string map {[ \\[ ] \\]} $scope]
  lappend scopes [string map {/ .} $scope]
  foreach s $scopes {
    if {![catch {read_activity_file -format SAIF -scope $s $file} err]} {
      puts "power: SAIF read with read_activity_file, scope '$s'"
      return 1
    }
    puts "power: read_activity_file -scope '$s': $err"
    if {![catch {read_saif -instance $s $file} err]} {
      puts "power: SAIF read with read_saif, instance '$s'"
      return 1
    }
    puts "power: read_saif -instance '$s': $err"
  }
  puts "power: WARNING: SAIF not read; power.rpt uses Genus's default activity"
  return 0
}
