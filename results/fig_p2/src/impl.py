"""Implementation figures (Phase 2): timetable, timing, router, buffer, frames, controller."""
import math
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, Polygon
from style import save, G0, G1, G2, G3

N4 = 4
GRAYS = [G0, G1, G2, G3]


# ---------------------------------------------------------------- helpers
def node_xy(x, y):
    return x, -y


def draw_mesh(ax, n, fill=lambda x, y: "white", label=lambda x, y: "", sub=lambda x, y: "",
              size=0.56, link_lw=0.8, fs=11, sfs=8):
    for y in range(n):
        for x in range(n):
            cx, cy = node_xy(x, y)
            if x < n - 1:
                ax.plot([cx + size / 2, cx + 1 - size / 2], [cy, cy], color="black", lw=link_lw, zorder=1)
            if y < n - 1:
                ax.plot([cx, cx], [cy - size / 2, cy - 1 + size / 2], color="black", lw=link_lw, zorder=1)
    for y in range(n):
        for x in range(n):
            cx, cy = node_xy(x, y)
            ax.add_patch(Rectangle((cx - size / 2, cy - size / 2), size, size, facecolor=fill(x, y),
                                   edgecolor="black", lw=0.9, zorder=2))
            t = label(x, y)
            s = sub(x, y)
            if t:
                ax.text(cx, cy + (0.07 if s else 0), t, ha="center", va="center", fontsize=fs, zorder=3)
            if s:
                ax.text(cx, cy - 0.17, s, ha="center", va="center", fontsize=sfs, zorder=3)
    ax.set_xlim(-0.6, n - 0.4)
    ax.set_ylim(-n + 0.4, 0.6)
    ax.set_aspect("equal")
    ax.axis("off")


def grp(x, y, n):
    return (x - y) % n


# ---------------------------------------------------------------- fig01 groups + slot table + one subslot
def panel_groups(ax):
    draw_mesh(ax, N4, fill=lambda x, y: GRAYS[grp(x, y, N4)],
              label=lambda x, y: f"{grp(x, y, N4)}", sub=lambda x, y: f"R{y * N4 + x}")
    ax.text((N4 - 1) / 2, -N4 - 0.05, "(a) Router groups", ha="center", va="center", fontsize=11)
    ax.text((N4 - 1) / 2, -N4 - 0.45, "$g(x,y)=(x-y)\\ \\mathrm{mod}\\ n$", ha="center", va="center", fontsize=11)
    ax.set_ylim(-N4 - 0.7, 0.6)


def panel_slots(ax):
    n = N4
    for a in range(n):
        for b in range(n):
            lo, hi = min(a, b), max(a, b)
            s = hi * (hi + 1) // 2 + lo
            fc = G1 if a == b else "white"
            ax.add_patch(Rectangle((b, -a - 1), 1, 1, facecolor=fc, edgecolor="black", lw=0.8))
            ax.text(b + 0.5, -a - 0.5, f"{s}", ha="center", va="center", fontsize=12)
    for i in range(n):
        ax.text(i + 0.5, 0.3, f"{i}", ha="center", va="center", fontsize=11)
        ax.text(-0.3, -i - 0.5, f"{i}", ha="center", va="center", fontsize=11)
    ax.text(n / 2, 0.75, "group $b$", ha="center", va="center", fontsize=11)
    ax.text(-0.75, -n / 2, "group $a$", ha="center", va="center", rotation=90, fontsize=11)
    ax.text(n / 2, -n - 0.45, "(b) $\\mathrm{slot}(a,b)=b(b+1)/2+a,\\ a\\leq b$", ha="center", va="center", fontsize=11)
    ax.text(n / 2, -n - 0.95, "$N_{slot}=n(n+1)/2$ slots per round", ha="center", va="center", fontsize=11)
    ax.set_xlim(-1.0, n + 0.2)
    ax.set_ylim(-n - 1.25, 1.0)
    ax.set_aspect("equal")
    ax.axis("off")


def xy_path(src, dst):
    (x0, y0), (x1, y1) = src, dst
    pts = [(x0, y0)]
    x, y = x0, y0
    while x != x1:
        x += 1 if x1 > x else -1
        pts.append((x, y))
    while y != y1:
        y += 1 if y1 > y else -1
        pts.append((x, y))
    return pts


