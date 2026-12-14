#!/usr/bin/env python3
# =============================================================================
# File      syn/tools/collect_syn.py                            Tracker: F65 (E11)
# Purpose   Collect the Genus reports of every run in syn/genus/runs into
#           results/synth/: E11_summary.csv (one row per run: area, flip-flops,
#           slack, maximum frequency, power) and E11_blocks.csv (area of every
#           block, as a share of the tile and of the router, the breakdown of
#           [1]'s Fig. 18), then print both and design B against [1].
# Usage     python3 syn/tools/collect_syn.py [runs folder] [output folder]
#           (defaults syn/genus/runs and results/synth; run from the root)
# Notes     The parsers accept the Genus stylus formats and the older legacy
#           ones; a value a report does not have is left empty. Power from a
#           SAIF is scaled from the 100 MHz testbench clock to the synthesis
#           clock (dynamic part only); the raw numbers stay in the CSV.
# =============================================================================
import csv
import os
import re
import sys

RUNS = sys.argv[1] if len(sys.argv) > 1 else 'syn/genus/runs'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'results/synth'
SIM_CLK_MHZ = 100.0          # mesh_bench: always #5 clk = ~clk, timescale 1ns

# [1], Fig. 18 and Sec. IV-D: router area and shares (Design Compiler, library not stated)
REF = {2: dict(router=117028.0, inputs=50.4, xbar=20.8, buffers_units=4305.3, bu_share=3.7),
       4: dict(router=168044.0, inputs=64.1, xbar=14.4, buffers_units=4436.3, bu_share=2.6)}

NUM = re.compile(r'^-?\d+(\.\d+)?([eE][-+]?\d+)?$')


def read(path):
    try:
        with open(path, errors='replace') as f:
            return f.read()
    except OSError:
        return ''


# ---------------------------------------------------------------- area.rpt
def parse_area(text):
    """Rows of the hierarchical area report: (path, leaf, module, cells, cell_area, total_area)."""
    rows, stack, started = [], [], False
    for line in text.splitlines():
        if not started:
            if re.search(r'Instance', line) and re.search(r'Area', line):
                started = True
            continue
        if not line.strip() or set(line.strip()) <= set('-='):
            continue
        tok = line.split()
        j = next((i for i, t in enumerate(tok) if i > 0 and NUM.match(t)), None)
        if j is None:
            continue
        nums = []
        for t in tok[j:]:
            if NUM.match(t):
                nums.append(float(t))
            else:
                break
        if len(nums) < 2:
            continue
        indent = len(line) - len(line.lstrip(' '))
        depth = indent // 2
        leaf, module = tok[0], (tok[1] if j >= 2 else '')
        cells = int(nums[0])
        cell_area = nums[1]
        total = nums[3] if len(nums) >= 4 else (nums[2] if len(nums) == 3 else nums[1])
        while stack and stack[-1][0] >= depth:
            stack.pop()
        stack.append((depth, leaf))
        path = '/'.join(s[1] for s in stack)
        rows.append((path, leaf, module, cells, cell_area, total))
    return rows


def short(name):
    """Last instance name: g_port[0].u_in -> u_in."""
    return re.split(r'[./]', name)[-1]


def owner(path):
    """The nearest enclosing u_* instance, skipping generate scopes (g_*)."""
    parts = [short(p) for p in re.split(r'/', path)][:-1]
    for p in reversed(parts):
        if p.startswith('u_') or p.startswith('syn_'):
            return p
    return ''


TIMETABLE = re.compile(r'^u_(cnt|tab|tab_l|tab_g|g2r|g2r_nxt|g2r_l|g2r_ln|g2r_g|g2r_gn|seq)$')


