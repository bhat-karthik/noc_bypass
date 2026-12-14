# results/summary: the results page and the paper figures

`results/Results_Summary.html` is generated from the CSVs in `results/` by these scripts (14 Dec 2026).
Open it in any browser; every chart has a hover tooltip and its numbers in the table beside it.

| Script | What it does |
|---|---|
| `common.py` | loads `results/<sweep>/<sweep>.csv` and the traces; design colours; timetable arithmetic |
| `figs.py` | every chart, as inline SVG for the page and as vector PDF for `paper/figs/` |
| `run_figs.py` | draws all charts (writes `svgs.json` here and the PDFs in `paper/figs/`) |
| `frame_fig.py` | Fig. 1 of the paper (BuffeRS round against two-level frames) |
| `e11_power.py` | E11 power: reads `results/E11/E11_summary.csv` and `results/E11/p16_reports/`, writes `E11_power.csv` and `E11_power_blocks.csv` |
| `build_html.py` | writes `results/Results_Summary.html` |

Regenerate (Python 3 with matplotlib), from this folder:

    python3 e11_power.py
    python3 run_figs.py
    python3 frame_fig.py
    python3 build_html.py

E11 (synthesis) reads `results/E11/E11_summary.csv` (from `e11_runs_relaxed.tgz`, plus the four `*_p16` rows of the 14 Dec
Genus run with recorded switching activity, from `e11_power_p16.tgz`). The p16 reports kept for the paper are in
`results/E11/p16_reports/` (power, hierarchical power, timing, area, QoR, SAIF annotation); `e11_power.py` turns them into
power at 50 and 62.5 MHz, energy per cycle and a per-block breakdown. Genus reports power at the SAIF's 100 MHz activity
(`-use_clock_freq stim`), so P(f) = leakage + dynamic x f / 100 MHz.
