# E11 synthesis kit: Cadence Genus on gpdk045

Tracker files F65–F68. Nine synthesis tops: the tile of designs A, B, C and D with
2 and 4 VCs on 8×8 parameters (coordinates stay ports, D20), plus the design-D
controller. Every parameter is the value the experiments use (design A routes XY,
B–D adaptive; B_MAX 10, TIGHT, REGION_N 4, K_INIT 4, epoch 2^15; ejection buffer
25 flits in A, 38/48 in B–D with 2/4 VCs).

**Pre-check, 4 Dec (cloud):** all nine tops are Verilator `-Wall` lint clean and
synthesize through sv2v + Yosys 0.33 with no latches, no multiple drivers and no
logic loops. Generic-gate counts (not area; Genus gives the area):

| top | cells | flip-flops |
|---|---:|---:|
| syn_tile_a_v2 | 32,318 | 12,254 |
| syn_tile_a_v4 | 47,861 | 18,972 |
| syn_tile_b_v2 | 42,790 | 14,344 |
| syn_tile_b_v4 | 64,809 | 22,404 |
| syn_tile_c_v2 | 43,782 | 14,430 |
| syn_tile_c_v4 | 65,840 | 22,490 |
| syn_tile_d_v2 | 44,568 | 14,530 |
| syn_tile_d_v4 | 67,131 | 22,610 |
| syn_ctrl | 1,140 | 102 |

## Files

| file | what it does |
|---|---|
| `syn/rtl/syn_tops.sv` | the nine tops (wrappers around `tile` and `sched_ctrl`, instance `u_tile`/`u_ctrl`) |
| `syn/genus/setup.tcl` | library path, 1 GHz clock, link budget, effort: **the only file you may edit** |
| `syn/genus/constraints.sdc` | constraint template (F66); each run writes its filled copy |
| `syn/genus/run_genus.tcl` | synthesizes one top and writes its reports (F65) |
| `syn/genus/run_all.sh` | runs all nine, smallest first, then collects the numbers |
| `syn/genus/power.tcl` | reads a SAIF for power (F67) |
| `syn/genus/find_gpdk045.sh` | lists the gpdk045 liberty files on the machine |
| `syn/tools/collect_syn.py` | reports → `results/synth/E11_summary.csv`, `E11_blocks.csv`, and B against [1] |
| `syn/yosys/run_yosys.sh` | open-source fallback (F68): sv2v + Yosys, optional Sky130 liberty |
| `sim/vivado/run.tcl` | new option `-saif <scope>` records switching activity for power |

## The Genus session, step by step

All commands run **in the kit's root folder** (the one holding `rtl/`, `sim/`, `syn/`).

**0. Copy the kit.** Unzip `e11_synthesis_kit.zip` on the Genus machine (USB, scp
or git), then `cd` into it.

**1. Cadence setup.** Run your lab's setup command (for example
`source /home/install/cshrc`), then:

    genus -version

**2. The library.**

    bash syn/genus/find_gpdk045.sh

Pick the **slow** corner standard-cell file and, in the same terminal:

    setenv GPDK045_LIB /full/path/slow_vdd1v0_basicCells.lib      (csh/tcsh)
    export GPDK045_LIB=/full/path/slow_vdd1v0_basicCells.lib      (bash)

**3. Smoke test (about 1 minute).**

    mkdir -p syn/genus/runs/rr_arbiter
    env TOP=rr_arbiter genus -batch -files syn/genus/run_genus.tcl -log syn/genus/runs/rr_arbiter/genus

The last line must be `run_genus: ... done: .../runs/rr_arbiter`. Open
`syn/genus/runs/rr_arbiter/clocks.rpt`: the period must read 1000 ps (1 ns). If it
reads 1 ps, the library is in ps: tell me.

**4. All nine (about 2–3 hours one at a time).**

    bash syn/genus/run_all.sh
    env JOBS=2 bash syn/genus/run_all.sh        (if you have two Genus licences)

It prints a start and end time for each top. To run only some:
`bash syn/genus/run_all.sh syn_tile_b_v4 syn_tile_d_v4`.

**5. Send the results back.**

    tar czf e11_runs.tgz syn/genus/runs results/synth

Upload `e11_runs.tgz` here. If `python3` is missing on that machine the collect
step is skipped; I run it here.

## If something fails

