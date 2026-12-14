"""IEEE-style timing diagrams drawn from the monitored simulations (Verilator, same RTL and tests)."""
import csv
import collections
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle
from style import save, G1, G2

W = "/tmp/wave"
H = 0.56          # signal height
GAP = 1.0         # row pitch


def load_b(path):
    C, T = {}, collections.defaultdict(dict)
    for row in csv.reader(open(path)):
        if row[0] == "C":
            C[int(row[1])] = tuple(map(int, row[2:]))
        else:
            T[int(row[1])][int(row[2])] = list(map(int, row[3:]))
    return C, T


def segments(t0, t1, val):
    """[(start, end, value)] runs of val(c) over cycles t0..t1-1."""
    out, s, cur = [], t0, val(t0)
    for c in range(t0 + 1, t1):
        v = val(c)
        if v != cur:
            out.append((s, c, cur))
            s, cur = c, v
    out.append((s, t1, cur))
    return out


class Diagram:
    def __init__(self, names, t0, t1, width=10.5, unit=None):
        self.t0, self.t1 = t0, t1
        self.n = len(names)
        self.fig, self.ax = plt.subplots(figsize=(width, 0.42 * self.n + 0.9))
        self.names = names
        for i, nm in enumerate(names):
            self.ax.text(t0 - (t1 - t0) * 0.012, self.y(i) + H / 2, nm, ha="right", va="center", fontsize=10)

    def y(self, i):
        return (self.n - 1 - i) * GAP

    def bit(self, i, val):
        xs, ys = [], []
        for s, e, v in segments(self.t0, self.t1, val):
            xs += [s, e]
            ys += [v, v]
        y0 = self.y(i)
        self.ax.plot(xs, [y0 + H * v for v in ys], color="black", lw=1.1)

    def bus(self, i, val, fmt=str, fill=lambda v: "white", hide=lambda v: False, fs=9, short=None):
        y0 = self.y(i)
        for s, e, v in segments(self.t0, self.t1, val):
            if hide(v):
                self.ax.plot([s, e], [y0 + H / 2, y0 + H / 2], color="black", lw=0.9)
                continue
            d = min(0.35, (e - s) / 3)
            poly = [(s, y0 + H / 2), (s + d, y0 + H), (e - d, y0 + H), (e, y0 + H / 2), (e - d, y0), (s + d, y0)]
            self.ax.add_patch(Polygon(poly, closed=True, facecolor=fill(v), edgecolor="black", lw=0.9))
            lab = fmt(v)
            frac = (e - s) / (self.t1 - self.t0)
            if lab and frac < 0.012 * max(1, len(lab)) * 1.6:
                lab = short(v) if short else ""
            if lab and frac >= 0.012 * len(lab):
                self.ax.text((s + e) / 2, y0 + H / 2, lab, ha="center", va="center", fontsize=fs)

    def mark(self, c, text, row_top=0, dy=0.35):
        top = self.y(row_top) + H + dy
        self.ax.plot([c, c], [-0.3, top], color="black", lw=0.5, ls=":", zorder=0)
        self.ax.text(c, top + 0.05, text, ha="center", va="bottom", fontsize=9.5)

    def finish(self, name, ticks, ticklabels, xlabel):
        ax = self.ax
        ax.set_xlim(self.t0 - (self.t1 - self.t0) * 0.20, self.t1 + 0.5)
        ax.set_ylim(-0.75, self.y(0) + H + 1.1)
        ax.set_yticks([])
        ax.tick_params(top=False, right=False)
        ax.set_xticks(ticks)
        ax.set_xticklabels(ticklabels, fontsize=9.5)
        for sp in ("left", "right", "top"):
            ax.spines[sp].set_visible(False)
        ax.spines["bottom"].set_bounds(self.t0, self.t1)
        ax.set_xlabel(xlabel, fontsize=10.5)
        save(self.fig, name)


