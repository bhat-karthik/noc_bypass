#!/usr/bin/env bash
# =============================================================================
# File      syn/genus/find_gpdk045.sh                           Tracker: F65 (E11)
# Purpose   List the liberty files on this machine that look like gpdk045
#           standard cells, so you can set GPDK045_LIB (syn/genus/setup.tcl).
# Usage     bash syn/genus/find_gpdk045.sh [folders to search]
# =============================================================================
ROOTS=("$@")
[ ${#ROOTS[@]} -eq 0 ] && ROOTS=(/home/install /opt /tools /cad /eda /apps /usr/local "$HOME")
echo "Searching ${ROOTS[*]} (takes up to a minute)..."
find "${ROOTS[@]}" -maxdepth 10 \( -iname "*.lib" -o -iname "*.lib.gz" \) 2>/dev/null \
  | grep -iE "gsclib045|gpdk045|45nm|/45/" | grep -viE "pad|/io|antenna" | sort | head -60
cat <<'EOF'

Pick the SLOW corner standard-cell file, for example
  .../gsclib045/timing/slow_vdd1v0_basicCells.lib   or   .../45nm/dig/lib/slow.lib
then, in the same terminal:
  bash/sh:   export GPDK045_LIB=/full/path/to/that.lib
  csh/tcsh:  setenv GPDK045_LIB /full/path/to/that.lib
(or put the path in syn/genus/setup.tcl). Nothing found? Tell me the
foundry folder your lab uses and I will point the search there.
EOF