def panel_subslot(ax):
    n = N4
    a, b, s = 2, 3, 2
    draw_mesh(ax, n, fill=lambda x, y: GRAYS[grp(x, y, n)] if grp(x, y, n) in (a, b) else "white",
              label=lambda x, y: f"R{y * n + x}", fs=9)
    styles = ["-", "--", ":", "-."]
    for j in range(n):
        src = ((a + j) % n, j)                       # router of group a in row j
        r = (j - s) % n
        dst = ((b + r) % n, r)                       # router of group b in row (j - s) mod n
        pts = xy_path(src, dst)
        P = [node_xy(px, py) for px, py in pts]
        # small offset so different paths through one router stay apart
        for k in range(len(P) - 1):
            last = k == len(P) - 2
            arr = FancyArrowPatch(P[k], P[k + 1], arrowstyle="-|>" if last else "-",
                                  mutation_scale=12, lw=1.8, linestyle=styles[j], color="black",
                                  shrinkA=0, shrinkB=15 if last else 0, zorder=2.5 if last else 1.5)
            ax.add_patch(arr)
    ax.text((n - 1) / 2, -n - 0.05, "(c) Slot {2,3}, subslot 2: four link-disjoint bursts", ha="center", va="center", fontsize=11)
    ax.text((n - 1) / 2, -n - 0.45, "$a\\rightarrow b$ by XY;  $b\\rightarrow a$ by YX, same links reversed",
            ha="center", va="center", fontsize=10)
    ax.set_ylim(-n - 0.7, 0.6)


def fig01():
    fig, axs = plt.subplots(1, 3, figsize=(11.0, 3.9), gridspec_kw={"width_ratios": [1, 1.05, 1]})
    panel_groups(axs[0])
    panel_slots(axs[1])
    panel_subslot(axs[2])
    fig.tight_layout(w_pad=1.5)
    save(fig, "fig01_groups_slots_subslot")
    for fn, name in [(panel_groups, "fig01a_groups"), (panel_slots, "fig01b_slot_table"),
                     (panel_subslot, "fig01c_subslot_paths")]:
        f, ax = plt.subplots(figsize=(3.9, 3.9))
        fn(ax)
        save(f, name)


# ---------------------------------------------------------------- fig02 timing of one bypass in its subslot
def fig02():
    L, B = 3, 3
    T = 2 * L + B + 2                    # T_SAFE for this example path
    rows = [
        ("Source: decide", [(0, "D")], "$t$"),
        ("Source crossbar", [(1 + j, f"f{j}") for j in range(B)], "$t+1+j$"),
    ]
    for i in range(1, L + 1):
        rows.append((f"Lookahead, link {i}", [(2 * i, "LA")], "$t+2i$"))
    for i in range(1, L + 1):
        rows.append((f"Flits, link {i}", [(1 + 2 * i + j, f"f{j}") for j in range(B)], "$t+1+2i+j$"))
    rows.append(("Destination NI write", [(2 * L + 3 + j, f"f{j}") for j in range(B)], "$t+2H+3+j$"))
    ncyc = T + 2
    fig, ax = plt.subplots(figsize=(9.6, 4.6))
    h = 0.62
    for r, (name, boxes, form) in enumerate(rows):
        yy = -r
        ax.text(-0.4, yy, name, ha="right", va="center", fontsize=10.5)
        ax.text(ncyc + 0.3, yy, form, ha="left", va="center", fontsize=11)
        for c, lab in boxes:
            fc = G1 if lab in ("LA", "D") else "white"
            ax.add_patch(Rectangle((c, yy - h / 2), 1, h, facecolor=fc, edgecolor="black", lw=0.9))
            ax.text(c + 0.5, yy, lab, ha="center", va="center", fontsize=9.5)
    top = 0.9
    bot = -len(rows) + 0.4
    for c in range(ncyc + 1):
        ax.plot([c, c], [bot, top - 0.25], color="black", lw=0.25, ls=":", zorder=0)
    # subslot bars
    yb = top
    ax.add_patch(Rectangle((0, yb - 0.22), T, 0.44, facecolor="white", edgecolor="black", lw=0.9))
    ax.text(T / 2, yb, "subslot $k$:  $T=2H_{max}+B_{max}+2$ (SAFE)", ha="center", va="center", fontsize=10)
    ax.add_patch(Rectangle((T, yb - 0.22), ncyc - T, 0.44, facecolor=G1, edgecolor="black", lw=0.9))
    ax.text(T + (ncyc - T) / 2, yb, "$k{+}1$", ha="center", va="center", fontsize=10)
    ax.set_xticks([c + 0.5 for c in range(ncyc)])
    ax.set_xticklabels(["$t$"] + [f"+{c}" for c in range(1, ncyc)], fontsize=10)
    ax.tick_params(axis="x", length=0)
    ax.set_yticks([])
    for sp in ("left", "right", "top"):
        ax.spines[sp].set_visible(False)
    ax.set_xlim(-0.1, ncyc + 2.6)
    ax.set_ylim(bot - 0.15, top + 0.4)
    ax.set_xlabel(f"Clock cycle   (example: path $H={L}$ hops, burst $B={B}$ flits, 2 cycles per hop)", fontsize=10.5)
    save(fig, "fig02_subslot_timing")


