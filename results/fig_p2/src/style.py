"""Common IEEE grayscale style: black text and lines on white, serif (Times-like) fonts."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = "/mnt/user-data/outputs/fig_p2"

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Liberation Serif", "TeX Gyre Termes", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 11,
    "axes.titlesize": 11,
    "axes.labelsize": 11,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 10,
    "axes.linewidth": 0.8,
    "axes.edgecolor": "black",
    "axes.labelcolor": "black",
    "text.color": "black",
    "xtick.color": "black",
    "ytick.color": "black",
    "xtick.direction": "in",
    "ytick.direction": "in",
    "xtick.top": True,
    "ytick.right": True,
    "legend.frameon": True,
    "legend.edgecolor": "black",
    "legend.fancybox": False,
    "legend.framealpha": 1.0,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
    "lines.linewidth": 1.0,
    "lines.color": "black",
    "patch.edgecolor": "black",
    "hatch.color": "black",
    "hatch.linewidth": 0.6,
    "svg.fonttype": "path",
})

# grayscale fills (text stays black on all of them)
G0, G1, G2, G3 = "white", "0.88", "0.74", "0.60"


def save(fig, name):
    fig.savefig(f"{OUT}/{name}.png", dpi=300, bbox_inches="tight", pad_inches=0.04)
    fig.savefig(f"{OUT}/{name}.svg", bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    print("saved", name)
