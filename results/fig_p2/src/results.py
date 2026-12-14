"""Results figures (Phase 2, under-shown): validation vs [1], first comparison, area overhead."""
import csv
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from style import save, G1, G2

R = "/mnt/user-data/uploads/noc_bypass/results"
SYN_R = "/mnt/user-data/uploads/noc_bypass/e11_runs_relaxed/results/synth/E11_summary.csv"

STY = [dict(ls="-", marker="o"), dict(ls="--", marker="s"), dict(ls=":", marker="^")]


def curve(rows, prefix, suffix=""):
    pts = sorted((float(r["rate"]), float(r["lat_avg"])) for k, r in rows.items()
                 if k.startswith(prefix) and k.endswith(suffix))
    return [p[0] for p in pts], [p[1] for p in pts]


def fig19():
    rows = {r["run_id"]: r for r in csv.DictReader(open(f"{R}/E0_4x4/E0_4x4.csv"))}
    fig, ax = plt.subplots(figsize=(6.4, 3.7))
    ax.add_patch(Rectangle((0.50, 10), 0.02, 50, facecolor=G1, edgecolor="none", zorder=0))
    ax.annotate("saturation reported in [1]\n(4 VCs): 0.50-0.52", xy=(0.505, 40), xytext=(0.30, 40),
                ha="center", va="center", fontsize=9.5,
                arrowprops=dict(arrowstyle="-|>", color="black", lw=0.8, mutation_scale=10))
    for (pat, lab), st in zip([("bitrot", "Bit rotation"), ("transpose", "Transpose"), ("shuffle", "Shuffle")], STY):
        x, y = curve(rows, f"E0_B_{pat}_V4_p0.000_b10_")
        ax.plot(x, y, color="black", lw=1.0, ms=5, mfc="white", label=lab, **st)
    ax.set_xlabel("Injection rate (packets/node/cycle)")
    ax.set_ylabel("Average latency (cycles)")
    ax.set_xlim(0, 0.55)
    ax.set_ylim(10, 60)
    ax.legend(loc="upper left", fontsize=9.5)
    save(fig, "fig19_validation_latency_4x4")


def fig20():
    rows = {r["run_id"]: r for r in csv.DictReader(open(f"{R}/E1_4x4/E1_4x4.csv"))}
    fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.5), sharey=True)
    for ax, (pat, lab) in zip(axs, [("uniform", "(a) Uniform random"), ("transpose", "(b) Transpose")]):
        for (d, name), st in zip([("B", "BuffeRS [1]"), ("C", "Proposed-F"), ("D", "Proposed-A")], STY):
            x, y = curve(rows, f"E1_4x4_{d}_{pat}_", "_s1")
            ax.plot(x, y, color="black", lw=1.0, ms=5, mfc="white", label=name, **st)
        ax.set_xlabel("Injection rate (packets/node/cycle)")
        ax.set_ylim(10, 60)
        ax.set_xlim(0, max(x) * 0.88)
        ax.text(0.5, -0.20, lab, transform=ax.transAxes, ha="center", va="top", fontsize=11)
    axs[0].set_ylabel("Average latency (cycles)")
    axs[0].legend(loc="upper left", fontsize=9.5)
    fig.tight_layout(w_pad=1.2)
    save(fig, "fig20_proposed_vs_buffers_4x4")


def fig21():
    rows = {r["run"]: r for r in csv.DictReader(open(SYN_R))}
    a = lambda k: float(rows[k]["area_um2"])
    out = {}
    for v in (2, 4):
        b, c, d = a(f"syn_tile_b_v{v}_relaxed"), a(f"syn_tile_c_v{v}_relaxed"), a(f"syn_tile_d_v{v}_relaxed")
        out[v] = (100 * (c - b) / b, 100 * (d - c) / b, 100 * (d - b) / b)
    print("overhead %", out)
    fig, ax = plt.subplots(figsize=(5.8, 3.5))
    w = 0.32
    for i, v in enumerate((2, 4)):
        tl, ctrl, tot_d = out[v]
        xf, xa = i - w / 2 - 0.02, i + w / 2 + 0.02
        ax.bar(xf, tl, w, facecolor="white", edgecolor="black", hatch="///", lw=0.9)
        ax.bar(xa, tl, w, facecolor="white", edgecolor="black", hatch="///", lw=0.9)
        ax.bar(xa, ctrl, w, bottom=tl, facecolor=G2, edgecolor="black", lw=0.9)
        ax.text(xf, tl + 0.05, f"{tl:.1f} %", ha="center", va="bottom", fontsize=10)
        ax.text(xa, tot_d + 0.05, f"{tot_d:.1f} %", ha="center", va="bottom", fontsize=10)
        ax.text(xf, -0.13, "Proposed-F", ha="center", va="top", fontsize=9.5)
        ax.text(xa, -0.13, "Proposed-A", ha="center", va="top", fontsize=9.5)
        ax.text(i, -0.42, f"{v} VCs", ha="center", va="top", fontsize=11)
    ax.set_xticks([])
    ax.set_xlim(-0.6, 1.6)
    ax.set_ylim(0, 2.4)
    ax.set_ylabel("Tile area over BuffeRS [1] (%)")
    from matplotlib.patches import Patch
    ax.legend([Patch(facecolor="white", edgecolor="black", hatch="///"), Patch(facecolor=G2, edgecolor="black")],
              ["two-level sequencer", "demand controller"], loc="upper right", fontsize=9.5)
    ax.text(-0.55, 2.28, "Genus, gpdk045, 8x8 tile", fontsize=9.5, va="top")
    save(fig, "fig21_area_overhead")


if __name__ == "__main__":
    fig19(); fig20(); fig21()
