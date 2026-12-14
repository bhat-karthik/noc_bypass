"""E12 + E12b: delivered packets over time in long runs at design B's knee (8x8, 4 VCs), three seeds.
Run: python3 chart_e12.py <E12_trace_all.csv> <E12b_trace_all.csv> <out.png>"""
import sys, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
COL = {'B': '#f47230', 'C': '#00b894', 'D': '#6a4ce2'}
NAME = {'B': 'B  BuffeRS', 'C': 'C  two-level, fixed', 'D': 'D  two-level, adaptive'}
INK, INK2, GRID = '#191919', '#666666', '#e6e6e6'
plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.edgecolor': '#bbbbbb',
                     'xtick.color': INK2, 'ytick.color': INK2, 'legend.frameon': False, 'savefig.dpi': 200})
a = pd.read_csv(sys.argv[1]); b = pd.read_csv(sys.argv[2])
knee = {'0.50': 0.1650, '0.75': 0.2178}
def series(p, d, s):
    if s == 1:
        t = a[a.run_id == f'E12_{d}_region{p}_k1.00']
    else:
        t = b[b.run_id == f'E12b_{d}_region{p}_k1.00_s{s}']
    return t[t.cycle <= 172032]
fig, axs = plt.subplots(2, 3, figsize=(12, 6.2), sharex=True)
for i, p in enumerate(['0.50', '0.75']):
    off = knee[p]
    for j, s in enumerate([1, 2, 3]):
        ax = axs[i, j]
        ax.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
        ax.axvspan(163.84, 173.84, color='#efefef', zorder=0)
        ax.axhline(off, color=INK2, lw=1, ls='--')
        for d in 'BCD':
            t = series(p, d, s)
            ax.plot(t.cycle / 1000, t.pkts_per_node_cycle, color=COL[d], lw=1.6, label=NAME[d])
        held = [d for d in 'BCD' if series(p, d, s).pkts_per_node_cycle.min() >= 0.5 * off]
        ax.set_title(f'{int(float(p)*100)} % local, seed {s}: ' + ('holds: ' + ', '.join(held) if held else 'all three jam'),
                     loc='left', fontsize=10, fontweight='bold', color=INK)
        ax.set_ylim(0, off * 1.2); ax.set_xlim(0, 175)
        if i == 1: ax.set_xlabel('Cycle (thousands)')
    axs[i, 0].set_ylabel('Delivered (packets/node/cycle)')
h, l = axs[0, 0].get_legend_handles_labels()
fig.legend(h, l, loc='upper left', bbox_to_anchor=(0.01, 0.935), ncol=3, fontsize=9)
fig.suptitle("E12 + E12b  8×8, long runs at design B's knee, same 163,840-cycle warm-up: at 75 % local C holds in 3 of 3 seeds and B jams in 3 of 3; at 50 % local C holds in 1 of 3",
             x=0.01, ha='left', fontsize=10, color=INK)
fig.text(0.01, 0.008, 'Packets delivered in each 4,096-cycle interval; dashed line = offered load; gray band = measurement window (the drain after it is not shown). '
         '"Holds" = never below half the offered load.', fontsize=8, color=INK2)
fig.tight_layout(rect=(0, 0.03, 1, 0.9))
fig.savefig(sys.argv[3]); print('written', sys.argv[3])
