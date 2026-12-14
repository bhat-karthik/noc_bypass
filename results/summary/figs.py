"""Every chart, drawn once per target: 'html' (inline SVG with tokenised colours and
hover titles) and 'paper' (vector PDF for the IEEE draft)."""
import io, re, os, html as H
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, LogLocator, NullFormatter, MaxNLocator
from common import *

OUT_PAPER = os.path.join(PAPER, 'figs')
os.makedirs(OUT_PAPER, exist_ok=True)


class Fig:
    def __init__(self, mode, w, h, nrows=1, ncols=1, sharey=False, sharex=False):
        self.mode = mode
        base = 9.5 if mode == 'html' else 7.5
        plt.rcParams.update({
            'font.family': 'DejaVu Sans', 'font.size': base, 'axes.titlesize': base,
            'axes.labelsize': base, 'xtick.labelsize': base - 1, 'ytick.labelsize': base - 1,
            'legend.fontsize': base - 1, 'svg.fonttype': 'none', 'pdf.fonttype': 42,
            'axes.edgecolor': AXIS, 'axes.labelcolor': INK2, 'xtick.color': INK2,
            'ytick.color': INK2, 'text.color': INK, 'axes.titlecolor': INK,
            'axes.linewidth': 0.8, 'xtick.major.width': 0.8, 'ytick.major.width': 0.8,
            'xtick.minor.width': 0.6, 'ytick.minor.width': 0.6,
            'axes.spines.top': False, 'axes.spines.right': False,
            'lines.linewidth': 1.8 if mode == 'html' else 1.2,
        })
        self.fig, axs = plt.subplots(nrows, ncols, figsize=(w, h), sharey=sharey,
                                     sharex=sharex, squeeze=False)
        self.axs = [a for row in axs for a in row]
        for a in self.axs:
            a.grid(True, which='major', color=GRID, linewidth=0.8)
            a.set_axisbelow(True)
        self.tips = {}
        self.n = 0

    def ms(self):
        return 6 if self.mode == 'html' else 3.6

    def line(self, ax, d, xs, ys, tips=None, label=None, lw=None):
        pts = [(x, y) for x, y in zip(xs, ys) if y is not None]
        if not pts:
            return
        X, Y = zip(*pts)
        ax.plot(X, Y, color=COL[d], ls=LS[d], lw=lw, label=label,
                marker=None if self.mode == 'html' else MARK[d],
                ms=self.ms(), mfc='white' if d in 'AC' else COL[d], mec=COL[d], mew=0.9)
        if self.mode == 'html':
            for i, (x, y) in enumerate(pts):
                gid = f'tt{self.n}'
                self.n += 1
                ax.plot([x], [y], marker=MARK[d], ms=self.ms(), color=COL[d],
                        mfc='white' if d in 'AC' else COL[d], mec=COL[d], mew=1.2,
                        ls='none', gid=gid)
                self.tips[gid] = tips[i] if tips else f'{SHORT[d]}: {y:g}'

    def bar(self, ax, d, x, y, width, tip=None, hatch=None, color=None, label=None):
        c = color or COL[d]
        gid = f'tt{self.n}'
        self.n += 1
        ax.bar([x], [y], width=width, color=c, edgecolor='white', linewidth=1.0,
               hatch=hatch, gid=gid if self.mode == 'html' else None, label=label, zorder=2)
        if self.mode == 'html':
            self.tips[gid] = tip or f'{y:g}'

    def dot(self, ax, d, x, y, tip=None, marker=None):
        gid = f'tt{self.n}'
        self.n += 1
        ax.plot([x], [y], marker=marker or MARK[d], ms=self.ms() * 0.9, ls='none',
                color=INK, mfc='white', mec=INK, mew=0.9, zorder=3,
                gid=gid if self.mode == 'html' else None)
        if self.mode == 'html':
            self.tips[gid] = tip or f'{y:g}'

    def finish(self, name, legend_ax=None, legend_kw=None, tight=True):
        if legend_ax is not None:
            leg = legend_ax.legend(**(legend_kw or {}))
            leg.get_frame().set_linewidth(0)
        if tight:
            self.fig.tight_layout(pad=0.4)
        if self.mode == 'paper':
            p = os.path.join(OUT_PAPER, name + '.pdf')
            self.fig.savefig(p, bbox_inches='tight', pad_inches=0.02)
            plt.close(self.fig)
            return p
        buf = io.StringIO()
        self.fig.savefig(buf, format='svg', transparent=True, bbox_inches='tight', pad_inches=0.04)
        plt.close(self.fig)
        svg = buf.getvalue()
        svg = svg[svg.index('<svg'):]
        for gid, t in self.tips.items():
            svg = re.sub(r'(<g id="%s"[^>]*>)' % gid, r'\1<title>%s</title>' % H.escape(t).replace('\\', '\\\\'), svg, count=1)
        rep = {INK: 'var(--ink)', INK2: 'var(--ink2)', GRID: 'var(--grid)', AXIS: 'var(--axis)',
               '#ffffff': 'var(--surface)'}
        for d in DES:
            rep[COL[d]] = 'var(%s)' % TOKEN[d]
        for k, v in rep.items():
            svg = svg.replace(k, v).replace(k.upper(), v)
        svg = re.sub(r'width="[0-9.]+pt" height="[0-9.]+pt"', 'width="100%"', svg, count=1)
        svg = svg.replace('<svg ', '<svg role="img" aria-label="%s" ' % H.escape(name), 1)
        return svg