# ---------------------------------------------------------------- fig03 tile: router, bypass, NI, timetable
def box(ax, x, y, w, h, text, fc="white", ls="-", fs=10, lw=0.9, bold=False):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor="black", lw=lw, linestyle=ls))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            fontweight="bold" if bold else "normal", linespacing=1.15)


def arrow(ax, p, q, ls="-", lw=1.0, head=True):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>" if head else "-", mutation_scale=10,
                                 lw=lw, linestyle=ls, color="black", shrinkA=0, shrinkB=0))


def fig03():
    fig, ax = plt.subplots(figsize=(10.4, 6.0))
    ports = ["N", "E", "S", "W", "L"]
    for i, p in enumerate(ports):
        y = 4.0 - i * 0.8
        box(ax, 0.0, y, 2.0, 0.62, f"Input {p}\nVCs, route", fs=9)
        arrow(ax, (-0.5, y + 0.3), (0.0, y + 0.3))
        arrow(ax, (2.0, y + 0.3), (3.0, y + 0.3))
        box(ax, 5.0, y, 1.9, 0.62, f"Output {p}\ncredits", fs=9)
        arrow(ax, (4.4, y + 0.3), (5.0, y + 0.3))
        arrow(ax, (6.9, y + 0.3), (7.4, y + 0.3) if p != "L" else (7.9, y + 0.3))
    box(ax, 3.0, 0.8, 1.4, 3.8, "Crossbar\n5 x 5", fs=10.5)
    box(ax, 2.2, 5.0, 3.0, 0.55, "Switch allocator", fs=10)
    arrow(ax, (3.7, 5.0), (3.7, 4.6))
    ax.text(-0.5, 5.25, "Router", fontsize=11, fontweight="bold")
    # bypass extension row
    yb = -0.75
    box(ax, 0.0, yb, 2.0, 0.95, "Bypass source\nwhole packets\n$\\leq B_{max}$ flits", fs=9.5, fc=G1)
    arrow(ax, (2.0, yb + 0.47), (3.35, yb + 0.47))
    arrow(ax, (3.35, yb + 0.47), (3.35, 0.8))
    box(ax, 3.7, yb, 1.7, 0.95, "Bypass relay\nlookahead links", fs=9.5, fc=G1)
    arrow(ax, (4.05, yb + 0.95), (4.05, 0.8))
    box(ax, 5.7, yb, 1.7, 0.95, "Cancel relay\ncancel links", fs=9.5, fc=G1)
    # timetable row
    yt = -2.35
    box(ax, 0.0, yt, 5.4, 0.95, "Timetable: slot counter, slot table, group $\\rightarrow$ router", fs=9.5, fc=G1)
    arrow(ax, (1.0, yt + 0.95), (1.0, yb))
    ax.text(1.1, (yt + 0.95 + yb) / 2, "turn, partner", fontsize=9, va="center")
    box(ax, 5.7, yt, 3.9, 0.95, "Two-level sequencer +\ndemand controller (proposed)", fs=9.5, ls="--", lw=1.2)
    arrow(ax, (5.7, yt + 0.47), (5.4, yt + 0.47), ls="--")
    # NI
    box(ax, 7.9, 1.0, 1.7, 3.6, "Network\ninterface\n\nreservation\ncontrol\n\nejection\nbuffer", fs=9.5)
    arrow(ax, (7.4, yb + 0.47), (8.75, yb + 0.47))
    arrow(ax, (8.75, yb + 0.47), (8.75, 1.0))
    ax.text(7.5, yb + 0.6, "token", fontsize=9)
    # legend
    yl = -3.05
    ax.add_patch(Rectangle((0.0, yl - 0.12), 0.35, 0.25, facecolor=G1, edgecolor="black", lw=0.8))
    ax.text(0.45, yl, "bypass extension of [1]", va="center", fontsize=9.5)
    ax.add_patch(Rectangle((3.1, yl - 0.12), 0.35, 0.25, facecolor="white", edgecolor="black", lw=1.1, linestyle="--"))
    ax.text(3.55, yl, "proposed", va="center", fontsize=9.5)
    ax.set_xlim(-0.7, 9.8)
    ax.set_ylim(-3.3, 5.7)
    ax.set_aspect("equal")
    ax.axis("off")
    save(fig, "fig03_tile_router_bypass")


