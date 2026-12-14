"""Charts for E0_4x4, E1_4x4 and E5 (5 Dec 2026). Run: python3 charts.py <results dir> <out dir>"""
import sys, os
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

R, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
# reference categorical palette (light), fixed order: A, B, C, D
COL = {'A': '#257de0', 'B': '#f47230', 'C': '#00b894', 'D': '#6a4ce2'}
INK, INK2, GRID = '#191919', '#666666', '#e6e6e6'
NAME = {'A': 'A  XY baseline', 'B': 'B  BuffeRS', 'C': 'C  two-level, fixed', 'D': 'D  two-level, adaptive'}
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': '#bbbbbb', 'axes.labelcolor': INK, 'xtick.color': INK2,
                     'ytick.color': INK2, 'axes.titlesize': 11, 'axes.titleweight': 'bold', 'axes.titlecolor': INK,
                     'legend.frameon': False, 'savefig.dpi': 200, 'axes.spines.top': False, 'axes.spines.right': False})

def style(ax):
    ax.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)

def line(ax, x, y, d, **kw):
    ax.plot(x, y, color=COL[d], lw=1.6, marker='o', ms=4.5, mec='white', mew=0.8, **kw)

# ---------------------------------------------------------------- E0: latency curves (as [1] Fig. 11)
e0 = pd.read_csv(f'{R}/E0_4x4/E0_4x4.csv', na_values='-')
fig, axs = plt.subplots(1, 3, figsize=(11, 3.6), sharey=True)
for ax, pat in zip(axs, ['bitrot', 'transpose', 'shuffle']):
    style(ax)
    ax.axvspan(0.50, 0.52, color='#efefef', zorder=0)
    for d, sel in [('A', e0.design == 'A'), ('B', (e0.design == 'B') & (e0.b_max == 10))]:
        g = e0[sel & (e0.pattern == pat) & (e0.V == 4) & (e0.p_data == 0)].sort_values('rate')
        line(ax, g.rate, g.lat_avg, d, label=NAME[d])
    ax.set_yscale('log'); ax.set_ylim(10, 5000); ax.set_xlim(0, 0.54)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f'{v:,.0f}'))
    ax.set_title({'bitrot': 'Bit rotation', 'transpose': 'Transpose', 'shuffle': 'Shuffle'}[pat], loc='left')
    ax.set_xlabel('Offered load (packets/node/cycle)')
axs[0].set_ylabel('Average latency (cycles, log scale)')
axs[0].legend(loc='upper left', fontsize=9)
fig.suptitle('E0  4×4, 4 VCs, single-flit packets: design B reaches 3× zero-load latency at 0.46–0.52 (gray band: [1]’s saturation, 0.50–0.52)',
             x=0.01, ha='left', fontsize=11, color=INK)
fig.tight_layout(rect=(0, 0, 1, 0.93))
fig.savefig(f'{OUT}/E0_latency_vs_1.png'); plt.close(fig)

# ---------------------------------------------------------------- E0: bypass share vs [1] Fig. 13
fig, ax = plt.subplots(figsize=(6.4, 3.8)); style(ax)
ax.plot([0.20, 0.52], [49.0, 73.1], color=INK2, lw=1.2, ls='--', marker='s', ms=6, mfc='white', mec=INK2)
ax.text(0.205, 30, '[1] Fig. 13 (its two end points): 49 % → 73 %', fontsize=9, color=INK2)
lo, hi = 100, 0
for p, mk, lab in [(0.0, 'o', 'ours, single-flit packets'), (1/3, '^', 'ours, one third 5-flit')]:
    g = e0[(e0.design == 'B') & (e0.b_max == 10) & (e0.V == 4) & (abs(e0.p_data - p) < 0.01)]
    g = g.groupby('rate').byp_pkt.mean() * 100
    lo, hi = min(lo, g.min()), max(hi, g.max())
    ax.plot(g.index, g.values, color=COL['B'], lw=1.6, marker=mk, ms=5, mec='white', mew=0.8)
    ax.text(g.index[-1] + 0.006, g.values[-1], lab, fontsize=9, color=INK, va='center')
ax.set_yscale('log'); ax.set_ylim(0.05, 150); ax.set_xlim(0, 0.75)
ax.set_yticks([0.1, 1, 10, 100]); ax.set_yticklabels(['0.1 %', '1 %', '10 %', '100 %'])
ax.set_xticks([0, 0.1, 0.2, 0.3, 0.4, 0.5])
ax.set_xlabel('Offered load (packets/node/cycle)'); ax.set_ylabel('Packets delivered by bypass')
ax.set_title(f'E0  bypass share, design B (4×4, 4 VCs, B_MAX 10; mean of the 3 patterns)\n{lo:.1f}–{hi:.1f} % of packets, against [1]’s 49–73 %', loc='left', fontsize=10)
fig.tight_layout(); fig.savefig(f'{OUT}/E0_bypass_share_vs_1.png'); plt.close(fig)

