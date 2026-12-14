import sys, time, os
from figs import *
fns = [('e0', fig_e0), ('e1_4', lambda m: fig_e1(m, 4)), ('e1_8', lambda m: fig_e1(m, 8)), ('turns', fig_turns),
       ('e5', fig_e5), ('e6', fig_e6), ('e9', fig_e9), ('stab', fig_stability), ('warm', fig_warm),
       ('scale', fig_scale), ('e10', fig_e10), ('e11', fig_e11)]
import json
svgs = {}
for name, fn in fns:
    t = time.time()
    p = fn('paper')
    svgs[name] = fn('html')
    print(name, 'ok', p, len(svgs[name]), f'{time.time()-t:.1f}s')
json.dump(svgs, open(os.path.join(ROOT, 'svgs.json'), 'w'))
fig_ctrl_combo(); fig_tail_combo()