# ---------------------------------------------------------------- fig04 regular vs bypass hop
def fig04():
    H = 3   # routers drawn (H = 2 hops)
    fig, ax = plt.subplots(figsize=(9.6, 2.5))
    st = ["BW+RC", "VA+SA", "ST", "LT"]
    for hop in range(H):
        for k, s in enumerate(st):
            c = hop * 4 + k
            fc = G1 if s in ("ST", "LT") else "white"
            ax.add_patch(Rectangle((c, 0.6), 1, 0.6, facecolor=fc, edgecolor="black", lw=0.9))
            ax.text(c + 0.5, 0.9, s, ha="center", va="center", fontsize=7.8)
        ax.text(hop * 4 + 2, 1.42, f"router {hop + 1}", ha="center", va="center", fontsize=9.5)
    ax.add_patch(Rectangle((0, -0.5), 1, 0.6, facecolor="white", edgecolor="black", lw=0.9))
    ax.text(0.5, -0.2, "pick", ha="center", va="center", fontsize=8.5)
    for hop in range(H):
        for k, s in enumerate(["ST", "LT"]):
            c = 1 + hop * 2 + k
            ax.add_patch(Rectangle((c, -0.5), 1, 0.6, facecolor=G1, edgecolor="black", lw=0.9))
            ax.text(c + 0.5, -0.2, s, ha="center", va="center", fontsize=8.5)
    ax.add_patch(Rectangle((12, 0.6), 1, 0.6, facecolor="white", edgecolor="black", lw=0.9))
    ax.text(12.5, 0.9, "NI", ha="center", va="center", fontsize=8.5)
    ax.add_patch(Rectangle((7, -0.5), 1, 0.6, facecolor="white", edgecolor="black", lw=0.9))
    ax.text(7.5, -0.2, "NI", ha="center", va="center", fontsize=8.5)
    ax.text(-0.3, 0.9, "Regular: 4 cycles/hop", ha="right", va="center", fontsize=10.5)
    ax.text(-0.3, -0.2, "Bypass: 2 cycles/hop", ha="right", va="center", fontsize=10.5)
    ax.text(H * 4 + 1.3, 0.9, "$T_0=4(H+1)+1+(L-1)=13$", ha="left", va="center", fontsize=11)
    ax.text(H * 4 + 1.3, -0.2, "$T_{byp}=2H+3+(L-1)=7$", ha="left", va="center", fontsize=11)
    for c in range(H * 4 + 2):
        ax.plot([c, c], [-0.65, 1.3], color="black", lw=0.25, ls=":", zorder=0)
    ax.set_xticks([c + 0.5 for c in range(H * 4 + 1)])
    ax.set_xticklabels([str(c) for c in range(H * 4 + 1)], fontsize=9.5)
    ax.tick_params(axis="x", length=0)
    ax.set_yticks([])
    for sp in ("left", "right", "top"):
        ax.spines[sp].set_visible(False)
    ax.set_xlim(-0.1, H * 4 + 6.6)
    ax.set_ylim(-0.75, 1.65)
    ax.set_xlabel("Clock cycle   (example: $H=2$ hops, 3 routers, single-flit packet $L=1$)", fontsize=10.5)
    save(fig, "fig04_regular_vs_bypass_hop")