def _tick(v, _=None):
    # whole numbers with thousands separators; one decimal only where a tick needs it
    if v >= 1 and abs(v - round(v)) < 1e-6:
        return f'{v:,.0f}'
    return f'{v:,.1f}' if v >= 1 else f'{v:g}'


def logfmt(ax, axis='y', subs=(1.0, 2.0, 5.0)):
    a = ax.yaxis if axis == 'y' else ax.xaxis
    lo, hi = ax.get_ylim() if axis == 'y' else ax.get_xlim()
    if lo > 0 and hi / lo < 3:
        # less than half a decade in view: 1-2-5 ticks would miss it, so use linear-style nice steps
        a.set_major_locator(MaxNLocator(nbins=5, steps=[1, 2, 2.5, 5, 10]))
    else:
        a.set_major_locator(LogLocator(base=10, subs=subs))
    a.set_major_formatter(FuncFormatter(_tick))
    a.set_minor_formatter(NullFormatter())
    a.set_minor_locator(LogLocator(base=10, subs=()))


def endlabel(ax, d, x, y, text, dy=0, fs=None):
    ax.annotate(text, (x, y), xytext=(4, dy), textcoords='offset points', va='center',
                color=INK2, fontsize=fs or plt.rcParams['font.size'] - 1.5)


# --------------------------------------------------------------------------------
# E1: latency against load, designs A-D, six patterns (latency curves end at 0.8, D67)
def fig_e1(mode, mesh):
    rs = load('E1_4x4' if mesh == 4 else 'E1_8x8')
    w, h = (10.5, 5.2) if mode == 'html' else (7.16, 3.3)
    F = Fig(mode, w, h, 2, 3)
    for i, p in enumerate(PATS6):
        ax = F.axs[i]
        for d in DES:
            pts = sorted({r['k'] for r in rs if r['pattern'] == p and r['design'] == d and r['k'] <= 0.8001})
            ys = [mean([r['lat'] for r in rs if r['pattern'] == p and r['design'] == d and r['k'] == k]) for k in pts]
            tips = [f'{SHORT[d]}, {PAT_NAME[p]}, {k:.2f} of knee: {y:.1f} cycles' for k, y in zip(pts, ys)]
            F.line(ax, d, pts, ys, tips, label=NAME[d])
        ax.set_yscale('log')
        logfmt(ax)
        ax.set_title(PAT_NAME[p], loc='left')
        if i % 3 == 0:
            ax.set_ylabel('Mean latency (cycles)')
        if i >= 3:
            ax.set_xlabel('Offered load (fraction of knee)')
        ax.set_xlim(0.05, 0.85)
    F.fig.legend(*F.axs[0].get_legend_handles_labels(), loc='upper center', ncol=4,
                 frameon=False, bbox_to_anchor=(0.5, 1.04))
    F.fig.tight_layout(rect=(0, 0, 1, 0.94), pad=0.4)
    return F.finish(f'e1_latency_{mesh}x{mesh}', tight=False)


