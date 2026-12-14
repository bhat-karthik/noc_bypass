import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from common import tt, PAPER
import os
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 7.0, 'pdf.fonttype': 42})
LOC, GLB = '#b9d6f5', '#d9d9d9'
LOCE, GLBE = '#1b64be', '#666666'
fig, ax = plt.subplots(figsize=(7.16, 1.75))
Lg, Ll, k = 287, 79, 4
# row 1: BuffeRS round on 8x8 (first 2,600 cycles of its 10,332)
y1, y2, hgt = 1.15, 0.15, 0.62
x = 0
for i in range(8):
    ax.add_patch(Rectangle((x, y1), Lg, hgt, facecolor=GLB, edgecolor=GLBE, lw=0.5))
    ax.text(x + Lg / 2, y1 + hgt / 2, f'G{i + 1}', ha='center', va='center')
    x += Lg
ax.text(-40, y1 + hgt / 2, 'BuffeRS [1]\n(8×8)', ha='right', va='center')
# row 2: two-level frames, k_L = 4
x = 0; li = 0; gi = 0
for _f in range(4):
    for j in range(k):
        ax.add_patch(Rectangle((x, y2), Ll, hgt, facecolor=LOC, edgecolor=LOCE, lw=0.5))
        ax.text(x + Ll / 2, y2 + hgt / 2, f'L{li % 10 + 1}', ha='center', va='center', fontsize=6)
        x += Ll; li += 1
    ax.add_patch(Rectangle((x, y2), Lg, hgt, facecolor=GLB, edgecolor=GLBE, lw=0.5))
    ax.text(x + Lg / 2, y2 + hgt / 2, f'G{gi + 1}', ha='center', va='center')
    x += Lg; gi += 1
ax.text(-40, y2 + hgt / 2, 'Two-level frame\n($k_L$ = 4)', ha='right', va='center')
# frame bracket
F = k * Ll + Lg
ax.annotate('', xy=(0, y2 - 0.07), xytext=(F, y2 - 0.07), arrowprops=dict(arrowstyle='<->', lw=0.6, color='#191919'))
ax.text(F / 2, y2 - 0.12, f'frame F = $k_L L_{{loc}} + L_{{glob}}$ = {F} cycles', ha='center', va='top', fontsize=6.5)
ax.annotate('', xy=(0, y1 + hgt + 0.07), xytext=(Lg, y1 + hgt + 0.07), arrowprops=dict(arrowstyle='<->', lw=0.6, color='#191919'))
ax.text(Lg / 2, y1 + hgt + 0.11, f'$L_{{slot}}$ = {Lg}', ha='center', va='bottom', fontsize=6.5)
ax.text(2480, y1 + hgt / 2, '… 36 slots: one round\nR = 10,332 cycles', ha='left', va='center', fontsize=6.5)
ax.text(2480, y2 + hgt / 2, 'L: 10 local slots run in all four\n4×4 regions at once (79 cycles);\nG: 36 global slots, one per frame', ha='left', va='center', fontsize=6.5)
ax.set_xlim(-60, 3650); ax.set_ylim(-0.25, 2.05)
ax.axis('off')
fig.savefig(os.path.join(PAPER, 'figs', 'frame.pdf'), bbox_inches='tight', pad_inches=0.02)
print('ok')