# ------------------------------------------------------------------ W1: one bypass with its reservation (BP01)
def w1():
    C, T = load_b(f"{W}/r_BP01/wave_b.csv")
    t = 680                                           # R2's turn (slot 8, subslot 2)
    t0, t1 = 660, 698
    ftl = {1: "H", 0: "B", 2: "T", 3: "S"}            # ftype: FT_HEAD=1? (labels by position below)
    names = ["Subslot (slot 8)", "R9: reserve for R2", "R2: turn, partner R9",
             "Lookahead R2$\\rightarrow$R1", "Flits R2$\\rightarrow$R1",
             "Lookahead R1$\\rightarrow$R5", "Flits R1$\\rightarrow$R5",
             "Lookahead R5$\\rightarrow$R9", "Flits R5$\\rightarrow$R9",
             "R9 $\\rightarrow$ NI (eject)", "R9 reserved flits $res$"]
    d = Diagram(names, t0, t1)
    d.bus(0, lambda c: C[c][1], fmt=lambda v: f"subslot {v}", short=str)
    d.bit(1, lambda c: int(T[c][9][2] == 1 and T[c][9][3] == 2))
    d.bit(2, lambda c: int(T[c][2][0] == 1 and T[c][2][1] == 9 and c == t))

    def flits(tile, bit):
        seq = [c for c in range(t0, t1) if (T[c][tile][8] >> bit) & 1]
        lab = {c: (k, "HBBBT"[k] if len(seq) == 5 else "") for k, c in enumerate(seq)}
        return lambda c: lab.get(c, None)
    d.bit(3, lambda c: (T[c][2][7] >> 3) & 1)
    FL = dict(fmt=lambda v: v[1], hide=lambda v: v is None)
    d.bus(4, flits(2, 3), **FL)
    d.bit(5, lambda c: (T[c][1][7] >> 2) & 1)
    d.bus(6, flits(1, 2), **FL)
    d.bit(7, lambda c: (T[c][5][7] >> 2) & 1)
    d.bus(8, flits(5, 2), **FL)
    d.bus(9, flits(9, 4), fill=lambda v: G1, **FL)
    d.bus(10, lambda c: T[c][9][10], fmt=str)
    d.mark(662, "$t-T$: reserve")
    d.mark(t, "$t$: turn")
    d.mark(t + 9, "$t+2H+3$: eject")
    ticks = list(range(t0, t1 + 1, 2))
    d.finish("fig15_wave_bypass_R2_R9", ticks, [str(c - t) if c != t else "$t$" for c in ticks],
             "Cycle relative to the turn $t$   (4x4 mesh, $H=3$ hops, one 5-flit packet, $T=18$)")


# ------------------------------------------------------------------ W2: cancel token (BP06)
def w2():
    C, T = load_b(f"{W}/r_BP06/wave_b.csv")
    td, tt = 838, 856                                 # R15's decision for R0; R0's turn
    t0, t1 = 834, 862
    path = [(15, 0, "R15$\\rightarrow$R11"), (11, 0, "R11$\\rightarrow$R7"), (7, 0, "R7$\\rightarrow$R3"),
            (3, 3, "R3$\\rightarrow$R2"), (2, 3, "R2$\\rightarrow$R1"), (1, 3, "R1$\\rightarrow$R0")]
    names = ["Subslot (slot 0)", "R15: decide for R0", "R15 buffer $fill$ (sink stalled)", "R15 cancel token out"] + \
            [f"Token on {p[2]}" for p in path] + ["R0: turn, partner R15", "R0 lookahead / flits"]
    d = Diagram(names, t0, t1)
    d.bus(0, lambda c: C[c][1], fmt=lambda v: f"subslot {v}", short=str)
    d.bit(1, lambda c: int(T[c][15][2] == 1 and T[c][15][3] == 0))
    d.bus(2, lambda c: T[c][15][11], fmt=str, fs=8)
    d.bit(3, lambda c: int(T[c][15][4] == 1 and T[c][15][5] == 0))
    for k, (tile, port, _) in enumerate(path):
        d.bit(4 + k, lambda c, tile=tile, port=port: (T[c][tile][9] >> port) & 1)
    d.bit(10, lambda c: int(T[c][0][0] == 1 and T[c][0][1] == 15))
    d.bit(11, lambda c: int(T[c][0][7] != 0 or T[c][0][8] != 0))
    d.mark(td, "decide: $fill+res+B_{max}>SPACE$")
    d.mark(tt, "turn skipped")
    ticks = list(range(t0, t1 + 1, 2))
    d.finish("fig16_wave_cancel_R15", ticks, [str(c - td) for c in ticks],
             "Cycle relative to the decision   (4x4 mesh, $SPACE=28$, one subslot $=18$ cycles)")