# ---------------------------------------------------------------- fig08 ejection buffer with reserved space
def fig08():
    V, D, Bm, tau = 4, 5, 10, 7
    segs = [(V * D, "regular flits\n$\\leq V\\cdot D_{vc}$ (credits)", G0, None),
            (Bm, "burst $k$\n$\\leq B_{max}$", G1, None),
            (Bm, "burst $k{+}1$\n$\\leq B_{max}$", G1, None),
            (tau, "tail\n$\\tau$", G2, None),
            (1, "", G3, None)]
    fig, ax = plt.subplots(figsize=(9.6, 2.7))
    x = 0
    for w, lab, fc, _ in segs:
        ax.add_patch(Rectangle((x, 0), w, 1, facecolor=fc, edgecolor="black", lw=0.9))
        for c in range(w):
            ax.plot([x + c, x + c], [0, 1], color="black", lw=0.15)
        if lab:
            ax.text(x + w / 2, 0.5, lab, ha="center", va="center", fontsize=9.5, linespacing=1.1,
                    bbox=dict(facecolor=fc, edgecolor="none", pad=1.0))
        x += w
    ax.text(V * D + Bm * 2 + tau + 0.5, 1.15, "+1", ha="center", va="bottom", fontsize=9.5)
    tot = x
    # braces as lines
    def brace(x0, x1, y, text):
        ax.plot([x0, x0, x1, x1], [y + 0.12, y, y, y + 0.12], color="black", lw=0.9)
        ax.text((x0 + x1) / 2, y - 0.12, text, ha="center", va="top", fontsize=10.5)
    brace(V * D, tot, -0.18, "$SPACE=2B_{max}+\\tau+1$")
    ax.text((V * D + tot) / 2, -0.62, "$\\tau=\\max(0,\\ 2H_{max}+3+B_{max}-T)$", ha="center", va="top", fontsize=10.5)
    brace(0, tot, -1.15, "$D_{ej}=V\\cdot D_{vc}+SPACE$")
    tx = tot + 2.0
    ax.text(tx, 0.85, "reserve if", fontsize=10.5, va="center")
    ax.text(tx, 0.52, "$fill+res+B_{max}\\leq SPACE$", fontsize=10.5, va="center")
    ax.text(tx, 0.19, "else send a cancel token", fontsize=10.5, va="center")
    ax.text(tx, -0.35, "invariant: $fill+res\\leq SPACE$", fontsize=10.5, va="center")
    ax.text(tx, -0.68, "$\\Rightarrow$ no overflow, no loss", fontsize=10.5, va="center")
    ax.set_xlim(-0.5, tot + 17)
    ax.set_ylim(-1.75, 1.45)
    ax.axis("off")
    save(fig, "fig08_ejection_buffer")


# ---------------------------------------------------------------- frame arithmetic (8x8, 4x4 regions, TIGHT, B_MAX 10)
def hmax(n): return 2 * (n - 1)
def t_tight(n, b=10): return 2 * hmax(n) + b - 4
def s_setup(n): return hmax(n) + 1
def n_slots(n): return n * (n + 1) // 2
def slot_len(n): return s_setup(n) + n * t_tight(n)
LG, LL = slot_len(8), slot_len(4)          # 287, 79
NG, NL = n_slots(8), n_slots(4)            # 36, 10
def frame(k): return k * LL + LG


