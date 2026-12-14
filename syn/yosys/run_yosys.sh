#!/usr/bin/env bash
# =============================================================================
# File      syn/yosys/run_yosys.sh                              Tracker: F68 (E11)
# Purpose   Open-source synthesis of the E11 tops (syn/rtl/syn_tops.sv): sv2v
#           turns the SystemVerilog into Verilog-2005 (D25), Yosys checks it
#           (no latches, no multiple drivers, no logic loops) and synthesizes
#           it. Without a liberty file the cells are Yosys generic gates (a
#           synthesizability check and a relative size); with LIBERTY=<file>
#           the flip-flops and gates map onto that library (Sky130 fallback).
# Usage     from the repository root:
#             syn/yosys/run_yosys.sh                  all nine tops
#             syn/yosys/run_yosys.sh syn_tile_d_v4    one or more tops
#             LIBERTY=sky130_fd_sc_hd__tt_025C_1v80.lib syn/yosys/run_yosys.sh
#           Needs sv2v and yosys on PATH (SV2V=... and YOSYS=... override).
# Output    syn/yosys/out/<top>.log (full log), <top>.stat (cell counts per
#           module), summary.csv (top, cells, flip-flops, latches, status)
# =============================================================================
set -uo pipefail
cd "$(dirname "$0")/../.." || exit 1
SV2V=${SV2V:-sv2v}
YOSYS=${YOSYS:-yosys}
OUT=syn/yosys/out
mkdir -p "$OUT"
TOPS=("$@")
[ ${#TOPS[@]} -eq 0 ] && TOPS=(syn_tile_a_v2 syn_tile_a_v4 syn_tile_b_v2 syn_tile_b_v4 \
                               syn_tile_c_v2 syn_tile_c_v4 syn_tile_d_v2 syn_tile_d_v4 syn_ctrl)

mapfile -t FILES < <(grep -vE '^\s*(//|$)' sim/files_rtl.f)
"$SV2V" -DSYNTHESIS "${FILES[@]}" syn/rtl/syn_tops.sv > "$OUT/all.v" || { echo "sv2v failed"; exit 1; }

MAP=""
STAT="stat"
if [ -n "${LIBERTY:-}" ]; then
  MAP="dfflibmap -liberty $LIBERTY; abc -liberty $LIBERTY; opt_clean;"
  STAT="stat -liberty $LIBERTY"
fi

echo "top,cells,flip_flops,latches,status" > "$OUT/summary.csv"
for t in "${TOPS[@]}"; do
  echo "run_yosys: $t"
  "$YOSYS" -q -l "$OUT/$t.log" -p "
    read_verilog $OUT/all.v
    hierarchy -check -top $t
    proc
    opt_clean
    tee -o $OUT/$t.check check
    select -assert-none t:\$dlatch t:\$adlatch t:\$dlatchsr
    synth -top $t
    $MAP
    tee -o $OUT/$t.stat $STAT
  " > /dev/null 2>&1
  rc=$?
  cells=$(awk '/=== design hierarchy ===/{h=1} h && /Number of cells:/{c=$4} END{print c}' "$OUT/$t.stat" 2>/dev/null)
  ffs=$(awk '/=== design hierarchy ===/{h=1} h && /\$_(S)?DFF/{s+=$2} END{print s+0}' "$OUT/$t.stat" 2>/dev/null)
  lat=$(grep -c "dlatch" "$OUT/$t.check" 2>/dev/null)
  st=$([ $rc -eq 0 ] && echo PASS || echo FAIL)
  grep -qiE "found logic loop|multiple conflicting drivers" "$OUT/$t.check" 2>/dev/null && st=FAIL
  echo "$t,${cells:-0},${ffs:-0},${lat:-0},$st" >> "$OUT/summary.csv"
done
awk -F, '{printf "%-16s %8s %8s %8s  %s\n", $1, $2, $3, $4, $5}' "$OUT/summary.csv"
