"""E11 power with recorded switching activity (Genus run of 14 Dec, 16 ns netlists, 4 VCs).

Reads results/E11/E11_summary.csv (rows syn_tile_*_v4_p16) and results/E11/p16_reports/
(power.rpt, power_hier.rpt, timing.rpt, saif_annotation.txt of each design) and writes
results/E11/E11_power.csv and results/E11/E11_power_blocks.csv, which build_html.py reads.

Genus reports power at the activity of the SAIF, recorded with the testbench's 100 MHz clock
(compute_power -use_clock_freq stim). Dynamic power scales with the clock, so
  energy per cycle (pJ) = dynamic mW at 100 MHz / 100 MHz,   P(f) = leakage + dynamic * f / 100 MHz.
Run:  python3 e11_power.py   (from results/summary/)
"""
import csv, os, re
from common import E11CSV, R

E11DIR = os.path.dirname(E11CSV)
P16 = os.path.join(E11DIR, 'p16_reports')
SAIF_DIR = os.path.join(os.path.dirname(R), 'syn', 'saif')
F_SAIF = 100.0                                   # MHz, testbench clock of the SAIF runs
# cycles recorded in syn/saif/<tb>_tile33.saif (DURATION / clk_i TC); used when the SAIFs are not at hand
SAIF_CYCLES = {'A': 12069, 'B': 12069, 'C': 12069, 'D': 173921}
TB = {'A': 'tb_mesh', 'B': 'tb_mesh_b', 'C': 'tb_mesh_c', 'D': 'tb_mesh_d'}


def saif_cycles(d):
    p = os.path.join(SAIF_DIR, TB[d] + '_tile33.saif')
    if not os.path.exists(p):
        return SAIF_CYCLES[d]
    dur = tc = None
    with open(p) as f:
        for _ in range(60):
            line = f.readline()
            m = re.search(r'\(DURATION\s+(\d+)\)', line)
            if m:
                dur = int(m.group(1))
            m = re.search(r'\(clk_i .*\(TC (\d+)\)', line)
            if m:
                tc = int(m.group(1))
    return tc // 2 if tc else SAIF_CYCLES[d]


def power_rpt(d):
    out = {}
    for line in open(os.path.join(P16, f'{d.lower()}_power.rpt')):
        f = line.split()
        if f[:1] == ['Subtotal']:
            out['leak'], out['int'], out['sw'], out['tot'] = (float(x) * 1e3 for x in f[1:5])   # mW
        if f[:1] == ['register']:
            out['reg_pct'] = float(f[-1].rstrip('%'))
    return out


def hier(d):
    rows_ = []
    for line in open(os.path.join(P16, f'{d.lower()}_power_hier.rpt')):
        f = line.split()
        if len(f) == 8 and f[0].isdigit() and f[7].startswith('/'):
            rows_.append((int(f[6]), f[7], float(f[5]) * 1e3))          # level, instance, total mW
    return rows_


def blocks(d):
    h = hier(d)
    top = h[0][2]
    def pick(pred):
        return sum(p for lvl, inst, p in h if pred(lvl, inst))
    tile = pick(lambda l, i: l == 1)
    router = pick(lambda l, i: l == 2 and i.endswith('/u_router'))
    byp = pick(lambda l, i: l == 3 and '/u_router/g_bypass.' in i)
    ni = pick(lambda l, i: l == 2 and i.endswith('/u_ni'))
    ej = pick(lambda l, i: l == 3 and i.endswith('/u_ni/u_ej'))
    inj = pick(lambda l, i: l == 3 and i.endswith('/u_ni/u_inj'))
    ctrl = pick(lambda l, i: l == 2 and '.g_ctrl.' in i)
    tt = pick(lambda l, i: l == 2 and re.search(r'/u_tile/g_tt2?\.', i) and '.g_ctrl.' not in i)
    b = [('router without bypass units', router - byp), ('bypass units', byp), ('NI ejection buffer', ej),
         ('NI injection', inj), ('NI other', ni - ej - inj), ('timetable', tt), ('controller (demand counters, node)', ctrl)]
    b.append(('rest of the tile', top - sum(v for _, v in b)))
    b.append(('total', top))
    return b


def annot(d):
    out = {}
    for line in open(os.path.join(P16, f'{d.lower()}_saif_annotation.txt')):
        f = line.split()
        if f[:1] == ['Flop'] and 'flop_pct' not in out and f[-1] != 'N/A':     # 'Sequential Outputs / Flop', not 'DFT / Flop Outputs'
            out['flop_pct'] = float(f[-1].rstrip('%'))
        if line.strip().startswith('RTL Driver nets'):
            out['rtl_pct'] = float(f[-1].rstrip('%'))
    return out


def worst_start(d):
    for line in open(os.path.join(P16, f'{d.lower()}_timing.rpt')):
        m = re.search(r'Startpoint:\s+\(\w\)\s+(\S+)', line)
        if m:
            return m.group(1)
    return ''


def main():
    S = {r['run']: r for r in csv.DictReader(open(E11CSV))}
    out, blk = [], []
    for d in 'ABCD':
        s = S[f'syn_tile_{d.lower()}_v4_p16']
        p, a = power_rpt(d), annot(d)
        dyn = p['int'] + p['sw']                                           # mW at 100 MHz
        out.append({'design': d, 'vcs': 4, 'period_ns': float(s['period_ns']), 'area_um2': float(s['area_um2']),
                    'cells': int(s['cells']), 'flip_flops': int(s['flip_flops']), 'wns_ps': float(s['slack_ps']),
                    'worst_path_start': worst_start(d), 'saif_cycles': saif_cycles(d),
                    'flops_annotated_pct': a['flop_pct'], 'rtl_nets_annotated_pct': a['rtl_pct'],
                    'leakage_uw': round(p['leak'] * 1e3, 2), 'internal_mw_100mhz': round(p['int'], 4),
                    'switching_mw_100mhz': round(p['sw'], 4), 'register_share_pct': p['reg_pct'],
                    'dynamic_pj_per_cycle': round(dyn / F_SAIF * 1e3, 2),
                    'power_mw_50mhz': round(p['leak'] + dyn * 50 / F_SAIF, 4),
                    'power_mw_62p5mhz': round(p['leak'] + dyn * 62.5 / F_SAIF, 4)})
        for name, v in blocks(d):
            blk.append({'design': d, 'block': name, 'mw_at_100mhz': round(v, 5)})
    b50 = next(r['power_mw_50mhz'] for r in out if r['design'] == 'B')
    for r in out:
        r['power_vs_b_pct'] = round((r['power_mw_50mhz'] / b50 - 1) * 100, 2)
    tot = {r['design']: r['mw_at_100mhz'] for r in blk if r['block'] == 'total'}
    for r in blk:
        r['pct_of_tile'] = round(r['mw_at_100mhz'] / tot[r['design']] * 100, 2)
    for name, rows_ in (('E11_power.csv', out), ('E11_power_blocks.csv', blk)):
        with open(os.path.join(E11DIR, name), 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rows_[0].keys()))
            w.writeheader()
            w.writerows(rows_)
    for r in out:
        print(r['design'], r['power_mw_50mhz'], r['dynamic_pj_per_cycle'], r['power_vs_b_pct'], r['worst_path_start'],
              r['saif_cycles'], r['flops_annotated_pct'])


if __name__ == '__main__':
    main()