def blocks(rows):
    b = dict(tile=0.0, router=0.0, input_units=0.0, output_units=0.0, switch_alloc=0.0,
             crossbar=0.0, bypass=0.0, ni=0.0, reservation=0.0, timetable=0.0, ctrl_node=0.0,
             ctrl=0.0)
    if not rows:
        return b
    b['tile'] = rows[0][5]
    for path, leaf, module, cells, ca, tot in rows[1:]:
        n, o = short(leaf), owner(path)
        if n == 'u_tile':
            b['tile'] = tot
        elif n == 'u_ctrl':
            b['ctrl'] = tot
        elif n == 'u_router' and o == 'u_tile':
            b['router'] = tot
        elif n == 'u_ni' and o == 'u_tile':
            b['ni'] = tot
        elif o == 'u_tile' and TIMETABLE.match(n):
            b['timetable'] += tot
        elif o == 'u_tile' and n in ('u_dm', 'u_cn'):
            b['ctrl_node'] += tot
        elif o == 'u_router':
            key = {'u_in': 'input_units', 'u_out': 'output_units', 'u_sa': 'switch_alloc',
                   'u_xb': 'crossbar', 'u_src': 'bypass', 'u_relay': 'bypass',
                   'u_cxr': 'bypass'}.get(n)
            if key:
                b[key] += tot
        elif o == 'u_ni' and n == 'u_resv':
            b['reservation'] += tot
    if not b['ctrl'] and rows and not b['router']:
        b['ctrl'] = rows[0][5]
    return b


# ---------------------------------------------------------------- timing.rpt
def parse_slack(text):
    for pat in (r'Path\s+1:\s+(?:MET|VIOLATED)\s*\(\s*(-?[\d.]+)\s*ps\)',
                r'Slack:=\s*(-?[\d.]+)',
                r'Timing slack\s*:\s*(-?[\d.]+)\s*(ps|ns)?'):
        m = re.search(pat, text)
        if m:
            v = float(m.group(1))
            if len(m.groups()) > 1 and m.group(2) == 'ns':
                v *= 1000.0
            return v
    return None


# ---------------------------------------------------------------- power.rpt
UNIT = {'W': 1e3, 'mW': 1.0, 'uW': 1e-3, 'nW': 1e-6, 'pW': 1e-9}


def parse_power(text):
    """(leakage, internal, switching, total) in mW, or Nones."""
    m = re.search(r'Power Unit:\s*(\w+)', text)
    if m:
        k = UNIT.get(m.group(1), 1.0)
        s = re.search(r'Subtotal\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)', text)
        if s:
            v = [float(x) * k for x in s.groups()]
            return v[0], v[1], v[2], v[3]
    # legacy: "Leakage Dynamic Total" with the unit in brackets, first data row
    m = re.search(r'Power\s*\((\w+)\)', text)
    if m:
        k = UNIT.get(m.group(1), 1e-6)
        for line in text.splitlines():
            tok = line.split()
            nums = [t for t in tok if NUM.match(t)]
            if len(tok) >= 4 and len(nums) >= 3 and not tok[0].startswith('-'):
                leak, dyn, tot = (float(x) * k for x in nums[-3:])
                return leak, dyn, 0.0, tot
    return None, None, None, None


# ---------------------------------------------------------------- gates.rpt
def parse_gates(text):
    seq = tot = None
    for line in text.splitlines():
        tok = line.split()
        if len(tok) >= 2 and NUM.match(tok[1]):
            if tok[0].lower() == 'sequential':
                seq = int(float(tok[1]))
            elif tok[0].lower() == 'total':
                tot = int(float(tok[1]))
    return seq, tot


def summary(run):
    d = {}
    for line in read(os.path.join(run, 'summary.txt')).splitlines():
        p = line.split(None, 1)
        if len(p) == 2:
            d[p[0]] = p[1].strip()
    return d


def pct(a, b):
    return round(100.0 * a / b, 2) if a and b else ''


