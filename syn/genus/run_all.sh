#!/usr/bin/env bash
# =============================================================================
# File      syn/genus/run_all.sh                                Tracker: F65 (E11)
# Purpose   Run Genus on every E11 top, smallest first, then collect the
#           numbers into results/synth/ (syn/tools/collect_syn.py).
# Usage     from the repository root, with Genus on the PATH:
#             bash syn/genus/run_all.sh                    all nine, one at a time
#             JOBS=2 bash syn/genus/run_all.sh             two at a time (two licences)
#             bash syn/genus/run_all.sh syn_tile_d_v4      only the tops named
# Output    syn/genus/runs/<top>/ (see run_genus.tcl), results/synth/*.csv
# =============================================================================
set -u
cd "$(dirname "$0")/../.." || exit 1
command -v genus > /dev/null || { echo "run_all: genus is not on the PATH (source the Cadence setup first)"; exit 1; }
TOPS=("$@")
[ ${#TOPS[@]} -eq 0 ] && TOPS=(syn_ctrl syn_tile_a_v2 syn_tile_b_v2 syn_tile_c_v2 syn_tile_d_v2 \
                               syn_tile_a_v4 syn_tile_b_v4 syn_tile_c_v4 syn_tile_d_v4)
JOBS=${JOBS:-1}
for t in "${TOPS[@]}"; do
  d=syn/genus/runs/$t${TAG:+_$TAG}
  mkdir -p "$d"
  echo "run_all: $(date +%H:%M) start $t"
  ( TOP=$t genus -batch -files syn/genus/run_genus.tcl -log "$d/genus" > "$d/stdout.txt" 2>&1
    rc=$?
    if grep -q "^run_genus: ERROR" "$d/stdout.txt"; then rc=1; fi
    echo "run_all: $(date +%H:%M) end   $t (exit $rc)" ) &
  while [ "$(jobs -rp | wc -l)" -ge "$JOBS" ]; do sleep 10; done
done
wait
python3 syn/tools/collect_syn.py || echo "run_all: collect_syn.py did not finish; send me syn/genus/runs instead"
echo "run_all: $(date +%H:%M) ALL DONE"