# Turn intervals against mesh size (analytic = measured for C, D)
def turn_data():
    rows_ = []
    for n, kC, Cl, Cg, Dl, Dg in [(4, 3, 148, 1480, 306, 1480), (8, 4, 1651, 21708, 3660, 21708),
                                   (16, 14, 1877, 298248, 11660, 190729)]:
        rows_.append(dict(n=n, B=tt(n)['R'], kC=kC, CL=Cl, CG=Cg, DL=Dl, DG=Dg))
    return rows_


def fig_turns(mode):
    T = turn_data()
    w, h = (7.0, 3.4) if mode == 'html' else (3.5, 2.35)
    F = Fig(mode, w, h)
    ax = F.axs[0]
    bw = 0.17
    series = [('B', 'B', 'B: one round R', None), ('C', 'CL', 'C: local pair (worst)', None),
              ('D', 'DL', 'D at k=1: local pair (worst)', None), ('C', 'CG', 'C: global pair (worst)', '////'),
              ('D', 'DG', 'D at k=1: global pair (worst)', '////')]
    for j, (d, key, lab, hatch) in enumerate(series):
        for i, t in enumerate(T):
            x = i + (j - 2) * bw
            F.bar(ax, d, x, t[key], bw * 0.92, hatch=hatch,
                  tip=f'{t["n"]}x{t["n"]} mesh, {lab}: {t[key]:,} cycles',
                  label=lab if i == 0 else None)
    ax.set_yscale('log')
    logfmt(ax)
    ax.set_xticks(range(3))
    ax.set_xticklabels([f'{t["n"]}×{t["n"]}' for t in T])
    ax.set_ylabel('Cycles between bypass turns')
    ax.set_ylim(80, 6e5)
    logfmt(ax, subs=(1.0,))
    F.fig.legend(*ax.get_legend_handles_labels(), loc='upper center', ncol=2 if mode == 'paper' else 3,
                 frameon=False, bbox_to_anchor=(0.5, 1.0), fontsize=plt.rcParams['font.size'] - (1.6 if mode == 'paper' else 1),
                 columnspacing=0.8, handlelength=1.4)
    F.fig.tight_layout(rect=(0, 0, 1, 0.80 if mode == 'paper' else 0.86), pad=0.4)
    return F.finish('turn_intervals', tight=False)


# E5: what k_L the controller picks, and the local turn bound that follows
def fig_e5(mode):
    rs = load('E5')
    shares = [0.0, 0.25, 0.5, 0.75, 0.9]
    def get(d, p, k, f):
        v = [r[f] for r in rs if r['design'] == d and abs(float(r['run_id'].split('_p')[1][:4]) - p) < 1e-6 and r['k'] == k]
        return v[0] if v else None
    w, h = (9.5, 3.3) if mode == 'html' else (3.5, 3.6)
    F = Fig(mode, w, h, 1 if mode == 'html' else 2, 2 if mode == 'html' else 1)
    ax = F.axs[0]
    for d in 'CD':
        ys = [get(d, p, 0.9, 'km') for p in shares]
        F.line(ax, d, shares, ys, [f'{SHORT[d]}, local share {p:.2f}: mean k_L {y:.2f}' for p, y in zip(shares, ys)], label=NAME[d])
    ax.set_xlabel('Share of packets inside the source region')
    ax.set_ylabel('Mean local slots per frame, $k_L$')
    ax.set_title('(a) $k_L$ chosen by the controller (8×8, 0.9 of knee)', loc='left')
    ax.legend(frameon=False, loc='upper left')
    ax = F.axs[1]
    for d in 'BCD':
        ys = [get(d, p, 0.9, 'byp') * 100 for p in shares]
        F.line(ax, d, shares, ys, [f'{SHORT[d]}, local share {p:.2f}: {y:.2f}% of packets bypass' for p, y in zip(shares, ys)], label=NAME[d])
    ax.set_xlabel('Share of packets inside the source region')
    ax.set_ylabel('Packets delivered by bypass (%)')
    ax.set_title('(b) Bypass share at 0.9 of knee', loc='left')
    ax.legend(frameon=False, loc='upper left')
    return F.finish('e5_controller')