def main():
    if not os.path.isdir(RUNS):
        sys.exit('collect_syn: no %s; run syn/genus/run_all.sh first' % RUNS)
    os.makedirs(OUT, exist_ok=True)
    srows, brows = [], []
    for name in sorted(os.listdir(RUNS)):
        run = os.path.join(RUNS, name)
        if not os.path.isfile(os.path.join(run, 'area.rpt')):
            continue
        meta = summary(run)
        period_ns = float(meta.get('period_ns', '1.0'))
        rows = parse_area(read(os.path.join(run, 'area.rpt')))
        b = blocks(rows)
        slack = parse_slack(read(os.path.join(run, 'timing.rpt')))
        fmax = round(1e6 / (period_ns * 1000.0 - slack), 1) if slack is not None else ''
        leak, inte, sw, tot = parse_power(read(os.path.join(run, 'power.rpt')))
        saif = meta.get('saif', 'none') != 'none'
        scale = (1000.0 / period_ns) / SIM_CLK_MHZ if saif else 1.0
        dyn = (inte or 0.0) + (sw or 0.0)
        tot_scaled = (leak or 0.0) + dyn * scale if tot is not None else ''
        seq, cells = parse_gates(read(os.path.join(run, 'gates.rpt')))
        m = re.match(r'syn_tile_([a-d])_v(\d)', name)
        design, vcs = (m.group(1).upper(), int(m.group(2))) if m else ('', '')
        bypass_units = b['bypass'] + b['timetable'] + b['reservation']
        srows.append(dict(
            run=name, design=design, vcs=vcs, period_ns=period_ns,
            area_um2=round(rows[0][5], 1) if rows else '', cells=cells or (rows[0][3] if rows else ''),
            flip_flops=seq or '', router_um2=round(b['router'], 1),
            bypass_units_um2=round(bypass_units, 1), ctrl_node_um2=round(b['ctrl_node'], 1),
            slack_ps=slack if slack is not None else '', fmax_mhz=fmax,
            power_source='SAIF (scaled to %g MHz)' % (1000.0 / period_ns) if saif else 'default activity',
            leakage_mw=round(leak, 4) if leak is not None else '', internal_mw=round(inte, 4) if inte is not None else '',
            switching_mw=round(sw, 4) if sw is not None else '', total_mw_raw=round(tot, 4) if tot is not None else '',
            total_mw=round(tot_scaled, 4) if tot_scaled != '' else ''))
        for k in ('router', 'input_units', 'output_units', 'switch_alloc', 'crossbar', 'bypass',
                  'ni', 'reservation', 'timetable', 'ctrl_node', 'ctrl'):
            if b[k]:
                brows.append(dict(run=name, block=k, area_um2=round(b[k], 1),
                                  pct_of_tile=pct(b[k], b['tile'] or (rows[0][5] if rows else 0)),
                                  pct_of_router=pct(b[k], b['router']) if k in (
                                      'input_units', 'output_units', 'switch_alloc', 'crossbar',
                                      'bypass') else ''))
    if not srows:
        sys.exit('collect_syn: no run with an area.rpt under %s' % RUNS)
    for fname, rows in (('E11_summary.csv', srows), ('E11_blocks.csv', brows)):
        with open(os.path.join(OUT, fname), 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
    print('%-16s %10s %9s %10s %9s %8s %9s' % ('run', 'area um2', 'flops', 'router', 'slack ps',
                                               'fmax MHz', 'power mW'))
    for r in srows:
        print('%-16s %10s %9s %10s %9s %8s %9s' % (r['run'], r['area_um2'], r['flip_flops'],
                                                   r['router_um2'], r['slack_ps'], r['fmax_mhz'],
                                                   r['total_mw']))
    print('\nDesign B against [1] (Fig. 18):')
    for v in (2, 4):
        name = 'syn_tile_b_v%d' % v
        bl = {x['block']: x for x in brows if x['run'] == name}
        if 'router' not in bl:
            continue
        r = REF[v]
        router = bl['router']['area_um2']
        bu = sum(bl[k]['area_um2'] for k in ('bypass', 'timetable', 'reservation') if k in bl)
        print('  %d VCs: router %.0f um2 ([1] %.0f); input units %s%% ([1] %.1f%%); crossbar %s%% '
              '([1] %.1f%%); BuffeRS units %.0f um2 = %.1f%% of router+units ([1] %.1f um2, %.1f%%)'
              % (v, router, r['router'], bl.get('input_units', {}).get('pct_of_router', '-'), r['inputs'],
                 bl.get('crossbar', {}).get('pct_of_router', '-'), r['xbar'], bu,
                 100.0 * bu / (router + bu - bl.get('bypass', {}).get('area_um2', 0.0)) if router else 0.0,
                 r['buffers_units'], r['bu_share']))
    print('\nWritten: %s/E11_summary.csv, %s/E11_blocks.csv' % (OUT, OUT))


if __name__ == '__main__':
    main()