| you see | do this |
|---|---|
| `invalid command name "read_libs"` or `"set_db"` | Genus started in its legacy interface: start it with `genus -stylus` (older versions: `genus -common_ui`) in the same command; still failing, send me `genus -version` |
| `run_genus: ERROR: library not found` | `GPDK045_LIB` is not set in this terminal (step 2) |
| `run_genus: ERROR: read_hdl` or `elaborate` | send `syn/genus/runs/<top>/genus.log` |
| `run_all: genus is not on the PATH` | run the Cadence setup (step 1) first |
| licence error | run one at a time (no `JOBS`) |

## Power (after area and timing look right)

Power needs switching activity from a simulation: E1 uniform traffic at half the
8×8 knee (rate 0.06660), one tile in the middle of the mesh, tile (3, 3).

**On the laptop**, Vivado Tcl console after `cd D:/noc_bypass`, one design per
Vivado window (about an hour each, all four at once):

    set argv {-test tb_mesh -seed 1 -define TB_MESH_N=8 -plus "+TEST=PERF +PATTERN=uniform +RATE=0.06660" -saif /tb_mesh/u_bench/dut/g_row[3]/g_col[3]/u_tile}; source -notrace sim/vivado/run.tcl
    set argv {-test tb_mesh_b -seed 1 -define TB_MESH_N=8 -plus "+TEST=PERF +PATTERN=uniform +RATE=0.06660" -saif /tb_mesh_b/u_bench/dut/g_row[3]/g_col[3]/u_tile}; source -notrace sim/vivado/run.tcl
    set argv {-test tb_mesh_c -seed 1 -define TB_MESH_N=8 -define TB_EPOCH=32768 -plus "+TEST=PERF +PATTERN=uniform +RATE=0.06660" -saif /tb_mesh_c/u_bench/dut/g_row[3]/g_col[3]/u_tile}; source -notrace sim/vivado/run.tcl
    set argv {-test tb_mesh_d -seed 1 -define TB_MESH_N=8 -define TB_EPOCH=32768 -plus "+TEST=PERF +PATTERN=uniform +RATE=0.06660" -saif /tb_mesh_d/u_bench/dut/g_row[3]/g_col[3]/u_tile}; source -notrace sim/vivado/run.tcl

Each prints `run.tcl: recording SAIF of ... to <path>.saif`. Copy the four `.saif`
files to the Genus machine, then for design D (and the same for A, B, C with
their tops, files and `tb_mesh`, `tb_mesh_b`, `tb_mesh_c` in the scope):

    mkdir -p syn/genus/runs/syn_tile_d_v4_power
    env TOP=syn_tile_d_v4 TAG=power SAIF=/path/tb_mesh_d.saif SAIF_SCOPE='tb_mesh_d/u_bench/dut/g_row[3]/g_col[3]' genus -batch -files syn/genus/run_genus.tcl -log syn/genus/runs/syn_tile_d_v4_power/genus

The log says which form of the SAIF command and scope worked. The testbench
clock is 100 MHz, so `collect_syn.py` scales the dynamic power to 1 GHz (the raw
numbers stay in the CSV).

## Optional runs

- Faster clock, to find the maximum frequency:
  `env TOP=syn_tile_d_v4 TAG=1p25ghz PERIOD_NS=0.8 genus -batch -files syn/genus/run_genus.tcl -log syn/genus/runs/syn_tile_d_v4_1p25ghz/genus`
  (make the folder first). `collect_syn.py` also derives fmax from the slack of every run.
- Yosys fallback: `bash syn/yosys/run_yosys.sh` (sv2v and yosys on the PATH);
  `env LIBERTY=/path/sky130_fd_sc_hd__tt_025C_1v80.lib bash syn/yosys/run_yosys.sh` maps onto Sky130.

## How the numbers compare with [1]

[1] (Fig. 18) reports the router alone: 117,028 µm² with 2 VCs and 168,044 µm²
with 4 VCs; input units 50.4 % / 64.1 % and crossbar 20.8 % / 14.4 % of the router;
BuffeRS units 4,305 / 4,436 µm² (3.7 % / 2.6 %). [1] used Design Compiler and does
not name its library, so expect the shares within about ±5 points, not the µm².
Our tile also holds the NI and the timetable; `collect_syn.py` separates the
router, the NI, the timetable, the reservation logic and the controller node, so
the router breakdown compares with [1] directly.