# ---------------------------------------------------------------- E1 4x4: latency curves A-D, six patterns
e1 = pd.read_csv(f'{R}/E1_4x4/E1_4x4.csv', na_values='-')
e1['k'] = e1.run_id.str.extract(r'_k([0-9.]+)_')[0].astype(float)
m = e1.groupby(['pattern', 'design', 'k']).lat_avg.mean().reset_index()
fig, axs = plt.subplots(2, 3, figsize=(11, 6.2), sharex=True)
for ax, pat in zip(axs.flat, ['uniform', 'transpose', 'bitcomp', 'bitrot', 'shuffle', 'hotspot']):
    style(ax)
    for d in 'ABCD':
        g = m[(m.pattern == pat) & (m.design == d) & (m.k <= 0.8)].sort_values('k')
        if d == 'B':   # drawn wide underneath, so it shows as a halo where C and D lie on it
            ax.plot(g.k, g.lat_avg, color=COL['B'], lw=4.2, solid_capstyle='round', zorder=2.5, label=NAME[d])
        else:
            line(ax, g.k, g.lat_avg, d, label=NAME[d], zorder={'A': 2, 'C': 4, 'D': 5}[d])
    ax.set_title(pat, loc='left'); ax.set_xlim(0.05, 0.85)
    if pat in ('transpose', 'bitrot', 'shuffle'):
        ax.set_yscale('log'); lo_, hi_ = ax.get_ylim()
        tk = [t for t in (10, 20, 50, 100, 200, 500, 1000, 2000, 5000) if lo_ <= t <= hi_]
        ax.yaxis.set_major_locator(matplotlib.ticker.FixedLocator(tk))
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f'{v:,.0f}'))
        ax.yaxis.set_minor_locator(matplotlib.ticker.NullLocator())
        ax.text(0.03, 0.92, 'log scale', transform=ax.transAxes, ha='left', fontsize=8, color=INK2)
    else:
        ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(5, integer=True))
for ax in axs[1]: ax.set_xlabel("Offered load (fraction of design B's knee)")
for ax in axs[:, 0]: ax.set_ylabel('Average latency (cycles)')
h, l = axs[0, 0].get_legend_handles_labels()
fig.legend(h, l, loc='upper left', bbox_to_anchor=(0.01, 0.935), ncol=4, fontsize=9)
fig.suptitle('E1  4×4, 4 VCs, two seeds: designs C and D stay within 2 % of B below the knee; A (XY) saturates first under transpose, bit rotation, shuffle',
             x=0.01, ha='left', fontsize=10.5, color=INK)
fig.text(0.01, 0.008, "Mean of two seeds; points up to 0.8 of the knee; B (wide orange) lies under C and D. From 0.9 on, the network is not in steady state\nwithin the 10,000-cycle window, and design D's five-epoch warm-up makes its latency incomparable there; accepted throughput past the knee: B, C and D within 3 %.", fontsize=8, color=INK2)
fig.tight_layout(rect=(0, 0.045, 1, 0.89))
fig.savefig(f'{OUT}/E1_4x4_latency.png'); plt.close(fig)

# ---------------------------------------------------------------- E5: latency vs locality, and D's plan
e5 = pd.read_csv(f'{R}/E5/E5.csv', na_values='-')
e5['k'] = e5.run_id.str.extract(r'_k([0-9.]+)$')[0].astype(float)
e5['pl'] = e5.run_id.str.extract(r'_p([0-9.]+)_')[0].astype(float)
fig, axs = plt.subplots(1, 2, figsize=(11, 3.8))
ax = axs[0]; style(ax)
for d in 'BCD':
    for k, ls in [(0.9, '-'), (0.5, ':')]:
        g = e5[(e5.design == d) & (e5.k == k)].sort_values('pl')
        ax.plot(g.pl, g.lat_avg, color=COL[d], lw=1.6, ls=ls, marker='o', ms=4.5, mec='white', mew=0.8,
                label=NAME[d] if k == 0.9 else None)
ax.text(0.02, 44.5, '0.9 of the knee (solid)', fontsize=8.5, color=INK2); ax.text(0.02, 21.5, '0.5 of the knee (dotted)', fontsize=8.5, color=INK2)
ax.set_xlabel('Share of packets for the own region'); ax.set_ylabel('Average latency (cycles)')
ax.set_title('Latency: C and D within 1.5 % of B, except D at 75–90 %\nlocal and 0.9 load (2.5 % and 7 % lower)', loc='left', fontsize=10)
ax.legend(loc='upper right', fontsize=8.5); ax.set_ylim(15, 48)
ax = axs[1]; style(ax)
g = e5[(e5.design == 'D') & (e5.k == 0.9)].sort_values('pl')
ax.plot(g.pl, g.k_mean, color=COL['D'], lw=1.6, marker='o', ms=4.5, mec='white', mew=0.8)
for x, y, s in zip(g.pl, g.k_mean, g.share_L):
    ax.annotate(f'local phase {s*100:.0f} %', (x, y), textcoords='offset points', xytext=(0, -15) if abs(x-0.75) < 0.01 else (-4 if x == 0 else 0, 8),
                ha='left' if x == 0 else 'center', fontsize=8, color=INK)
ax.axhline(4, color=COL['C'], lw=1.2, ls='--'); ax.text(0.0, 4.25, 'C: fixed k_L = 4', fontsize=8.5, color=INK2)
ax.set_ylim(0, 11); ax.set_xlabel('Share of packets for the own region'); ax.set_ylabel('k_L, mean over the run (slots)')
ax.set_title("D's controller follows locality: k_L 1.8 → 8.9 slots,\nlocal phase 30 % → 69 % of cycles (0.9 load)", loc='left', fontsize=10)
fig.suptitle('E5  8×8 region traffic, 4 VCs: the plan adapts, but bypass carries under 0.6 % of packets, so latency barely moves',
             x=0.01, ha='left', fontsize=10.5, color=INK)
fig.tight_layout(rect=(0, 0, 1, 0.93))
fig.savefig(f'{OUT}/E5_locality.png'); plt.close(fig)
print('written:', sorted(os.listdir(OUT)))