# E6: k_L following phase traffic
def fig_e6(mode):
    w, h = (9.5, 3.0) if mode == 'html' else (3.5, 2.2)
    F = Fig(mode, w, h)
    ax = F.axs[0]
    styles = {'E6_D_per100000_k0.50': ('D', '-', 'phase period 100,000 cycles'),
              'E6_D_per300000_k0.50': ('D', ':', 'phase period 300,000 cycles')}
    for rid, (d, ls, lab) in styles.items():
        t = trace(rid)
        xs = [p['cycle'] / 1000 for p in t]
        ys = [p['kL'] for p in t]
        ax.step(xs, ys, where='post', color=COL[d], ls=ls, lw=1.6 if mode == 'html' else 1.0, label=f'D, {lab}')
    ax.set_xlabel('Time (thousand cycles)')
    ax.set_ylabel('$k_L$ at tile 0')
    ax.set_yticks([1, 2, 3, 4])
    ax.set_ylim(0.6, 4.6)
    F.fig.legend(*ax.get_legend_handles_labels(), loc='upper center', ncol=2, frameon=False, bbox_to_anchor=(0.5, 1.0),
                 fontsize=plt.rcParams['font.size'] - (1.5 if mode == 'paper' else 0.5))
    F.fig.tight_layout(rect=(0, 0, 1, 0.86), pad=0.4)
    return F.finish('e6_trace', tight=False)


# E9: hotspot tail latency, 200,000-cycle windows
def fig_e9(mode):
    rs = load('E9')
    w, h = (9.5, 3.2) if mode == 'html' else (3.5, 2.0)
    F = Fig(mode, w, h, 1, 2)
    for ax, f, lab in [(F.axs[0], 'p99', '99th-percentile latency'), (F.axs[1], 'lat_flow_max', 'Worst flow mean latency')]:
        for i, d in enumerate('BCD'):
            vals = [fnum(r[f]) for r in rs if r['design'] == d and r['k'] == 0.9]
            F.bar(ax, d, i, mean(vals), 0.62, tip=f'{SHORT[d]}: mean of 2 seeds {mean(vals):.0f} cycles')
            for s, v in enumerate(vals):
                F.dot(ax, d, i + (s - 0.5) * 0.18, v, tip=f'{SHORT[d]}, seed {s + 1}: {v:.0f} cycles', marker='o')
        ax.set_xticks(range(3))
        ax.set_xticklabels(['B', 'C', 'D'])
        ax.set_ylabel(lab + ' (cycles)')
        ax.set_title(('(a) ' if f == 'p99' else '(b) ') + lab, loc='left')
    return F.finish('e9_hotspot')


# E12 + E12b: stability at the knee with equal warm-ups (8x8)
def fig_stability(mode):
    a = load('E12') + load('E12b')
    groups = [('region0.75', 1.0, 'Region-local 0.75'), ('region0.50', 1.0, 'Region-local 0.5'),
              ('uniform', 1.0, 'Uniform')]
    w, h = (9.5, 3.4) if mode == 'html' else (3.5, 2.3)
    F = Fig(mode, w, h)
    ax = F.axs[0]
    for gi, (g, k, lab) in enumerate(groups):
        for j, d in enumerate('BCD'):
            vals = [r['acc'] for r in a if r['design'] == d and r['k'] == k and
                    (g in r['run_id'] if g != 'uniform' else '_uniform_' in r['run_id'])]
            x = gi + (j - 1) * 0.26
            F.bar(ax, d, x, mean(vals), 0.24, tip=f'{lab}, {SHORT[d]}: mean accepted/offered {mean(vals):.2f} over {len(vals)} seed(s)',
                  label=NAME[d] if gi == 0 else None)
            for s, v in enumerate(vals):
                F.dot(ax, d, x + (s - (len(vals) - 1) / 2) * 0.06, v, tip=f'{lab}, {SHORT[d]}, seed {s + 1}: {v:.2f}', marker='o')
    ax.set_xticks(range(3))
    ax.set_xticklabels([g[2] for g in groups])
    ax.set_ylabel('Accepted / offered at 1.0 × knee')
    ax.set_ylim(0, 1.08)
    return F.finish('e12_stability', legend_ax=ax, legend_kw=dict(loc='upper right', frameon=False))