def fig09():
    fig, ax = plt.subplots(figsize=(10.2, 2.6))
    span = 2 * frame(4)
    # row 1: BuffeRS: global slots only
    def slot_block(x0, y, n_sub, setup, tsub, label, fc, hatch=None):
        w = setup + n_sub * tsub
        ax.add_patch(Rectangle((x0, y), setup, 0.6, facecolor="0.35", edgecolor="black", lw=0.6))
        ax.add_patch(Rectangle((x0 + setup, y), w - setup, 0.6, facecolor=fc, edgecolor="black", lw=0.8, hatch=hatch))
        for s in range(1, n_sub):
            xs = x0 + setup + s * tsub
            ax.plot([xs, xs], [y, y + 0.6], color="black", lw=0.25)
        if label:
            ax.text(x0 + w / 2, y + 0.3, label, ha="center", va="center", fontsize=9.5,
                    bbox=dict(facecolor="white", edgecolor="none", pad=0.6) if hatch else None)
        return x0 + w
    x = 0
    while x + LG <= span:
        x = slot_block(x, 1.0, 8, s_setup(8), t_tight(8), "global slot", "white", hatch="///")
    rest = span - x
    ax.add_patch(Rectangle((x, 1.0), s_setup(8), 0.6, facecolor="0.35", edgecolor="black", lw=0.6))
    ax.add_patch(Rectangle((x + s_setup(8), 1.0), rest - s_setup(8), 0.6, facecolor="white", edgecolor="black", lw=0.8, hatch="///"))
    x = 0
    for f in range(2):
        for k in range(4):
            x = slot_block(x, 0.0, 4, s_setup(4), t_tight(4), "L", G1)
        x = slot_block(x, 0.0, 8, s_setup(8), t_tight(8), "global slot", "white", hatch="///")
    ax.text(-15, 1.3, "BuffeRS [1]", ha="right", va="center", fontsize=10.5)
    ax.text(-15, 0.3, "Proposed ($k_L=4$)", ha="right", va="center", fontsize=10.5)
    # dimension marks
    def dim(x0, x1, y, text):
        ax.annotate("", xy=(x0, y), xytext=(x1, y), arrowprops=dict(arrowstyle="<->", lw=0.8, color="black"))
        ax.text((x0 + x1) / 2, y - 0.13, text, ha="center", va="top", fontsize=10)
    dim(0, LL, -0.15, "$L_{loc}=79$")
    dim(4 * LL, 4 * LL + LG, -0.15, "$L_{glob}=287$")
    dim(0, frame(4), -0.75, "frame $F(k_L)=k_L L_{loc}+L_{glob}=603$")
    ax.set_xlim(-470, span + 10)
    ax.set_ylim(-1.3, 1.8)
    ax.axis("off")
    ax.add_patch(Rectangle((span - 260, 1.75), 18, 0.18, facecolor="0.35", edgecolor="black", lw=0.6))
    ax.text(span - 235, 1.84, "setup window $S=H_{max}+1$", va="center", fontsize=9)
    save(fig, "fig09_frame_timeline")


def fig11():
    ks = np.arange(1, 16)
    mean_l = [frame(k) * NL / k for k in ks]
    worst_l = [NL * LL + math.ceil(NL / k) * LG for k in ks]
    rg = [NG * frame(k) for k in ks]
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    ax.plot(ks, rg, "k-s", mfc="white", ms=5, label="global round $R_G=N_{slot}(n)\\,F(k_L)$")
    ax.plot(ks, worst_l, "k--^", mfc="white", ms=5, label="local, worst $N_{slot}(r)L_{loc}+\\lceil N_{slot}(r)/k_L\\rceil L_{glob}$")
    ax.plot(ks, mean_l, "k-o", mfc="white", ms=5, label="local, mean $F(k_L)\\,N_{slot}(r)/k_L$")
    ax.axhline(NG * LG, color="black", lw=1.0, ls=":")
    ax.text(15.2, NG * LG * 1.06, "BuffeRS [1]: $R=10{,}332$", ha="right", va="bottom", fontsize=9.5)
    ax.axvline(4, color="black", lw=0.6, ls="-.")
    ax.text(4.15, 600, "$k_{fix}=4$", fontsize=9.5)
    ax.set_yscale("log")
    ax.set_xlabel("Local slots per frame, $k_L$")
    ax.set_ylabel("Turn interval (cycles)")
    ax.set_xlim(0.5, 15.5)
    ax.set_ylim(500, 5e5)
    ax.set_xticks([1, 2, 4, 6, 8, 10, 12, 14, 15])
    ax.legend(loc="upper left", fontsize=8.6)
    save(fig, "fig11_turn_interval_vs_kL")


