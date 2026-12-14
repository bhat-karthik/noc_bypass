"""Controller FSM drawn by hand (pipeline loop in two rows)."""
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch, Circle
from style import save

fig, ax = plt.subplots(figsize=(9.0, 3.6))
W, H = 1.5, 0.62
P = {"COUNT": (0, 1.6), "SUM": (3.0, 1.6), "DIVIDE": (6.0, 1.6),
     "APPLY": (0, 0), "BROADCAST": (3.0, 0), "MAP": (6.0, 0)}
for k, (x, y) in P.items():
    ax.add_patch(Ellipse((x, y), W if k != "BROADCAST" else 1.9, H, facecolor="white", edgecolor="black", lw=1.3))
    ax.text(x, y, k, ha="center", va="center", fontsize=12)

def arr(p, q, rad=0.0):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=12, lw=1.0, color="black",
                                 connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0))

arr((0.75, 1.6), (2.25, 1.6)); ax.text(1.5, 1.72, "epoch tick", ha="center", va="bottom", fontsize=10.5)
arr((3.75, 1.6), (5.25, 1.6)); ax.text(4.5, 1.72, "$2n+W$ cycles", ha="center", va="bottom", fontsize=10.5)
arr((6.0, 1.29), (6.0, 0.31)); ax.text(6.12, 0.8, "$q=\\lfloor 16C_L/(C_L+C_G)\\rfloor$\n5 cycles", ha="left", va="center", fontsize=10.5)
arr((5.25, 0), (3.95, 0)); ax.text(4.6, 0.12, "$k^*=$table$[q]$", ha="center", va="bottom", fontsize=10.5)
ax.text(4.6, -0.12, "clamp, damp", ha="center", va="top", fontsize=10.5)
arr((2.05, 0), (0.75, 0)); ax.text(1.4, 0.12, "$\\leq 2n-1$ cycles", ha="center", va="bottom", fontsize=10.5)
arr((0, 0.31), (0, 1.29)); ax.text(-0.12, 0.8, "first frame start\n$\\geq 256$ cycles\nafter tick", ha="right", va="center", fontsize=10.5)
# self loop on COUNT
ax.add_patch(FancyArrowPatch((-0.35, 1.88), (0.35, 1.88), arrowstyle="-|>", mutation_scale=12, lw=1.0,
                             color="black", connectionstyle="arc3,rad=-1.6"))
ax.text(0, 2.55, "every 16 cycles: $C_L$ += occ$_L$,  $C_G$ += occ$_G$", ha="center", va="bottom", fontsize=10.5)
# start marker
ax.add_patch(Circle((-1.55, 1.6), 0.06, color="black"))
arr((-1.5, 1.6), (-0.75, 1.6))
ax.set_xlim(-2.4, 8.4)
ax.set_ylim(-0.5, 2.9)
ax.set_aspect("equal")
ax.axis("off")
save(fig, "fig13_fsm_controller")