# Equal warm-ups: the near-knee gap disappears
def warm_data():
    e1 = {r['run_id']: r for r in load('E1_4x4')}
    e15 = {r['run_id']: r for r in load('E15')}
    e18 = {r['run_id']: r for r in load('E1_8x8')}
    e17 = {r['run_id']: r for r in load('E17')}
    e2 = {r['run_id']: r for r in load('E2_16x16')}
    e14 = {r['run_id']: r for r in load('E14')}
    out = []
    for p in ['transpose', 'shuffle', 'bitrot']:
        out.append(dict(cfg=f'4×4 {PAT_NAME[p].lower()}, 0.9', B0=e1[f'E1_4x4_B_{p}_k0.90_s1']['lat'],
                        B=e15[f'E15_4x4_B_{p}_k0.90_s1']['lat'], D=e15[f'E15_4x4_D_{p}_k0.90_s1']['lat']))
    for p in ['transpose', 'shuffle']:
        out.append(dict(cfg=f'8×8 {PAT_NAME[p].lower()}, 0.9', B0=e18[f'E1_8x8_B_{p}_k0.90_s1']['lat'],
                        B=e17[f'E17_8x8_B_{p}_k0.90']['lat'], D=e17[f'E17_8x8_D_{p}_k0.90']['lat']))
    out.append(dict(cfg='16×16 transpose, 0.8', B0=e2['E2_16x16_B_transpose_k0.80']['lat'],
                    B=e14['E14_16x16_B_transpose_k0.80']['lat'], D=e14['E14_16x16_D_transpose_k0.80']['lat']))
    return out


def fig_warm(mode):
    W = warm_data()
    w, h = (9.5, 3.6) if mode == 'html' else (3.5, 2.5)
    F = Fig(mode, w, h)
    ax = F.axs[0]
    for i, r in enumerate(W):
        F.bar(ax, 'B', i - 0.27, r['B0'], 0.25, color='#fbc8ac' if mode == 'paper' else None, hatch='////',
              tip=f'{r["cfg"]}: B, 2,000-cycle warm-up: {r["B0"]:.0f} cycles', label='B, 2,000-cycle warm-up' if i == 0 else None)
        F.bar(ax, 'B', i, r['B'], 0.25, tip=f'{r["cfg"]}: B with D\'s warm-up: {r["B"]:.0f} cycles',
              label="B, D's warm-up" if i == 0 else None)
        F.bar(ax, 'D', i + 0.27, r['D'], 0.25, tip=f'{r["cfg"]}: D: {r["D"]:.0f} cycles', label='D' if i == 0 else None)
    ax.set_xticks(range(len(W)))
    short = {'transpose': 'transp.', 'shuffle': 'shuffle', 'bit rotation': 'bit rot.'}
    labs = []
    for r in W:
        mesh, rest = r['cfg'].split(' ', 1)
        pat = rest.split(',')[0]
        labs.append(mesh + '\n' + short.get(pat, pat))
    ax.set_xticklabels(labs, fontsize=plt.rcParams['font.size'] - (1.2 if mode == 'paper' else 0.5))
    ax.set_ylabel('Mean latency (cycles)')
    # legend above the axes: inside, it covered the tallest bars (4x4 shuffle)
    return F.finish('warmup', legend_ax=ax, legend_kw=dict(loc='lower left', bbox_to_anchor=(0.0, 1.0), ncol=3, frameon=False,
                                                            columnspacing=1.0, handlelength=1.6, borderaxespad=0.2))


