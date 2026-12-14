"""Shared loading, parsing and style for the results summary and the paper."""
import csv, re, os, glob, statistics as st
from collections import defaultdict

# In the repository these scripts live in results/summary/ and read results/ directly;
# in the cloud work folder they read a staged copy (R/ and tr/ next to them).
ROOT = os.path.dirname(os.path.abspath(__file__))
if os.path.isdir(os.path.join(ROOT, 'R')):
    R = os.path.join(ROOT, 'R')
    TR = os.path.join(ROOT, 'tr')
    PAPER = os.path.join(ROOT, 'paper')
    E11CSV = os.path.join(ROOT, 'E11_summary.csv')
    HTML_OUT = os.path.join(ROOT, 'Results_Summary.html')
else:
    R = os.path.dirname(ROOT)                                   # results/
    TR = None                                                   # results/<exp>/trace/
    PAPER = os.path.join(os.path.dirname(R), 'paper')           # paper/ at the repository root
    E11CSV = os.path.join(R, 'E11', 'E11_summary.csv')
    HTML_OUT = os.path.join(R, 'Results_Summary.html')

# ---- design identity: fixed colour per entity (validated slots 1-4) ----
DES = ['A', 'B', 'C', 'D']
NAME = {'A': 'A: XY router, no bypass', 'B': 'B: BuffeRS [1]',
        'C': 'C: two-level, fixed k', 'D': 'D: proposed (adaptive k)'}
SHORT = {'A': 'A (XY)', 'B': 'B (BuffeRS)', 'C': 'C (fixed k)', 'D': 'D (proposed)'}
COL = {'D': '#257de0', 'B': '#f47230', 'C': '#00b894', 'A': '#f2a600'}      # light
COL_DARK = {'D': '#338ced', 'B': '#e76624', 'C': '#00a888', 'A': '#d28e05'}
TOKEN = {'D': '--sD', 'B': '--sB', 'C': '--sC', 'A': '--sA'}
MARK = {'D': 'o', 'B': 's', 'C': '^', 'A': 'D'}
LS = {'D': '-', 'B': '--', 'C': '-.', 'A': ':'}
INK, INK2, GRID, AXIS = '#191919', '#666666', '#e7e7e7', '#c2c2c2'

PAT_NAME = {'uniform': 'Uniform', 'transpose': 'Transpose', 'bitrot': 'Bit rotation',
            'shuffle': 'Shuffle', 'bitcomp': 'Bit complement', 'hotspot': 'Hotspot',
            'region': 'Region-local 0.5', 'phase': 'Phase'}
PATS6 = ['uniform', 'transpose', 'bitrot', 'shuffle', 'bitcomp', 'hotspot']


def rows(path):
    with open(path, newline='') as f:
        return list(csv.DictReader(f))


def fnum(s, default=None):
    try:
        return float(s)
    except (TypeError, ValueError):
        return default


def kfrac(run_id):
    m = re.search(r'_k([0-9.]+)', run_id)
    return float(m.group(1)) if m else None


def seed_of(run_id, r=None):
    m = re.search(r'_s(\d+)$', run_id)
    if m:
        return int(m.group(1))
    return int(r['seed']) if r and r.get('seed', '').isdigit() else 1


def acc(r):
    o = fnum(r['thr_off'])
    return fnum(r['thr_acc']) / o if o else None


def load(exp):
    """Rows of results/<exp>/<exp>.csv with handy parsed fields."""
    out = []
    for r in rows(os.path.join(R, exp, exp + '.csv')):
        r = dict(r)
        r['k'] = kfrac(r['run_id'])
        r['s'] = seed_of(r['run_id'], r)
        r['lat'] = fnum(r['lat_avg'])
        r['p99'] = fnum(r['lat_p99'])
        r['acc'] = acc(r)
        r['byp'] = fnum(r['byp_pkt'], 0.0)
        r['km'] = fnum(r['k_mean'])
        r['tL'] = fnum(r['turn_max_L'])
        r['tG'] = fnum(r['turn_max_G'])
        r['N'] = int(r['N'])
        out.append(r)
    return out


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def trace(run_id):
    p = os.path.join(TR, run_id + '.csv') if TR else os.path.join(R, run_id.split('_')[0], 'trace', run_id + '.csv')
    if not os.path.exists(p):
        return []
    return [dict(cycle=int(r['cycle']), pkts=int(r['pkts']), lat=fnum(r['lat_avg']),
                 kL=fnum(r['k_L']), share=fnum(r['share_L'])) for r in rows(p)]


# ---- timetable arithmetic (Section III of the paper, slide 17-19 formulas) ----
def tt(n, bmax=10):
    hmax = 2 * (n - 1)
    S = hmax + 1
    T = 2 * hmax + bmax - 4
    Lslot = S + n * T
    nslot = n * (n + 1) // 2
    return dict(n=n, hmax=hmax, S=S, T=T, Lslot=Lslot, nslot=nslot, R=nslot * Lslot)