# ------------------------------------------------------------------ W3: two-level frames (TL03, 4x4, 2x2 regions)
def w3():
    rows = {int(r[1]): list(map(int, r[2:])) for r in csv.reader(open(f"{W}/r_TL03/wave_c.csv"))}
    # loc, kl, slot_l, sub_l, slot_g, sub_g, l_setup, g_setup, sub_go, tick, lc
    t0, t1 = 153, 551
    names = ["Phase", "$k_L$ (plan)", "Local slot", "Local setup", "Global slot", "Global setup"]
    d = Diagram(names, t0, t1)
    d.bus(0, lambda c: rows[c][0], fmt=lambda v: "LOCAL" if v else "GLOBAL", fill=lambda v: G1 if v else "white")
    d.bus(1, lambda c: rows[c][1], fmt=str)
    d.bus(2, lambda c: rows[c][2] if rows[c][0] else None, fmt=lambda v: f"L{v}", hide=lambda v: v is None)
    d.bit(3, lambda c: rows[c][6] & rows[c][0])
    d.bus(4, lambda c: rows[c][4] if not rows[c][0] else None, fmt=lambda v: f"G{v}", hide=lambda v: v is None)
    d.bit(5, lambda c: rows[c][7] & (1 - rows[c][0]))
    d.mark(301, "frame start: $k_L$ 3$\\rightarrow$2")
    d.mark(426, "frame start", dy=0.35)
    ticks = list(range(200, 551, 50))
    d.finish("fig17_wave_two_level_frames", ticks, [str(c) for c in ticks],
             "Cycle   (4x4 mesh, 2x2 regions: local slot $=3+2\\cdot10=23$, global slot $=7+4\\cdot18=79$, frame $=k_L\\cdot23+79$)")


# ------------------------------------------------------------------ W4: controller follows demand (CT02)
def w4():
    rows = {int(r[1]): list(map(int, r[2:])) for r in csv.reader(open(f"{W}/r_CT02/wave_d.csv"))}
    # tick0, c_plan, plan_i0, plan_i15, kl0, loc0, kl15, loc15
    cyc = sorted(rows)
    # (a) k_L over the run
    fig, ax = plt.subplots(figsize=(7.4, 2.9))
    ax.add_patch(Rectangle((8197 / 1e3, 0), (16389 - 8197) / 1e3, 7, facecolor=G1, edgecolor="none", zorder=0))
    ax.text(12293 / 1e3, 6.4, "region traffic (75 % local)", ha="center", fontsize=9.5)
    ax.text(4101 / 1e3, 6.4, "uniform", ha="center", fontsize=9.5)
    ax.text(20485 / 1e3, 6.4, "uniform", ha="center", fontsize=9.5)
    xs = [c / 1e3 for c in cyc]
    ax.step(xs, [rows[c][4] for c in cyc], where="post", color="black", lw=1.2)
    for c in cyc:
        if rows[c][0] == 1 and c > 10:
            ax.plot([c / 1e3, c / 1e3], [0, 0.35], color="black", lw=0.8)
    ax.text(0.3, 0.45, "epoch ticks ($E=2048$)", fontsize=8.5)
    ax.set_xlabel("Cycle ($\\times 10^3$)")
    ax.set_ylabel("$k_L$ in every tile")
    ax.set_xlim(0, cyc[-1] / 1e3)
    ax.set_ylim(0, 7)
    ax.set_yticks([1, 2, 3, 4, 5, 6])
    save(fig, "fig18a_kL_follows_demand")
    # (b) zoom on one switch: tick 12293, plan 2 -> 4
    tk = 12293
    t0, t1 = tk - 10, 12600
    names = ["Epoch tick", "Controller plan", "Plan at tile (0,0)", "Plan at tile (3,3)", "Phase, tile (0,0)",
             "$k_L$, tile (0,0)", "$k_L$, tile (3,3)"]
    d = Diagram(names, t0, t1, width=10.5)
    d.bit(0, lambda c: rows[c][0])
    d.bus(1, lambda c: rows[c][1], fmt=str)
    d.bus(2, lambda c: rows[c][2], fmt=str)
    d.bus(3, lambda c: rows[c][3], fmt=str)
    d.bus(4, lambda c: rows[c][5], fmt=lambda v: "L" if v else "G", fill=lambda v: G1 if v else "white", fs=8)
    d.bus(5, lambda c: rows[c][4], fmt=str)
    d.bus(6, lambda c: rows[c][6], fmt=str)
    d.mark(tk, "tick")
    d.mark(tk + 33, "$+33$", dy=0.85)
    d.mark(12570, "first frame start $\\geq$ tick $+$ 256")
    ticks = list(range(t0 + 10, t1 + 1, 50))
    d.finish("fig18b_wave_kL_switch", ticks, [str(c - tk) for c in ticks],
             "Cycle relative to the epoch tick   (4x4 mesh; new plan 33 cycles after the tick, applied at a frame start)")


if __name__ == "__main__":
    w1(); w2(); w3(); w4()