# E2 (+E14): latency at 0.8 of the knee and bypass share, by mesh size
def scale_data():
    a = load('E2_4x4_8x8') + load('E2_16x16')
    d16 = {r['run_id']: r for r in load('E14')}
    def get(n, d, p, k, f):
        if n == 16 and (d == 'D' or (p == 'transpose' and abs(k - 0.8) < 1e-9)):
            r = d16.get(f'E14_16x16_{d}_{p}_k{k:.2f}')
            return r[f] if r else None
        cand = [r for r in a if r['N'] == n and r['design'] == d and r['pattern'] == p and r['k'] == k]
        return cand[0][f] if cand else None
    return get


def fig_scale(mode):
    get = scale_data()
    w, h = (10.5, 3.3) if mode == 'html' else (7.16, 2.1)
    F = Fig(mode, w, h, 1, 3)
    for i, p in enumerate(['uniform', 'transpose', 'region']):
        ax = F.axs[i]
        for d in 'BCD':
            xs = [4, 8, 16]
            ys = [get(n, d, p, 0.8, 'byp') * 100 for n in xs]
            F.line(ax, d, [0, 1, 2], ys, [f'{SHORT[d]}, {n}x{n}, {PAT_NAME[p]}, 0.8 of knee: {y:.3f}% bypassed' for n, y in zip(xs, ys)], label=NAME[d])
        ax.set_yscale('log')
        ax.set_xticks([0, 1, 2])
        ax.set_xticklabels(['4×4', '8×8', '16×16'])
        ax.set_title(PAT_NAME[p] + ', 0.8 of knee', loc='left')
        if i == 0:
            ax.set_ylabel('Packets bypassed (%)')
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:g}'))
    F.fig.legend(*F.axs[0].get_legend_handles_labels(), loc='upper center', ncol=3, frameon=False, bbox_to_anchor=(0.5, 1.06))
    F.fig.tight_layout(rect=(0, 0, 1, 0.9), pad=0.4)
    return F.finish('scale_bypass', tight=False)


# E0: our BuffeRS against design A, as in [1]
def fig_e0(mode):
    rs = load('E0_4x4')
    w, h = (10.5, 3.2) if mode == 'html' else (7.16, 2.0)
    F = Fig(mode, w, h, 1, 3, sharey=True)
    for i, p in enumerate(['bitrot', 'shuffle', 'transpose']):
        ax = F.axs[i]
        for d in 'AB':
            sel = sorted([r for r in rs if r['design'] == d and r['pattern'] == p and r['V'] == '4' and
                          r['p_data'].startswith('0.0') and r['b_max'] in ('10', '-')], key=lambda r: float(r['rate']))
            xs = [float(r['rate']) for r in sel]
            ys = [r['lat'] for r in sel]
            F.line(ax, d, xs, ys, [f'{SHORT[d]}, {PAT_NAME[p]}, {x:.2f} packets/node/cycle: {y:.1f} cycles' for x, y in zip(xs, ys)], label=NAME[d])
        ax.set_yscale('log')
        logfmt(ax)
        ax.set_title(PAT_NAME[p] + ' (4×4, 4 VCs, single-flit)', loc='left')
        ax.set_xlabel('Injection rate (packets/node/cycle)')
        if i == 0:
            ax.set_ylabel('Mean latency (cycles)')
    F.axs[0].legend(frameon=False, loc='upper left')
    return F.finish('e0_reproduction')


