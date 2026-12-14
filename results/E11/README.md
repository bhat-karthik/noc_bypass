# E11: synthesis of one tile (Genus 21.14, gsclib045 v4.4 slow_vdd1v0)

Every tile row is synthesised from the RTL that all simulations used (D64: `sync_fifo` with GUARD = 0
for the credit-fed buffers).

| Rows of `E11_summary.csv` / `E11_blocks.csv` | Target | Run | Archive |
|---|---|---|---|
| `syn_tile_<d>_v2`, `syn_tile_<d>_v4` | 1 ns, timing-driven: area at 1 ns, slack, f_max | R-1204-04 (vlsi29, 4-7 Dec) | `e11_runs_fixed.tgz` |
| `*_relaxed` | 40 ns, area-driven: area (D66) | R-1204-05 (vlsi13, 4-7 Dec) | `e11_runs_relaxed.tgz` |
| `*_v4_p16` | 16 ns with SAIF activity of tile (3,3): power | R-1214-01 (vlsi13, 14 Dec) | `e11_power_p16.tgz`, reports in `p16_reports/` |
| `rr_arbiter`, `syn_ctrl` | 1 ns (blocks without FIFOs, so D64 does not change them) | R-1204-03 | `e11_runs_oldrtl.tgz` |

`E11_1ns_before_D64.csv` and `E11_1ns_before_D64_blocks.csv` keep the 1 ns rows of the RTL before D64
(R-1204-03, GUARD = 1), which the 13-14 Dec drafts of the results page and the paper used by mistake;
they are kept only as the record behind the issue of 4 Dec.

`E11_power.csv` and `E11_power_blocks.csv` are written by `results/summary/e11_power.py` from the p16 rows
and reports: power at 50 MHz and 62.5 MHz, energy per cycle and the power of each block. Genus reports
power at the SAIF's 100 MHz activity (`-use_clock_freq stim`), so P(f) = leakage + dynamic x f / 100 MHz.
