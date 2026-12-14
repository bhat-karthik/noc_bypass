#!/usr/bin/env bash
# =============================================================================
# File      syn/genus/run_power_1212.sh                         Tracker: F65 (E11)
# Purpose   E11 area, timing and power with switching activity: the four 4-VC
#           tiles at one clock that all of them meet, each with the SAIF of
#           its own 8x8 simulation (sim/vivado/saif_1212.tcl on the laptop),
#           then collect_syn.py (dynamic power scaled from the 100 MHz
#           testbench clock to this clock). The SAIFs are tile (3,3) cut out
#           of the whole-mesh recordings (14 Dec): top instance tile33 holds
#           the tile as u_tile, the same shape as syn_tile_*_v4, so the scope
#           is simply tile33.
#           Why 16 ns (62.5 MHz): in the 7 Dec runs B, C and D reach about
#           15.0 ns at best (fmax 65-67 MHz; the path runs slot counter ->
#           timetable -> bypass source -> input buffer, the same in all three)
#           and A 2.9 ns, so 16 ns is the fastest clock common to all four.
# Usage     from the repository root (the copy on the EDA machine), with Genus
#           on the PATH, after unpacking genus_power_kit_1214.tgz in the
#           repository root (syn/saif/<testbench>_tile33.saif and this file):
#             bash syn/genus/run_power_1212.sh                 16 ns, one at a time
#             JOBS=2 bash syn/genus/run_power_1212.sh          two at a time (two licences)
#             PERIOD_NS=20 bash syn/genus/run_power_1212.sh    if a slack is negative at 16 ns
# Output    syn/genus/runs/syn_tile_<a-d>_v4_p<period>/, results/synth/E11_*.csv
#           About 25-45 min a tile (7 Dec: 17-43 min).
# =============================================================================
set -u
cd "$(dirname "$0")/../.." || exit 1
command -v genus > /dev/null || { echo "run_power: genus is not on the PATH (source the Cadence setup first)"; exit 1; }
P=${PERIOD_NS:-16}
JOBS=${JOBS:-1}
TAG=p${P//./p}
for d in a b c d; do
  tb=tb_mesh; [ $d = a ] || tb=tb_mesh_$d
  [ -s syn/saif/${tb}_tile33.saif ] || { echo "run_power: syn/saif/${tb}_tile33.saif is missing (unpack genus_power_kit_1214.tgz in the repository root)"; exit 1; }
done
for d in a b c d; do
  tb=tb_mesh; [ $d = a ] || tb=tb_mesh_$d
  top=syn_tile_${d}_v4
  dir=syn/genus/runs/${top}_$TAG
  mkdir -p "$dir"
  echo "run_power: $(date +%H:%M) start $top, $P ns, syn/saif/${tb}_tile33.saif"
  ( TOP=$top TAG=$TAG PERIOD_NS=$P SAIF="$PWD/syn/saif/${tb}_tile33.saif" SAIF_SCOPE="tile33" \
      genus -batch -files syn/genus/run_genus.tcl -log "$dir/genus" > "$dir/stdout.txt" 2>&1
    echo "run_power: $(date +%H:%M) end   $top: $(grep -h -m1 -E '^power: (SAIF read|WARNING)|^run_genus: ERROR' "$dir/stdout.txt")" ) &
  while [ "$(jobs -rp | wc -l)" -ge "$JOBS" ]; do sleep 10; done
done
wait
python3 syn/tools/collect_syn.py || echo "run_power: collect_syn.py did not finish; send syn/genus/runs instead"
echo "run_power: the new rows (slack_ps must be >= 0 and power_source must say SAIF):"
head -1 results/synth/E11_summary.csv
grep "_v4_$TAG," results/synth/E11_summary.csv
echo "run_power: $(date +%H:%M) done; bring back: tar czf e11_power_$TAG.tgz syn/genus/runs/*_$TAG results/synth"