# E10: robustness to stalling sinks
def fig_e10(mode):
    rs = load('E10')
    w, h = (9.5, 3.2) if mode == 'html' else (3.5, 2.0)
    F = Fig(mode, w, h, 1, 2, sharey=False)
    for i, V in enumerate(['1', '4']):
        ax = F.axs[i]
        for d in 'BD':
            sel = sorted([r for r in rs if r['design'] == d and r['V'] == V and r['k'] == 0.9], key=lambda r: float(r['run_id'].split('_st')[1][:4]))
            xs = [float(r['run_id'].split('_st')[1][:4]) * 100 for r in sel]
            ys = [r['lat'] for r in sel]
            F.line(ax, d, xs, ys, [f'{SHORT[d]}, {V} VC, 0.9 of knee, stall {x:.0f}%: {y:.1f} cycles, 0 packets lost' for x, y in zip(xs, ys)],
                   label=NAME[d])
        ax.set_xlabel('Chance a sink stalls per cycle (%)')
        ax.set_xticks([0, 5, 10, 20])
        ax.set_title(f'{V} VC{"s" if V != "1" else ""} per port, 0.9 of knee', loc='left')
        if i == 0:
            ax.set_ylabel('Mean latency (cycles)')
        ax.set_ylim(0, None)
    F.axs[0].legend(frameon=False, loc='upper left')
    return F.finish('e10_stalls')


# E11: area by block, 4-VC and 2-VC tiles
def e11_rows():
    rs = rows(E11CSV)
    return {r['run']: r for r in rs}


def fig_e11(mode):
    S = e11_rows()
    w, h = (9.5, 3.2) if mode == 'html' else (3.5, 2.2)
    F = Fig(mode, w, h)
    ax = F.axs[0]
    labs = []
    for i, (d, v) in enumerate([(d, v) for v in ('4', '2') for d in 'ABCD']):
        r = S[f'syn_tile_{d.lower()}_v{v}_relaxed']
        tot = fnum(r['area_um2']) / 1000
        router = fnum(r['router_um2']) / 1000
        byp = fnum(r['bypass_units_um2']) / 1000
        ctrl = fnum(r['ctrl_node_um2']) / 1000
        other = tot - router - byp - ctrl
        x = i + (0.6 if v == '2' else 0)
        bottom = 0
        parts = [('router', router, None, 1.0), ('bypass units', byp, '////', 0.7), ('controller', ctrl, 'xxxx', 0.45), ('NI and other', other, '....', 0.25)]
        for part, val, hatch, alpha in parts:
            if mode == 'html':
                hatch = None
            gid = f'tt{F.n}'
            F.n += 1
            ax.bar([x], [val], bottom=[bottom], width=0.62, color=COL[d], edgecolor='white', linewidth=1.0,
                   hatch=hatch, alpha=alpha if mode == 'html' else (1.0 if part == 'router' else 0.75),
                   gid=gid if mode == 'html' else None, zorder=2)
            F.tips[gid] = f'{SHORT[d]}, {v} VCs, {part}: {val:,.1f} thousand µm²'
            bottom += val
        ax.annotate(f'{tot:.0f}', (x, tot), xytext=(0, 2), textcoords='offset points', ha='center',
                    fontsize=plt.rcParams['font.size'] - 2, color=INK2)
        labs.append((x, f'{d}\n{v} VC'))
    ax.set_xticks([l[0] for l in labs])
    ax.set_xticklabels([l[1] for l in labs], fontsize=plt.rcParams['font.size'] - 1.5)
    ax.set_ylabel('Tile area (thousand µm²)')
    ax.set_ylim(0, 270)
    from matplotlib.patches import Patch
    hs = [Patch(facecolor=INK2, alpha=a if mode == 'html' else 0.55, hatch=None if mode == 'html' else h, edgecolor='white', label=p)
          for p, a, h in [('router', 1.0, None), ('bypass units', 0.7, '////'), ('controller', 0.45, 'xxxx'), ('NI and other', 0.25, '....')]]
    leg = ax.legend(handles=hs, loc='upper right', frameon=False, ncol=2)
    return F.finish('e11_area')