def fig12():
    n = 4
    fig, ax = plt.subplots(figsize=(5.4, 4.6))
    draw_mesh(ax, n, label=lambda x, y: f"{2 * n - 1 - x - y}", fs=11)
    # sum tree: rows east -> west, column 0 south -> north, offset arrows
    for y in range(n):
        for x in range(n - 1, 0, -1):
            p, q = node_xy(x, y), node_xy(x - 1, y)
            arrow(ax, (p[0] - 0.29, p[1] + 0.09), (q[0] + 0.29, q[1] + 0.09), lw=1.3)
            arrow(ax, (q[0] + 0.29, q[1] - 0.11), (p[0] - 0.29, p[1] - 0.11), lw=0.9, ls="--")
    for y in range(n - 1, 0, -1):
        p, q = node_xy(0, y), node_xy(0, y - 1)
        arrow(ax, (p[0] - 0.09, p[1] + 0.29), (q[0] - 0.09, q[1] - 0.29), lw=1.3)
        arrow(ax, (q[0] + 0.11, q[1] - 0.29), (p[0] + 0.11, p[1] + 0.29), lw=0.9, ls="--")
    box(ax, -1.65, -0.35, 0.95, 0.7, "Ctrl", fs=10.5, fc=G1)
    arrow(ax, (-0.29, 0.09), (-0.70, 0.09), lw=1.3)
    arrow(ax, (-0.70, -0.11), (-0.29, -0.11), lw=0.9, ls="--")
    ax.set_xlim(-1.8, n - 0.4)
    ax.set_ylim(-n - 0.2, 0.75)
    ax.plot([0.0, 0.45], [-n + 0.35, -n + 0.35], color="black", lw=1.3)
    ax.text(0.55, -n + 0.35, "demand sums, bit-serial", va="center", fontsize=9.5)
    ax.plot([0.0, 0.45], [-n + 0.05, -n + 0.05], color="black", lw=0.9, ls="--")
    ax.text(0.55, -n + 0.05, "new $k_L$, one hop per cycle", va="center", fontsize=9.5)
    ax.text(-1.75, 0.45, "start cycle in each tile:  $t(x,y)=2n-1-x-y$", fontsize=9.5, va="bottom")
    save(fig, "fig12_controller_tree")


def kl_table(pol, n=8, rg=4, kmin=1, kmax=15, q=0):
    pg, pl, ri = 2 * n * (n - 1), 2 * rg * (rg - 1), n // rg
    a, b = pg, pl * ri * ri
    u = 2 * q + 1
    v = 32 - u
    if pol == "SQRT":
        k = 0
        for t in range(1, 64):
            if (2 * t - 1) ** 2 * b * b * v <= 4 * a * a * u:
                k = t
    else:
        k = (2 * a * u + b * v) // (2 * b * v)
    return max(kmin, min(kmax, k))


def fig14():
    qs = np.arange(16)
    share = (2 * qs + 1) / 32
    kp = [kl_table("PROP", q=q) for q in qs]
    ksq = [kl_table("SQRT", q=q) for q in qs]
    fig, ax = plt.subplots(figsize=(6.4, 3.5))
    ax.step(share, kp, where="mid", color="black", lw=1.0)
    ax.plot(share, kp, "ko", mfc="white", ms=5, label="PROP: $k^*=\\mathrm{round}(\\alpha\\,C_L/C_G)$")
    ax.step(share, ksq, where="mid", color="black", lw=1.0, ls="--")
    ax.plot(share, ksq, "ks", mfc="white", ms=5, label="SQRT: $k^*=\\mathrm{round}(\\alpha\\sqrt{C_L/C_G})$")
    ax.axhline(4, color="black", lw=0.8, ls=":")
    ax.text(0.02, 4.3, "fixed split $k_{fix}=4$", fontsize=9.5)
    ax.set_xlabel("Local demand share  $C_L/(C_L+C_G)$   (bin $q=\\lfloor 16\\,C_L/(C_L+C_G)\\rfloor$)")
    ax.set_ylabel("$k_L$ (local slots per frame)")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 16)
    ax.set_yticks([1, 4, 8, 12, 15])
    from matplotlib.lines import Line2D
    hp = Line2D([0], [0], color="black", ls="-", marker="o", mfc="white", ms=5)
    hs = Line2D([0], [0], color="black", ls="--", marker="s", mfc="white", ms=5)
    ax.legend([hp, hs], ["PROP: $k^*=\\mathrm{round}(\\alpha\\,C_L/C_G)$",
                         "SQRT: $k^*=\\mathrm{round}(\\alpha\\sqrt{C_L/C_G})$"], loc="upper left", fontsize=9)
    ax.text(0.02, 9.6, "$\\alpha=P(n)/((n/r)^2P(r))=7/6$", fontsize=9.5)
    ax.text(0.02, 8.5, "$P(m)=2m(m-1)$,  clamp $1\\leq k_L\\leq 15$", fontsize=9.5)
    save(fig, "fig14_policy_curves")


if __name__ == "__main__":
    print("frame check", LG, LL, NG, NL, frame(4), NG * frame(4), frame(4) * NL / 4)
    fig01(); fig02(); fig03(); fig04(); fig08(); fig09(); fig11(); fig12(); fig14()
    print("PROP", [kl_table('PROP', q=q) for q in range(16)])
    print("SQRT", [kl_table('SQRT', q=q) for q in range(16)])