# ---- paper-only combined figures (three panels in a row, full text width)
def fig_ctrl_combo():
    rs = load('E5')
    shares = [0.0, 0.25, 0.5, 0.75, 0.9]
    def get(d, p, f):
        v = [r[f] for r in rs if r['design'] == d and abs(float(r['run_id'].split('_p')[1][:4]) - p) < 1e-6 and r['k'] == 0.9]
        return v[0] if v else None
    F = Fig('paper', 7.16, 2.05, 1, 3)
    ax = F.axs[0]
    for d in 'CD':
        F.line(ax, d, shares, [get(d, p, 'km') for p in shares], label=NAME[d])
    ax.set_xlabel('Share of packets inside their region'); ax.set_ylabel('Mean $k_L$')
    ax.set_title('(a) Plan chosen (0.9 of knee)', loc='left'); ax.legend(frameon=False, loc='upper left', fontsize=6.2)
    ax = F.axs[1]
    for d in 'BCD':
        F.line(ax, d, shares, [get(d, p, 'byp') * 100 for p in shares], label=NAME[d])
    ax.set_xlabel('Share of packets inside their region'); ax.set_ylabel('Packets bypassed (%)')
    ax.set_title('(b) Bypass share (0.9 of knee)', loc='left'); ax.legend(frameon=False, loc='upper left', fontsize=6.2)
    ax = F.axs[2]
    for rid, ls, lab in [('E6_D_per100000_k0.50', '-', 'period 100k'), ('E6_D_per300000_k0.50', ':', 'period 300k')]:
        t = trace(rid)
        ax.step([p['cycle'] / 1000 for p in t], [p['kL'] for p in t], where='post', color=COL['D'], ls=ls, lw=1.0, label=f'D, {lab}')
    ax.set_xlabel('Time (thousand cycles)'); ax.set_ylabel('$k_L$ at tile 0'); ax.set_yticks([1, 2, 3, 4]); ax.set_ylim(0.6, 4.7)
    ax.set_title('(c) Phase traffic (0.5 of knee)', loc='left'); ax.legend(frameon=False, loc='center right', fontsize=6.2)
    return F.finish('ctrl_combo')


def fig_tail_combo():
    rs = load('E9')
    F = Fig('paper', 7.16, 2.05, 1, 3)
    for ax, f, lab, t in [(F.axs[0], 'p99', '99th-percentile latency', '(a)'), (F.axs[1], 'lat_flow_max', 'Worst-flow mean latency', '(b)')]:
        for i, d in enumerate('BCD'):
            vals = [fnum(r[f]) for r in rs if r['design'] == d and r['k'] == 0.9]
            ax.bar([i], [mean(vals)], width=0.62, color=COL[d], edgecolor='white', zorder=2)
            for s, v in enumerate(vals):
                ax.plot([i + (s - 0.5) * 0.18], [v], 'o', ms=3.2, mfc='white', mec=INK, mew=0.8, zorder=3)
        ax.set_xticks(range(3)); ax.set_xticklabels(['B', 'C', 'D'])
        ax.set_ylabel(lab + ' (cycles)'); ax.set_title(f'{t} Hotspot, 0.9 of knee', loc='left')
    ax = F.axs[2]
    a = load('E12') + load('E12b')
    groups = [('region0.75', 'Local 0.75'), ('region0.50', 'Local 0.5'), ('uniform', 'Uniform')]
    for gi, (g, lab) in enumerate(groups):
        for j, d in enumerate('BCD'):
            vals = [r['acc'] for r in a if r['design'] == d and r['k'] == 1.0 and (g in r['run_id'] if g != 'uniform' else '_uniform_' in r['run_id'])]
            x = gi + (j - 1) * 0.26
            ax.bar([x], [mean(vals)], width=0.24, color=COL[d], edgecolor='white', zorder=2, label=SHORT[d] if gi == 0 else None)
            for s, v in enumerate(vals):
                ax.plot([x + (s - (len(vals) - 1) / 2) * 0.06], [v], 'o', ms=2.6, mfc='white', mec=INK, mew=0.7, zorder=3)
    ax.set_xticks(range(3)); ax.set_xticklabels([g[1] for g in groups]); ax.set_ylim(0, 1.1)
    ax.set_ylabel('Accepted / offered'); ax.set_title('(c) At 1.0 of knee, equal warm-ups', loc='left')
    ax.legend(frameon=False, loc='upper right', fontsize=6.2)
    return F.finish('tail_combo')
