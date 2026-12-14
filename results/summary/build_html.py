"""results/Results_Summary.html: every experiment E0-E17 (+S06, E11) in one page."""
import json, re, os, html as H, datetime
from common import *
from figs import turn_data, warm_data, scale_data, e11_rows

SVG = json.load(open(os.path.join(ROOT, 'svgs.json')))
esc = H.escape


def uniq_ids(svg, pfx):
    ids = set(re.findall(r'id="([^"]+)"', svg))
    for i in sorted(ids, key=len, reverse=True):
        svg = svg.replace(f'id="{i}"', f'id="{pfx}-{i}"').replace(f'#{i}"', f'#{pfx}-{i}"').replace(f'#{i})', f'#{pfx}-{i})')
    return svg


def chart(key, caption):
    return (f'<figure class="chart"><div class="svgwrap">{uniq_ids(SVG[key], key)}</div>'
            f'<figcaption>{caption}</figcaption></figure>')


def num(x, d=1):
    if x is None:
        return '–'
    if isinstance(x, str):
        return esc(x)
    if abs(x) >= 1000:
        return f'{x:,.0f}'
    return f'{x:.{d}f}'


def table(head, body, caption=None, cls=''):
    t = [f'<div class="tw"><table class="{cls}">']
    if caption:
        t.append(f'<caption>{caption}</caption>')
    t.append('<thead><tr>' + ''.join(f'<th>{h}</th>' for h in head) + '</tr></thead><tbody>')
    for r in body:
        t.append('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>')
    t.append('</tbody></table></div>')
    return ''.join(t)


def sat_tag(r):
    return {'0': '', '1': ' <span class="tag t1">sat</span>', '2': ' <span class="tag t2">JAM</span>'}[r['sat']]


def lat_cell(r):
    if r['sat'] == '2':
        return '<span class="muted">jam</span>'
    return num(r['lat'])


sections = []
index_rows = []


def section(eid, title, question, setup, body, finding, files, points, status='done'):
    index_rows.append((f'<a href="#{eid.lower()}">{eid}</a>', esc(question), points,
                       '<span class="tag ok">done</span>' if status == 'done' else f'<span class="tag t1">{status}</span>', finding[0]))
    f_html = ''.join(f'<li>{x}</li>' for x in finding)
    sections.append(f'''
<section id="{eid.lower()}">
  <h2><span class="eid">{eid}</span> {title}</h2>
  <p class="q">{question}</p>
  <div class="setup"><b>Setup.</b> {setup}</div>
  {body}
  <div class="find"><b>What it shows</b><ul>{f_html}</ul></div>
  <p class="files">Data: {files}</p>
</section>''')


# ------------------------------------------------------------------ counts
counts = {}
for e in ['E0_4x4', 'E0_8x8', 'E1_4x4', 'E1_8x8', 'E2_4x4_8x8', 'E2_16x16', 'E3', 'E4', 'E5', 'E6', 'E7', 'E8', 'E9',
          'E10', 'E12', 'E12b', 'E13', 'E14', 'E15', 'E16', 'E17', 'S06']:
    counts[e] = len(load(e))
counts['E0'] = len(rows(f'{R}/E0/R-1110-E0-01.csv')) + len(rows(f'{R}/E0/R-1110-E0-01_A.csv'))
TOTAL = sum(counts.values())

# ------------------------------------------------------------------ E0
e0 = load('E0_4x4')
def e0pt(d, p, V='4', pd='0.0', b='10'):
    sel = sorted([r for r in e0 if r['design'] == d and r['pattern'] == p and r['V'] == V and r['p_data'].startswith(pd)
                  and r['b_max'] in (b, '-')], key=lambda r: float(r['rate']))
    z = sel[0]['lat']
    s3 = next((float(r['rate']) for r in sel if r['lat'] > 3 * z), None)
    pk = max(fnum(r['thr_acc']) for r in sel)
    byp = max(r['byp'] for r in sel) * 100
    return z, s3, pk, byp, float(sel[-1]['rate'])
ref1 = {'bitrot': 14, 'transpose': 15, 'shuffle': 14}
b0 = []
for p in ['bitrot', 'transpose', 'shuffle']:
    zb, sb, pb, byb, top = e0pt('B', p)
    za, sa, pa, _, _ = e0pt('A', p)
    zb1, sb1, _, _, _ = e0pt('B', p, V='1')
    za1, sa1, _, _, _ = e0pt('A', p, V='1')
    b0.append([PAT_NAME[p], f'{zb:.1f}', str(ref1[p]), f'{(zb - ref1[p]) / ref1[p] * 100:+.0f}%',
               (f'{sb:.2f}' if sb else f'&gt;{top:.2f}'), '0.50–0.52', f'{pb:.3f}', f'{sa:.2f}', f'{byb:.2f}%',
               f'{sb1:.2f} / {sa1:.2f}'])
body = chart('e0', 'Mean latency against injection rate, 4×4, 4 VCs, single-flit packets, B_MAX 10 (E0_4x4). '
             'Hover a point for its value.')
body += table(['Pattern', 'Zero-load latency, B (cycles)', '[1]', 'Diff.', 'Saturation, B (3× zero-load)', '[1]',
               'Peak accepted, B (flits/node/cycle)', 'Saturation, A', 'Max. bypassed, B', '1 VC: saturation B / A'], b0,
              'Our BuffeRS (design B) against the numbers read from [1]; rates in packets/node/cycle')
section('E0', 'Does our BuffeRS reproduce the base paper?',
        'Is design B a faithful reimplementation of BuffeRS [1]?',
        f'Designs A (XY, no bypass) and B (BuffeRS). 4×4: 1 and 4 VCs, single-flit and one-third 5-flit packets, B_MAX 5, 10 and 15, '
        f'injection rates 0.02–0.52 ({counts["E0_4x4"]} points). 8×8: design B at the best 4×4 match, 11 rates 0.02–0.42, design A up to 0.22 '
        f'({counts["E0_8x8"]} points). First trial of 10 Nov kept as E0/ ({counts["E0"]} rows).',
        body,
        ['With 4 VCs and single-flit packets, zero-load latency is 13.0 / 14.9 / 13.0 cycles (bit rotation / transpose / shuffle) '
         'against [1]\'s 14 / 15 / 14: within 7 %. Saturation by [1]\'s 3×-zero-load rule is 0.50 packets/node/cycle or more, as in [1] (0.50–0.52).',
         'B saturates later than A because it routes minimal-adaptively; with 4 VCs under 1 % of packets bypass (under 2 % with mixed '
         'packet lengths), so the bypass itself carries little of the traffic.',
         'Deviation: with 1 VC both A and B saturate at 0.06–0.10 against [1]\'s 0.15–0.16, so the limit is our base router, not the bypass '
         '(recorded as an E0 deviation).',
         'B_MAX 5, 10 and 15 give the same zero-load latency (within 0.1 cycle) and nearly the same saturation point.'],
        '<code>results/E0_4x4/E0_4x4.csv</code>, <code>results/E0_8x8/E0_8x8.csv</code>, <code>results/E0/</code>; run logs R-1205-01, R-1205-02',
        counts['E0_4x4'] + counts['E0_8x8'] + counts['E0'])

# ------------------------------------------------------------------ E1
def e1_table(exp):
    rs = load(exp)
    out = []
    for p in PATS6:
        row = [PAT_NAME[p]]
        for k in (0.5, 0.8):
            b = mean([r['lat'] for r in rs if r['design'] == 'B' and r['pattern'] == p and r['k'] == k])
            for d in 'ACD':
                x = mean([r['lat'] for r in rs if r['design'] == d and r['pattern'] == p and r['k'] == k])
                row.append(f'{x / b:.3f}')
            row.insert(len(row) - 3, f'{b:.1f}')
        out.append(row)
    return out
hdr = ['Pattern', 'B at 0.5 (cycles)', 'A/B', 'C/B', 'D/B', 'B at 0.8 (cycles)', 'A/B', 'C/B', 'D/B']
body = chart('e1_4', 'E1_4x4: mean latency against offered load, six patterns, two seeds averaged. Latency curves stop at 0.8 of the knee (D67).')
body += table(hdr, e1_table('E1_4x4'), '4×4: latency of each design divided by design B\'s')
body += chart('e1_8', 'E1_8x8: the same on 8×8 (seed 1).')
body += table(hdr, e1_table('E1_8x8'), '8×8: latency of each design divided by design B\'s')
section('E1', 'Does two-level scheduling beat BuffeRS?',
        'Do the two-level frames (C) and the adaptive controller (D) change latency against BuffeRS (B) and against a plain XY router (A)?',
        f'Designs A–D, six synthetic patterns, ten fractions of each pattern\'s knee (0.1–1.2). 4×4 with two seeds ({counts["E1_4x4"]} points); '
        f'8×8 with seed 1, design D up to 0.95 ({counts["E1_8x8"]} points). The knee is the load at which B accepts less than 95 % of what is offered.',
        body,
        ['Up to 0.8 of the knee, C and D are within ±2.5 % of B on every pattern and both mesh sizes (D/B 0.976–1.015).',
         'A (XY) saturates far earlier on transpose, bit rotation and shuffle: B\'s advantage over A comes from minimal adaptive routing, '
         'because the bypass carries well under 1 % of packets.',
         'From 0.9 of the knee E1\'s latencies are not compared: D warmed up five epochs and A–C 2,000 cycles, and near the knee a longer run '
         'shows longer queues. E15 and E17 repeat those points with equal warm-ups.'],
        '<code>results/E1_4x4/E1_4x4.csv</code>, <code>results/E1_8x8/E1_8x8.csv</code>; R-1205-03, R-1205-06',
        counts['E1_4x4'] + counts['E1_8x8'])

# ------------------------------------------------------------------ E2 (+ turn intervals)
get = scale_data()
T = turn_data()
trow = []
for t in T:
    n = t['n']
    p = tt(n)
    trow.append([f'{n}×{n}', p['hmax'], p['T'], p['Lslot'], p['nslot'], f'{t["B"]:,}', t['kC'], f'{t["CL"]:,}', f'{t["CG"]:,}',
                 f'{t["DL"]:,}', f'{t["DG"]:,}', f'{t["B"] / t["CL"]:.1f}×'])
s_rows = []
for p in ['uniform', 'transpose', 'region']:
    for n in (4, 8, 16):
        r = [PAT_NAME[p], f'{n}×{n}']
        for d in 'BCD':
            r.append(num(get(n, d, p, 0.8, 'lat')))
        for d in 'BCD':
            v = get(n, d, p, 0.8, 'byp')
            r.append(f'{v * 100:.3f}%' if v is not None else '–')
        s_rows.append(r)
body = chart('turns', 'Cycles between two bypass turns of one router pair. B: one round R = N<sub>slot</sub>·L<sub>slot</sub> ≈ 2n⁴. '
             'C and D: worst gap for a pair inside a region (solid) and across regions (hatched); measured in simulation, equal to the formulas.')
body += table(['Mesh', 'H<sub>max</sub>', 'T', 'L<sub>slot</sub>', 'N<sub>slot</sub>', 'B: round R', 'C: k<sub>L</sub>', 'C: local worst',
               'C: global worst', 'D (k=1): local worst', 'D (k=1): global worst', 'R / C local'], trow,
              'Timetable arithmetic (B_MAX = 10; regions 2×2 on 4×4 and 4×4 otherwise) and measured turn intervals (cycles)')
body += chart('scale', 'Share of packets delivered by bypass at 0.8 of the knee, by mesh size (16×16 D from E14).')
body += table(['Pattern', 'Mesh', 'Latency B', 'C', 'D', 'Bypassed B', 'C', 'D'], s_rows,
              'Latency (cycles) and bypassed packets at 0.8 of the knee. 16×16: D from E14; transpose from E14 for all three (equal '
              'warm-ups; with a 2,000-cycle warm-up B and C showed 113 and 116 cycles).')
section('E2', 'Does the gain grow with mesh size?',
        'How do latency, bypass share and the time between bypass turns scale from 4×4 to 16×16?',
        f'Designs B–D, uniform, transpose and region-local 0.5 traffic at 0.2–1.2 of the knee. E2_4x4_8x8 ({counts["E2_4x4_8x8"]} points), '
        f'E2_16x16 ({counts["E2_16x16"]} points; its 13 remaining design-D points ran in E14 with epoch 32,768). 16×16 knees are estimates '
        '(half of 8×8\'s).',
        body,
        ['The two-level frame bounds the wait of a local pair by the region, not by the mesh: 1,651 cycles on 8×8 and 1,877 on 16×16, '
         'against BuffeRS rounds of 10,332 and 147,832 (6.3× and 79× shorter). The measured maxima equal the formulas.',
         'D chooses k<sub>L</sub> = 1 on these patterns (most demand is global), so its local bound is 3,660 / 11,660 cycles and its global '
         'bound stays close to BuffeRS\'s round.',
         'Latency at 0.8 of the knee is the same for B, C and D at every mesh size; the bypassed share falls with mesh size for every design '
         '(B: 0.38 % → 0.07 % → 0.01 % under uniform traffic), less steeply with the frames.'],
        '<code>results/E2_4x4_8x8/</code>, <code>results/E2_16x16/</code>, <code>results/E14/</code>; R-1206-xx, R-1207-01, R-1210-01',
        counts['E2_4x4_8x8'] + counts['E2_16x16'])

# ------------------------------------------------------------------ E3
e3 = load('E3')
r3 = []
for mesh in (4, 8):
    for V in ('1', '2', '4'):
        for p in ('uniform', 'transpose'):
            row = [f'{mesh}×{mesh}', V, PAT_NAME[p]]
            for k in (0.6, 0.9):
                for d in 'ABD':
                    rr = [r for r in e3 if r['N'] == mesh and r['V'] == V and r['pattern'] == p and r['design'] == d and r['k'] == k]
                    row.append(lat_cell(rr[0]) + sat_tag(rr[0]) if rr else '–')
            r3.append(row)
body = table(['Mesh', 'VCs', 'Pattern', 'A, 0.6', 'B, 0.6', 'D, 0.6', 'A, 0.9', 'B, 0.9', 'D, 0.9'], r3,
             'Mean latency (cycles) at 0.6 and 0.9 of the knee at that VC count; sat = accepted below 95 % of offered, JAM = did not empty')
section('E3', 'How do the results depend on the number of VCs?',
        'Does the picture change with 1, 2 or 4 virtual channels per port?',
        f'Designs A, B, D; 4×4 and 8×8; 1, 2, 4 VCs; uniform and transpose at 0.3–1.1 of the knee measured at that VC count ({counts["E3"]} points).',
        body,
        ['At 0.6 of the knee B and D agree within 1–2 % at every VC count; A is far behind on transpose from 2 VCs up (no adaptive routing).',
         'At 0.9 E3 still has unequal warm-ups (D five epochs, A and B 2,000 cycles), so the larger D values there are the warm-up effect '
         'seen in E15/E17, not a design difference; the 8×8, 1-VC uniform point of D jammed in its long run.'],
        '<code>results/E3/E3.csv</code>; R-1206-01', counts['E3'])

# ------------------------------------------------------------------ E4
e4 = load('E4')
r4 = []
for pd in ('0.000', '0.333', '0.500'):
    row = [{'0.000': 'single-flit', '0.333': '1/3 five-flit', '0.500': '1/2 five-flit'}[pd]]
    for k in (0.5, 0.9, 1.0, 1.1):
        for d in 'BD':
            rr = [r for r in e4 if r['design'] == d and r['p_data'].startswith(pd[:4]) and r['k'] == k]
            row.append(lat_cell(rr[0]) + sat_tag(rr[0]) if rr else '–')
    r4.append(row)
body = table(['Packet mix', 'B, 0.5', 'D, 0.5', 'B, 0.9', 'D, 0.9', 'B, 1.0', 'D, 1.0', 'B, 1.1', 'D, 1.1'], r4,
             'Mean latency (cycles), 8×8 uniform; D was run up to 0.9 of the knee')
section('E4', 'Does the packet mix change the picture?',
        'Do longer packets change how D compares with B?',
        f'Designs B and D, 8×8 uniform, share of 5-flit packets 0, 1/3 and 1/2, at E1\'s fractions of each mix\'s knee ({counts["E4"]} points).',
        body, ['B and D agree within 1.5 % at 0.5 and 0.9 of the knee for every mix; the mix moves the knee, not the comparison.',
               'Past the knee B collapses (accepted/offered 0.07–0.28), as in E12.'],
        '<code>results/E4/E4.csv</code>; R-1206-02', counts['E4'])

# ------------------------------------------------------------------ E5
e5 = load('E5')
r5 = []
for p in ('0.00', '0.25', '0.50', '0.75', '0.90'):
    row = [p]
    for d in 'BCD':
        rr = [r for r in e5 if r['design'] == d and f'_p{p}_' in r['run_id'] and r['k'] == 0.9][0]
        row.append(num(rr['lat']))
    for d in 'BCD':
        rr = [r for r in e5 if r['design'] == d and f'_p{p}_' in r['run_id'] and r['k'] == 0.9][0]
        row.append(f'{rr["byp"] * 100:.2f}%')
    rD = [r for r in e5 if r['design'] == 'D' and f'_p{p}_' in r['run_id'] and r['k'] == 0.9][0]
    row += [f'{rD["km"]:.2f}', f'{rD["tL"]:,.0f}', f'{rD["tG"]:,.0f}']
    r5.append(row)
body = chart('e5', 'E5, 8×8 at 0.9 of the knee: (a) mean k<sub>L</sub> over the run, (b) share of packets delivered by bypass.')
body += table(['Local share', 'Latency B', 'C', 'D', 'Bypassed B', 'C', 'D', 'D: mean k<sub>L</sub>', 'D: local worst gap', 'D: global worst gap'], r5,
              '8×8, region-local traffic at 0.9 of the knee (C: k<sub>L</sub> fixed at 4: local worst gap 1,651, global 21,708 cycles)')
section('E5', 'Where do regions pay off?',
        'Does the controller give local pairs more turns when more traffic stays inside its region?',
        f'Designs B–D, 8×8, region-local share 0, 0.25, 0.5, 0.75, 0.9 at 0.5 and 0.9 of each share\'s knee ({counts["E5"]} points).',
        body,
        ['The controller follows the demand: mean k<sub>L</sub> rises from 1.76 (no local traffic) to 2.57, 4.0 and 8.9 as the local share grows '
         'to 0.5, 0.75 and 0.9, and the local worst gap falls from 3,660 to 1,651 cycles.',
         'At a local share of 0.9 D bypasses 0.52 % of packets against 0.07 % for B (7×) and its latency is 7 % lower (32.3 against 34.7 cycles); '
         'with little local traffic the three designs have the same latency.'],
        '<code>results/E5/E5.csv</code>; R-1206-03', counts['E5'])

# ------------------------------------------------------------------ E6
e6 = load('E6')
r6 = []
for r in sorted(e6, key=lambda r: r['run_id']):
    r6.append([r['run_id'].replace('E6_', ''), num(r['lat']), num(r['p99'], 0), f'{r["byp"] * 100:.2f}%',
               num(r['km'], 2) if r['km'] else '–', r['k_changes'], esc(r['kL_trace'][:60] + ('…' if len(r['kL_trace']) > 60 else ''))])
body = chart('e6', 'E6: tile 0\'s k<sub>L</sub> during the run; uniform and region-local 0.75 traffic alternate every 100,000 or 300,000 cycles.')
body += table(['Point', 'Latency', 'p99', 'Bypassed', 'Mean k<sub>L</sub>', 'k changes', 'Plan of every epoch'], r6, 'E6 rows (8×8)')
section('E6', 'Does the controller follow changing traffic?',
        'When the traffic switches between global and local, does k<sub>L</sub> follow, and how fast?',
        f'Designs B–D, 8×8, phase traffic: uniform and region-local 0.75 alternating every 100,000 or 300,000 cycles, four phases, at 0.5 and '
        f'0.8 of the uniform knee, TRACE every 4,096 cycles ({counts["E6"]} long runs).',
        body,
        ['k<sub>L</sub> steps 4 → 2 → 1 in the uniform phase and 1 → 2 → 3 → 4 in the local phase: one damped step per 32,768-cycle epoch, '
         'so a change takes two to three epochs.',
         'Latency is the same for B, C and D (25.3 / 27.6 cycles at 0.5 / 0.8): at these loads the buffered path carries almost everything.'],
        '<code>results/E6/E6.csv</code>, <code>results/E6/trace/</code>; R-1207-01', counts['E6'])

# ------------------------------------------------------------------ E7
e7 = load('E7')
r7 = []
for p in ('uniform', 'hotspot', 'region'):
    for k in (0.5, 0.8, 0.95):
        row = [PAT_NAME[p] if p != 'region' else 'Region-local 0.5', f'{k:.2f}']
        for pol, d in [('fixed4', 'C'), ('PROP', 'D'), ('SQRT', 'D'), ('PROP_nodamp', 'D')]:
            kk = 1.0 if (d == 'C' and k == 0.95) else k
            rr = [r for r in e7 if r['policy'] == pol and r['pattern'] == p and r['k'] == kk]
            row.append((lat_cell(rr[0]) + sat_tag(rr[0]) + (f' <span class="muted">(k {rr[0]["km"]:.2f})</span>' if rr[0]['km'] else '')) if rr else '–')
        r7.append(row)
body = table(['Pattern', 'Load', 'C fixed k=4', 'D PROP', 'D SQRT', 'D PROP, no damping'], r7,
             'Mean latency (cycles) and mean k<sub>L</sub>, 8×8. C has no 0.95 point; its column shows 1.0 there.')
section('E7', 'What do regions and adaptivity each contribute?',
        'Does the choice of rule (proportional or square-root) or the damping matter?',
        f'Design C (k<sub>L</sub> fixed at 4) and design D with PROP, SQRT and PROP without damping; 8×8 uniform, hotspot and region-local 0.5 '
        f'at 0.2–1.2 of the knee ({counts["E7"]} points).',
        body,
        ['All variants give the same latency within 1 % below 0.95 of the knee; SQRT settles at a lower k<sub>L</sub> than PROP under region '
         'traffic (1.76 against 2.57) because the square root compresses the local-to-global ratio.',
         'Without damping the plan reaches its value in one epoch instead of two; under hotspot at 0.95 the damped controller has the lower '
         'latency (74 against 83 cycles).'],
        '<code>results/E7/E7.csv</code>; R-1206-02', counts['E7'])

# ------------------------------------------------------------------ E8
e8 = load('E8')
r8 = []
for tag, lab in [('ep8192', 'epoch 8,192'), ('ep16384', 'epoch 16,384'), ('ep32768', 'epoch 32,768 (default)'), ('ep65536', 'epoch 65,536'),
                 ('ep131072', 'epoch 131,072'), ('kmax7', 'K_MAX 7'), ('kmax31', 'K_MAX 31'), ('bmax5', 'B_MAX 5'), ('bmax15', 'B_MAX 15'),
                 ('reg2', '2×2 regions (traffic too)'), ('reg2t4', '2×2 regions, 4×4 traffic')]:
    row = [lab]
    for p in ('uniform', 'region'):
        for k in (0.4, 0.7, 0.95):
            rr = [r for r in e8 if f'_{tag}_{p}_' in r['run_id'] and r['k'] == k]
            row.append(num(rr[0]['lat'], 2) if rr else '–')
    rr = [r for r in e8 if f'_{tag}_' in r['run_id']][0]
    row += [f'{rr["tL"]:,.0f}', f'{rr["tG"]:,.0f}']
    r8.append(row)
body = table(['Setting', 'Uniform 0.4', '0.7', '0.95', 'Region 0.4', '0.7', '0.95', 'Local worst gap', 'Global worst gap'], r8,
             'Design D, 8×8: mean latency (cycles) and measured turn gaps (cycles)')
section('E8', 'How sensitive are the chosen parameters?',
        'Do the epoch length, the clamp K_MAX, the region size or B_MAX change the results?',
        f'Design D only, 8×8, uniform and region-local 0.5 at 0.4, 0.7 and 0.95 of the knee ({counts["E8"]} points).',
        body,
        ['The epoch changes latency by less than 1 % up to 0.7 of the knee (31.30–31.51 cycles at uniform 0.7) and stays within the seed '
         'spread at 0.95 (41–48): this is why 16×16 D could run with epoch 32,768 in E14.',
         'K_MAX has no effect here (the plan never exceeds 3); B_MAX moves the turn gaps (3,060–4,260 cycles) but not latency.',
         '2×2 regions cut the local worst gap to 930 cycles; with the traffic kept at 4×4 blocks latency is unchanged.'],
        '<code>results/E8/E8.csv</code>; R-1210-02', counts['E8'])

# ------------------------------------------------------------------ E9
e9 = load('E9')
r9 = []
for k in (0.5, 0.9):
    for s in (1, 2):
        row = [f'{k}', str(s)]
        for f in ('lat', 'p99', 'lat_max', 'lat_flow_max'):
            for d in 'BCD':
                rr = [r for r in e9 if r['design'] == d and r['k'] == k and r['s'] == s][0]
                v = rr[f] if f in ('lat', 'p99') else fnum(rr[f])
                row.append(num(v, 1 if f in ('lat', 'lat_flow_max') else 0))
        r9.append(row)
body = chart('e9', 'E9, hotspot traffic at 0.9 of the knee, 200,000-cycle windows: bars are the mean of two seeds, dots the seeds.')
body += table(['Load', 'Seed', 'Mean B', 'C', 'D', 'p99 B', 'C', 'D', 'Max B', 'C', 'D', 'Worst flow B', 'C', 'D'], r9,
              'Latency statistics (cycles), 8×8 hotspot. Measured turn gaps: C 1,651 / 21,708, D 3,660 / 21,708 cycles (local / global)')
section('E9', 'Do the guarantees hold in practice?',
        'Under a hotspot and long windows, are the turn bounds kept, and what happens to the tail?',
        f'Designs B–D, 8×8 hotspot (20 % of packets to one node) at 0.5 and 0.9 of its knee, 200,000-cycle windows, two seeds ({counts["E9"]} points).',
        body,
        ['The longest measured gap between two turns of a pair equals the analytic bound in every run (local 1,651 for C, 3,660 for D at '
         'k<sub>L</sub> ≈ 1.4; global 21,708 for both).',
         'At 0.9 of the knee D lowers the 99th-percentile latency by 12–17 % (131/118 against 149/143 cycles) and the worst flow\'s mean '
         'latency by 37–40 % (144/112 against 240/179) relative to B; Jain\'s fairness index is at least 0.9994 for all.'],
        '<code>results/E9/E9.csv</code>; R-1205-09', counts['E9'])

# ------------------------------------------------------------------ E10
e10 = load('E10')
r10 = []
for V in ('1', '4'):
    for k in (0.5, 0.9):
        for d in 'BD':
            sel = sorted([r for r in e10 if r['design'] == d and r['V'] == V and r['k'] == k], key=lambda r: r['run_id'])
            dec = sum(int(r['decisions']) for r in sel)
            ns = sum(int(r['noshows']) for r in sel)
            r10.append([V, f'{k}', d] + [num(r['lat']) + sat_tag(r) for r in sel] +
                       [str(sum(int(r['dst_cancels']) for r in sel)), f'{ns / dec * 100:.0f}%', str(sum(int(r['lost']) for r in sel))])
body = chart('e10', 'E10, 4×4 uniform at 0.9 of the knee: latency as sinks stall more often. No packet is lost in any run.')
body += table(['VCs', 'Load', 'Design', 'Stall 0 %', '5 %', '10 %', '20 %', 'Cancels', 'No-show reservations', 'Lost'], r10,
              'Mean latency (cycles) per stall probability; reservation counters summed over the four stall levels')
section('E10', 'How robust is the reservation?',
        'If ejection sinks stall, does the reservation ever overflow a buffer or lose a packet?',
        f'Designs B and D, 4×4 uniform, sink stalls 0, 5, 10, 20 % per cycle, 1 and 4 VCs, 0.5 and 0.9 of each knee ({counts["E10"]} points).',
        body,
        ['No packet was lost and no buffer overflowed in any run, and every reservation request was granted (0 cancel tokens): '
         'bypass bursts are rare enough that the reserved space never fills, even when sinks stall 20 % of the time.',
         'Most reservations are released unused (no-show 91–99 %): a turn reserves space even when the source has nothing for that partner.',
         'Latency at 0.9 differs with the warm-up (D five epochs) as in E15; the point of E10 is the loss-freedom.'],
        '<code>results/E10/E10.csv</code>; R-1205-04, R-1205-05', counts['E10'])

# ------------------------------------------------------------------ E11
S = e11_rows()
_e11dir = os.path.dirname(E11CSV)
PW = {r['design']: r for r in rows(os.path.join(_e11dir, 'E11_power.csv'))}
PB = rows(os.path.join(_e11dir, 'E11_power_blocks.csv'))
r11 = []
for v in ('4', '2'):
    for d in 'ABCD':
        a = S[f'syn_tile_{d.lower()}_v{v}']
        b = S[f'syn_tile_{d.lower()}_v{v}_relaxed']
        base = S[f'syn_tile_b_v{v}_relaxed']
        base1 = S[f'syn_tile_b_v{v}']
        r11.append([d, v, f'{fnum(b["area_um2"]):,.0f}', f'{(fnum(b["area_um2"]) / fnum(base["area_um2"]) - 1) * 100:+.2f}%',
                    f'{fnum(b["bypass_units_um2"]):,.0f}' if fnum(b['bypass_units_um2']) else '–',
                    f'{fnum(b["ctrl_node_um2"]):,.0f}' if fnum(b['ctrl_node_um2']) else '–',
                    f'{fnum(a["area_um2"]):,.0f}', f'{(fnum(a["area_um2"]) / fnum(base1["area_um2"]) - 1) * 100:+.2f}%',
                    f'{int(a["flip_flops"]):,}', f'{fnum(a["fmax_mhz"]):.1f}',
                    f'{fnum(PW[d]["power_mw_50mhz"]):.2f}' if v == '4' else '<span class="muted">not run</span>'])
body = chart('e11', 'Tile area at the relaxed 40 ns constraint, split into router, bypass units, controller and the rest. Hover for values.')
body += table(['Design', 'VCs', 'Area at 40 ns (µm²)', 'vs B', 'Bypass units at 40 ns (µm²)', 'Controller at 40 ns (µm²)',
               'Area at 1 ns (µm²)', 'vs B', 'Flip-flops', 'f<sub>max</sub> (MHz)', 'Power at 50 MHz (mW)'], r11,
              'Genus 21.14, gpdk045 slow corner (1.0 V), hierarchy kept. f<sub>max</sub> from the slack of the 1 ns run. 1 ns rows: '
              'R-1204-04, the simulated RTL with D64 (<code>e11_runs_fixed.tgz</code>); the pre-D64 rows are kept in '
              '<code>E11_1ns_before_D64.csv</code>. '
              'Power from the 16 ns run with recorded switching activity (next table), 4 VCs only.')
pw_rows = []
for d in 'ABCD':
    r = PW[d]
    pw_rows.append([d, f'{fnum(r["area_um2"]):,.0f}', f'{int(r["flip_flops"]):,}',
                    f'{fnum(r["wns_ps"]):+,.0f}', f'<code>{r["worst_path_start"]}</code>', f'{int(r["saif_cycles"]):,}',
                    f'{fnum(r["flops_annotated_pct"]):.1f}\u00a0%', f'{fnum(r["leakage_uw"]):.1f}',
                    f'{fnum(r["internal_mw_100mhz"]) + fnum(r["switching_mw_100mhz"]):.3f}', f'{fnum(r["register_share_pct"]):.1f}\u00a0%',
                    f'{fnum(r["dynamic_pj_per_cycle"]):.1f}', f'<b>{fnum(r["power_mw_50mhz"]):.2f}</b>', f'{fnum(r["power_mw_62p5mhz"]):.2f}',
                    '–' if d == 'B' else f'{fnum(r["power_vs_b_pct"]):+.1f}\u00a0%'])
body += table(['Design', 'Area at 16 ns (µm²)', 'Flip-flops', 'WNS at 16 ns (ps)', 'Worst path starts at', 'SAIF cycles',
               'Flop outputs annotated', 'Leakage (µW)', 'Dynamic at 100 MHz activity (mW)', 'Registers',
               'Energy per cycle (pJ)', 'Power at 50 MHz (mW)', 'Power at 62.5 MHz (mW)', 'vs B'], pw_rows,
              'Power with recorded switching activity: Genus 21.14, 4 VCs, 16 ns target, medium effort; SAIF of tile (3,3), 8×8 mesh, '
              'uniform traffic at half the knee (0.0666 packets/node/cycle), seed 1, xsim at 100 MHz, whole run. '
              'Energy per cycle = dynamic power at 100 MHz / 100 MHz; P(f) = leakage + energy × f.')
blk_names = ['router without bypass units', 'bypass units', 'NI ejection buffer', 'NI injection', 'NI other', 'timetable',
             'controller (demand counters, node)', 'rest of the tile', 'total']
BV = {(r['block'], r['design']): fnum(r['mw_at_100mhz']) for r in PB}
pb_rows = []
for b in blk_names:
    vals = [BV[(b, d)] * 1000 for d in 'ABCD']
    cells = [(f'<b>{x:,.1f}</b>' if b == 'total' else (f'{x:,.1f}' if x else '–')) for x in vals]
    pb_rows.append([b] + cells + [f'{vals[3] - vals[1]:+,.1f}', f'{vals[1] - vals[0]:+,.1f}'])
body += table(['Block (µW at the 100 MHz activity)', 'A', 'B', 'C', 'D', 'D − B', 'B − A'], pb_rows,
              'Where the power goes: Genus report_power by hierarchy, 16 ns netlists. Divide by 100 for pJ per cycle.')
body += ('<div class="note"><b>Timing of the 16 ns netlists.</b> B, C and D miss 16 ns by 3.2 ns. Their ten worst paths all start at '
         'the tile-coordinate input <code>cur_y_i</code>: <code>constraints.sdc</code> gives every input a 30 % input delay (4.8 ns), while in '
         'a mesh the coordinates are constants. The data path is 14.2 ns: coordinates → partner logic (<code>u_g2r</code>) → bypass source → '
         'switch allocator → output-unit credit counters. Every register-to-register path has at least −3.23 ns of slack at 16 ns, so all of '
         'them meet 20 ns; power is quoted at 50 MHz, with 62.5 MHz (the 16 ns target) for reference. A meets 16 ns (+6.0 ns). '
         'Constraining the coordinates as constants (<code>set_case_analysis</code> or a false path) is a Phase 3 item.</div>')
section('E11', 'What does it cost in hardware?',
        'How much area, timing and power does the adaptive controller add to a BuffeRS tile?',
        'Each tile (router, NI, bypass units, timetable, and for D the controller) synthesised alone with Genus on gpdk045, 2 and 4 VCs, '
        'at a 1 ns target (timing-driven) and at a relaxed 40 ns (area-driven); for power, a 16 ns run of the 4-VC tiles with switching '
        'activity recorded in xsim (SAIF of tile (3,3), 8×8 uniform traffic at half the knee).',
        body,
        ['D adds 1.3 % area to a 4-VC BuffeRS tile at 40 ns (223,130 against 220,233 µm²) and 2.5 % at 1 ns (239,136 against '
         '233,321 µm²); the controller node is 1,918 µm² at 40 ns (0.9 % of the tile) and the extra slot tables enlarge the bypass units '
         'by 8 %. With 2 VCs the increase is 1.8 % at 40 ns.',
         'D adds 1.7 % power: 2.13 against 2.09 mW at 50 MHz, or 42.5 against 41.8 pJ per cycle (C: +0.4 %). Of the 73 µW difference at the '
         '100 MHz activity, the demand counters and controller node take 41 µW (57 %) and the two-level timetable 20 µW (28 %).',
         'A draws 19 % less than B (1.69 mW); 62 % of B\'s extra power is the 48-flit ejection buffer, 13 % the bypass units.',
         'Registers take 93–96 % of the power (no clock gating); the library\'s leakage is 3–4 µW per tile. 93 % of the flip-flop outputs '
         'were annotated from the SAIF.',
         'D reaches 65.0 MHz against 65.8 MHz for B with 4 VCs (−1.2 %; C 64.8 MHz). B–D share one critical path, timetable slot '
         'counter → slot table → partner logic → bypass source → output-unit credit counters (data path 15.0–15.3 ns), which A does not '
         'have (346 MHz); it is cycle-predictable and could '
         'be pipelined without changing behaviour.'],
        '<code>results/E11/E11_summary.csv</code>, <code>E11_blocks.csv</code>, <code>E11_power.csv</code>, <code>E11_power_blocks.csv</code> '
        '(from <code>e11_runs_fixed.tgz</code>, <code>e11_runs_relaxed.tgz</code> and <code>e11_power_p16.tgz</code>; '
        'provenance in <code>results/E11/README.md</code>), <code>results/E11/p16_reports/</code>, '
        '<code>results/summary/e11_power.py</code>; <code>syn/genus/run_power_1212.sh</code>, <code>syn/saif/*_tile33.saif</code>', 21)

# ------------------------------------------------------------------ E12 / E12b
a12 = load('E12') + load('E12b')
r12 = []
for g, lab in [('uniform', 'Uniform'), ('region0.25', 'Region-local 0.25'), ('region0.50', 'Region-local 0.5'),
               ('region0.75', 'Region-local 0.75'), ('region0.90', 'Region-local 0.9')]:
    for k in (0.9, 1.0, 1.05, 1.1):
        for s in (1, 2, 3):
            sel = {r['design']: r for r in a12 if r['k'] == k and r['s'] == s and
                   ((g == 'uniform' and '_uniform_' in r['run_id']) or (g != 'uniform' and f'_{g}_' in r['run_id']))}
            if len(sel) < 3:
                continue
            row = [lab, f'{k}', str(s)]
            for d in 'BCD':
                r = sel[d]
                row.append(f'{r["acc"]:.3f}' + sat_tag(r))
            row.append(num(sel['D']['km'], 2))
            r12.append(row)
body = chart('stab', 'E12/E12b, 8×8 at 1.0 of the knee, every design warmed up 163,840 cycles: accepted / offered (bars: mean of the seeds; dots: seeds).')
body += table(['Traffic', 'Load', 'Seed', 'B', 'C', 'D', 'D: mean k<sub>L</sub>'], r12,
              'Accepted / offered with equal warm-ups, DRAIN 20,000 cycles (JAM = did not empty within it)')
section('E12', 'Is the mesh stable in long runs at high load? (E12, E12b)',
        'Past the knee, does a design keep accepting traffic, or collapse?',
        f'Designs B–D, 8×8, uniform and region-local 0.25–0.9 at 0.9, 1.0, 1.05 and 1.1 of each knee, one to three seeds; every design warms '
        f'up 163,840 cycles (D67), TRACE every 4,096 cycles, DRAIN 20,000 ({counts["E12"]} + {counts["E12b"]} points).',
        body,
        ['At 0.9 of the knee every design accepts everything with the same latency.',
         'At the knee with region-local 0.75 traffic the frames help: C and D accept 94–95 % of the offered load on average over three '
         'seeds, B 36 %. A cycle of waiting packets breaks only when its pair gets a bypass turn, and local pairs get one 5–6× more often.',
         'Under uniform traffic all three collapse (12–20 % accepted); with region-local 0.5 C does best on average (54 % against 22–26 %), '
         'because D chooses k<sub>L</sub> ≈ 2 there.'],
        '<code>results/E12/</code>, <code>results/E12b/</code> (with <code>trace/</code>); R-1210-xx', counts['E12'] + counts['E12b'])

# ------------------------------------------------------------------ E13
e13 = load('E13')
r13 = []
for n in (4, 8, 16):
    for k in (1.1, 1.2, 1.4):
        row = [f'{n}×{n}', f'{k}']
        for d in 'BC':
            sel = sorted([r for r in e13 if r['N'] == n and r['k'] == k and r['design'] == d], key=lambda r: r['s'])
            row.append(' / '.join(f'{r["acc"]:.2f}' + ('*' if r['sat'] == '2' else '') for r in sel))
        r13.append(row)
body = table(['Mesh', 'Load', 'B: accepted/offered, seeds 1/2/3', 'C: seeds 1/2/3'], r13,
             'Region-local 0.5, 2,000-cycle warm-up for both (* = JAM: did not empty within 200,000 cycles)')
section('E13', 'Stability past the knee on all mesh sizes (short runs)',
        'Does the frames\' advantage past the knee grow with mesh size?',
        f'Designs B and C, region-local 0.5 at 1.1, 1.2 and 1.4 of the knee, seeds 1–3, 4×4, 8×8, 16×16, 2,000-cycle warm-up ({counts["E13"]} points; '
        '4×4 and 8×8 B/C rows partly from Verilator, identical to xsim, S06).',
        body,
        ['4×4: B and C saturate alike. 8×8: C accepts 1.25–2.2× more than B on average. 16×16 at 1.2: B jammed in 3 of 3 seeds, C in 1 of 3.',
         'E16 repeats the 16×16 1.2 point with design D\'s 163,840-cycle warm-up: then C jams in 3 of 3 seeds too. The 16×16 difference was '
         'a short-run effect.'],
        '<code>results/E13/E13.csv</code> (part9: Verilator rows); R-1210-01', counts['E13'])

# ------------------------------------------------------------------ E14
e14 = load('E14')
r14 = []
for r in sorted(e14, key=lambda r: (r['pattern'], r['k'], r['design'])):
    r14.append([PAT_NAME[r['pattern']], f'{r["k"]:.2f}', r['design'], lat_cell(r) + sat_tag(r), num(r['p99'], 0) if r['sat'] != '2' else '–',
                f'{r["acc"]:.3f}', f'{r["byp"] * 100:.3f}%', num(r['km'], 2) if r['km'] else '–', esc(r['kL_trace'][:24]) if r['kL_trace'] != '-' else '–'])
body = table(['Pattern', 'Load', 'Design', 'Mean latency', 'p99', 'Accepted/offered', 'Bypassed', 'Mean k<sub>L</sub>', 'Plan of every epoch'], r14,
             'E14, 16×16, every point warmed up 163,840 cycles; design D with epoch 32,768')
d0 = [r for r in load('E2_16x16') if r['run_id'] == 'E2_16x16_D_uniform_k0.20'][0]
d1 = [r for r in e14 if r['run_id'] == 'E14_16x16_D_uniform_k0.20'][0]
section('E14', '16×16: the rest of the D curve, with equal warm-ups',
        'How does D behave on 16×16 up to 0.95 of the knee, compared with B and C under the same warm-up?',
        f'Design D at 0.2–0.95 of the knee (epoch 32,768: five epochs = 163,840 cycles instead of 1.31 M), and B and C with the same warm-up at '
        f'transpose 0.8 and at 0.95 of each knee; TRACE every 4,096 cycles ({counts["E14"]} points).',
        body,
        [f'Epoch check: D at uniform 0.2 gives {d1["lat"]:.1f} cycles with epoch 32,768 against {d0["lat"]:.1f} with 262,144, with the same '
         'plan sequence 14, 7, 4, 2, 1, 1.',
         'With equal warm-ups the three designs agree: transpose 0.8 B 280, C 284, D 293 cycles (B was 113 with a 2,000-cycle warm-up); '
         'region 0.95 38.3 cycles for all.',
         'Near the estimated knee all three fail alike: uniform 0.95 jams (0.3–0.7 % accepted) and transpose 0.95 saturates (≈ 90 % accepted). '
         'The 16×16 knee estimates (half of 8×8\'s) are too high for these two patterns.',
         'D settles at k<sub>L</sub> = 1 in every 16×16 run.'],
        '<code>results/E14/E14.csv</code>, <code>results/E14/trace/</code>; R-1214-01', counts['E14'])

# ------------------------------------------------------------------ E15
e15 = load('E15')
r15 = []
for k in (0.9, 1.0, 1.1, 1.2):
    row = [f'{k}']
    for d in 'ABCD':
        sel = [r for r in e15 if r['design'] == d and r['k'] == k]
        row.append(f'{mean([r["lat"] for r in sel]):,.1f}')
    for d in 'ABCD':
        sel = [r for r in e15 if r['design'] == d and r['k'] == k]
        row.append(f'{mean([r["acc"] for r in sel]):.3f}')
    for d in 'ABCD':
        row.append(str(sum(1 for r in e15 if r['design'] == d and r['k'] == k and r['sat'] != '0')) + '/12')
    r15.append(row)
r15b = []
for p in PATS6:
    row = [PAT_NAME[p]]
    for d in 'BCD':
        row.append(f'{mean([r["lat"] for r in e15 if r["design"] == d and r["pattern"] == p and r["k"] == 0.9]):.1f}')
    b = mean([r["lat"] for r in e15 if r["design"] == 'B' and r["pattern"] == p and r["k"] == 0.9])
    dd = mean([r["lat"] for r in e15 if r["design"] == 'D' and r["pattern"] == p and r["k"] == 0.9])
    row.append(f'{dd / b:.3f}')
    r15b.append(row)
body = chart('warm', 'Latency near the knee with and without equal warm-ups: B with its usual 2,000-cycle warm-up (hatched), B with design D\'s '
             'warm-up, and D. 4×4 and 8×8 at 0.9 of the knee, 16×16 transpose at 0.8.')
body += table(['Load', 'Mean latency A', 'B', 'C', 'D', 'Accepted A', 'B', 'C', 'D', 'Saturated A', 'B', 'C', 'D'], r15,
              'E15, 4×4, every design warmed up 10,240 cycles: means over six patterns × two seeds')
body += table(['Pattern', 'B', 'C', 'D', 'D/B'], r15b, 'E15 at 0.9 of the knee, mean of two seeds (cycles)')
section('E15', '4×4 near and past the knee with equal warm-ups',
        'Is D\'s higher near-knee latency in E1 a design effect or a warm-up effect?',
        f'Designs A–D, E1_4x4\'s points from 0.9 to 1.2 of the knee, six patterns, seeds 1 and 2, every design warmed up 10,240 cycles '
        f'(D\'s five epochs) ({counts["E15"]} points).',
        body,
        ['With equal warm-ups D is within ±5 % of B at 0.9 of the knee on every pattern (two-seed means; single seeds vary by up to 30 % '
         'that close to the knee), and B, C, D saturate alike from 1.0.',
         'D\'s 48 rows are identical to E1_4x4\'s, so the 8 Dec testbench change did not alter results and E1 rows mix safely with new ones.',
         'Latency curves therefore end at 0.8 of the knee, and from 0.9 designs are compared with equal warm-ups (D67).'],
        '<code>results/E15/E15.csv</code>; R-1212 (sweep logs)', counts['E15'])

# ------------------------------------------------------------------ E16
e16 = load('E16')
r16 = [[r['design'], str(r['s']), f'{r["acc"]:.4f}', r['cycles'], esc(r['kL_trace'][:30])] for r in sorted(e16, key=lambda r: (r['design'], r['s']))]
body = table(['Design', 'Seed', 'Accepted/offered', 'Cycles', 'Plan of every epoch'], r16, 'E16, 16×16 region-local 0.5 at 1.2 of the knee, 163,840-cycle warm-up')
section('E16', '16×16 past the knee with equal warm-ups',
        'Does the frames\' 16×16 advantage of E13 survive a long warm-up, and does D share it?',
        f'Designs C and D, 16×16 region-local 0.5 at 1.2 of the knee, seeds 1–3, both warmed up 163,840 cycles, TRACE every 4,096 cycles '
        f'({counts["E16"]} points). B is not repeated: it jammed in 3 of 3 seeds with the short warm-up.',
        body,
        ['C and D jam in all three seeds (0.4–1.6 % accepted). With D\'s plan at k<sub>L</sub> = 1 the global round is about 159,000 cycles, '
         'longer than BuffeRS\'s 147,832, so a cycle of waiting global packets is not broken within the 200,000-cycle drain.',
         'Past the knee on 16×16, deadlock recovery through bypass turns is too slow for every timetable tested: a limit of the BuffeRS '
         'approach at this size.'],
        '<code>results/E16/E16.csv</code>, <code>results/E16/trace/</code>', counts['E16'])

# ------------------------------------------------------------------ E17
e17 = load('E17')
r17 = []
for p in ['transpose', 'shuffle', 'bitrot', 'bitcomp', 'hotspot']:
    for k in (0.9, 1.0, 1.1):
        row = [PAT_NAME[p], f'{k}']
        sel = {r['design']: r for r in e17 if r['pattern'] == p and r['k'] == k}
        for d in 'BCD':
            row.append(num(sel[d]['lat']))
        for d in 'BCD':
            row.append(f'{sel[d]["acc"]:.3f}' + sat_tag(sel[d]))
        e1 = [r for r in load('E1_8x8') if r['design'] == 'B' and r['pattern'] == p and r['k'] == k]
        row.append(num(e1[0]['lat']) if e1 else '–')
        r17.append(row)
section('E17', '8×8 near and past the knee with equal warm-ups',
        'Do E12\'s equal-warm-up results hold for the other five patterns?',
        f'Designs B–D, 8×8, transpose, shuffle, bit rotation, bit complement and hotspot at 0.9, 1.0 and 1.1 of the knee, seed 1, E12\'s '
        f'settings (163,840-cycle warm-up for every design, DRAIN 20,000, TRACE) ({counts["E17"]} points).',
        table(['Pattern', 'Load', 'Latency B', 'C', 'D', 'Accepted B', 'C', 'D', 'E1: B with 2,000-cycle warm-up'], r17,
              'Latency of the measured packets (cycles) and accepted/offered; a JAM row\'s latency covers only packets delivered before the stop'),
        ['At 0.9 of the knee all designs accept everything and D is within −11 % … +2 % of B (transpose 261 against 291, shuffle 236 against 235). '
         'E1\'s "D 4× B" at 0.9 (260 against 61 cycles) was B\'s short warm-up.',
         'At 1.0–1.1 most points do not empty within 20,000 drain cycles for any design; accepted/offered stays '
         'within ±2 % between designs except bit complement at 1.0 (B 0.84, C 0.92, D 0.95).'],
        '<code>results/E17/E17.csv</code>, <code>results/E17/trace/</code>', counts['E17'])

# ------------------------------------------------------------------ S06
s06 = load('S06')
sv = {r['run_id']: r for r in rows(f'{R}/precheck/S06_verilator.csv')}
same = sum(1 for r in rows(f'{R}/S06/S06.csv') if all(r[c] == sv[r['run_id']][c] for c in r))
section('S06', 'Do the two simulators agree?',
        'Do Vivado xsim and Verilator produce the same rows for the same seed?',
        f'Designs A–D, 4×4 uniform and transpose at 0.3 and 0.7 of the knee, seed 1 ({counts["S06"]} points), compared column by column with '
        '<code>sim/compare_csv.tcl</code>.',
        '',
        [f'{same} of {counts["S06"]} rows are identical in all 46 columns, so Verilator rows (the part9 files of E12, E13 and others) can stand in '
         'for xsim rows.'],
        '<code>results/S06/S06.csv</code>, <code>results/precheck/S06_verilator.csv</code>', counts['S06'])

# ------------------------------------------------------------------ assemble
order = ['e0', 'e1', 'e2', 'e3', 'e4', 'e5', 'e6', 'e7', 'e8', 'e9', 'e10', 'e11', 'e12', 'e13', 'e14', 'e15', 'e16', 'e17', 's06']
sec_by_id = {re.search(r'<section id="([^"]+)"', s).group(1): s for s in sections}
idx_by_id = {re.search(r'#([^"]+)"', r[0]).group(1): r for r in index_rows}
SEC = ''.join(sec_by_id[i] for i in order)
IDX = table(['ID', 'Question', 'Points', 'Status', 'Main answer'], [idx_by_id[i] for i in order], None, 'index')
nav = ''.join(f'<a href="#{i}">{i.upper()}</a>' for i in order)

design_rows = [['A', 'XY routing, 4 VCs, no bypass', '25-flit ejection FIFO', '–'],
               ['B', 'BuffeRS [1]: chip-wide diagonal-group timetable, lookahead bypass, destination buffer reservation; minimal adaptive routing',
                '48-flit ejection buffer (4 × 5 VC flits + 28 reserved)', 'round R ≈ 2n⁴ cycles'],
               ['C', 'B with two-level frames: k<sub>L</sub> local slots (concurrent per-region timetables) then one global slot per frame; '
                'k<sub>L</sub> fixed at round(L<sub>glob</sub>/L<sub>loc</sub>)', 'as B', 'k<sub>L</sub> = 3 / 4 / 14 on 4×4 / 8×8 / 16×16'],
               ['D', 'C with the demand-adaptive controller: per-tile occupancy sums C<sub>L</sub>, C<sub>G</sub> every 16 cycles, '
                'k* = round(α·C<sub>L</sub>/C<sub>G</sub>) per epoch, clamp 1–15, damped step, plan applied at a frame start', 'as B',
                'epoch 2,048 / 32,768 / 262,144 (16×16 runs: 32,768)']]
proto_rows = [['Traffic', 'Bernoulli injection; one third of packets 5 flits (mean 2.33 flits); patterns uniform, transpose, bit rotation, shuffle, bit complement, hotspot (20 % to one node), region-local, phase'],
              ['Knee', 'the offered load at which design B accepts less than 95 % of it (D61); loads are fractions of each configuration\'s knee'],
              ['Run', 'warm-up (2,000 cycles; design D five epochs; equal-warm-up sweeps: D\'s value for all) → 10,000-cycle window → drain ≤ 200,000 cycles'],
              ['sat / JAM', 'sat 1: accepted below 95 % of offered; sat 2 (JAM): the network did not empty within the drain'],
              ['Clock', 'testbench 100 MHz; latency in cycles; tail ejection minus creation, source queueing included'],
              ['Checks', 'every packet checked end to end as in tests N01–N08, in every run: 0 check errors in every recorded row (36 first attempts of E12/E12b past-knee points stopped at the drain check before the JAM option existed, D68, and were re-run)']]

head_find = [
    'Our BuffeRS reproduces [1]: zero-load latency within 7 % (13.0 / 14.9 / 13.0 against 14 / 15 / 14 cycles) and the same saturation '
    'with 4 VCs (E0).',
    'Two-level frames bound the wait of a local router pair by its region: 1,651 cycles on 8×8 and 1,877 on 16×16 against BuffeRS rounds of '
    '10,332 and 147,832 (6.3× and 79×); measured maxima equal the formulas (E2, E9).',
    'The controller follows demand: k<sub>L</sub> rises from 1.76 to 8.9 as the local share grows from 0 to 0.9, and tracks phase changes in '
    '2–3 epochs (E5, E6).',
    'Below the knee D\'s mean latency equals B\'s: within ±2.5 % up to 0.8 of the knee on 4×4 and 8×8, six patterns; within ±5 % at 0.9 with '
    'equal warm-ups (E1, E15, E17). Earlier near-knee gaps were a warm-up artifact.',
    'Under a hotspot at 0.9 of the knee D cuts the 99th-percentile latency by 12–17 % and the worst flow\'s latency by 37–40 % (E9).',
    'At the knee with local-heavy traffic (8×8, region-local 0.75, three seeds) C and D accept 94–95 % of the load against 36 % for B (E12).',
    'On 16×16 every design jams at 0.95 of the estimated uniform knee and past the knee with region traffic, once runs are long (E14, E16).',
    'D costs +1.3 % tile area (+2.5 % at the 1 ns target) and +1.7 % power with recorded switching activity, at an f<sub>max</sub> '
    '1.2 % below BuffeRS\'s (65.0 against 65.8 MHz; 4 VCs, E11).']

CSS = '''
:root{--bg:#f9f9f9;--surface:#ffffff;--ink:#191919;--ink2:#5f5f5f;--grid:#e7e7e7;--axis:#c2c2c2;--line:#e2e2e2;--accent:#1b64be;
--sD:#257de0;--sB:#f47230;--sC:#00b894;--sA:#f2a600;--ok:#006c10;--okbg:#e6f4e8;--warnbg:#fff4dc;--warn:#8a5a00;--badbg:#fde8e8;--bad:#a3191a;color-scheme:light}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#0b0b0b;--surface:#191919;--ink:#efefef;--ink2:#a0a0a0;--grid:#303030;--axis:#474747;--line:#2c2c2c;--accent:#6aabf1;
--sD:#338ced;--sB:#e76624;--sC:#00a888;--sA:#d28e05;--ok:#53c556;--okbg:#10301a;--warnbg:#3a2c08;--warn:#f2c14e;--badbg:#3b1414;--bad:#f08a8a;color-scheme:dark}}
:root[data-theme="dark"]{--bg:#0b0b0b;--surface:#191919;--ink:#efefef;--ink2:#a0a0a0;--grid:#303030;--axis:#474747;--line:#2c2c2c;--accent:#6aabf1;
--sD:#338ced;--sB:#e76624;--sC:#00a888;--sA:#d28e05;--ok:#53c556;--okbg:#10301a;--warnbg:#3a2c08;--warn:#f2c14e;--badbg:#3b1414;--bad:#f08a8a;color-scheme:dark}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding-block:28px 60px;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
header h1{font-size:1.7rem;line-height:1.25;margin:0 0 6px;text-wrap:balance}
header .sub{color:var(--ink2);margin:0 0 14px}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 0}
.chip{background:var(--surface);border:1px solid var(--line);border-radius:999px;padding:3px 12px;font-size:.85rem}
nav.toc{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line);display:flex;flex-wrap:wrap;gap:4px;padding:8px 0;margin:18px 0}
nav.toc a{font-size:.8rem;text-decoration:none;color:var(--ink);background:var(--surface);border:1px solid var(--line);border-radius:6px;padding:2px 8px}
nav.toc a:hover{border-color:var(--accent)}
section,.card{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:20px 22px;margin:18px 0}
h2{font-size:1.25rem;margin:0 0 6px;text-wrap:balance}
.eid{display:inline-block;min-width:3.2em;color:var(--accent);font-variant-numeric:tabular-nums}
.q{margin:0 0 10px;color:var(--ink2);font-style:italic}
.setup{margin:8px 0 12px;max-width:80ch}
.find{border-left:3px solid var(--accent);padding:4px 0 4px 14px;margin:14px 0 6px}
.find ul{margin:6px 0 0;padding-left:20px}.find li{margin:3px 0;max-width:95ch}
.files{color:var(--ink2);font-size:.85rem;margin:10px 0 0}
code{font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:.86em}
.tw{overflow-x:auto;margin:12px 0}
table{border-collapse:collapse;font-size:.86rem;font-variant-numeric:tabular-nums;min-width:60%}
caption{caption-side:top;text-align:left;color:var(--ink2);font-size:.84rem;padding:0 0 6px}
th,td{border-bottom:1px solid var(--line);padding:5px 10px;text-align:right;vertical-align:top}
th{font-weight:600;background:var(--bg);position:sticky;top:0}
td:first-child,th:first-child{text-align:left}
table.index td:nth-child(2),table.index td:nth-child(5){text-align:left}
table.left td,table.left th{text-align:left}
table.index th:nth-child(2),table.index th:nth-child(5){text-align:left}
.chart{margin:14px 0 6px}.svgwrap{max-width:1000px}.svgwrap svg{height:auto;max-width:100%;display:block}
figcaption{color:var(--ink2);font-size:.84rem;margin-top:4px;max-width:95ch}
.tag{display:inline-block;font-size:.72rem;border-radius:4px;padding:0 5px;margin-left:3px;font-weight:600}
.tag.ok{background:var(--okbg);color:var(--ok)}.tag.t1{background:var(--warnbg);color:var(--warn)}.tag.t2{background:var(--badbg);color:var(--bad)}
.muted{color:var(--ink2)}
.note{background:var(--warnbg);border-radius:8px;padding:10px 14px;margin:12px 0;font-size:.92rem}
ol.head li{margin:6px 0;max-width:100ch}
.leg{display:flex;flex-wrap:wrap;gap:14px;margin:8px 0}.sw{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:6px;vertical-align:-1px}
footer{color:var(--ink2);font-size:.84rem;margin-top:30px}
'''

today = datetime.date(2026, 12, 14).strftime('%d %b %Y')
page = f'''<title>BuffeRS Bypass Results</title>
<meta name="description" content="Results of experiments E0-E17 of the demand-adaptive buffer reservation scheduler project">
<style>{CSS}</style>
<div class="wrap">
<header>
  <h1>Demand-adaptive buffer reservation scheduler for router bypassing: results E0–E17</h1>
  <p class="sub">MVE433P minor project, RV College of Engineering · Karthik Bhat Y (1RV25LVS13), Ritika Kumari (1RV25LVS23) · guide Dr Sowmya K B · {today}</p>
  <div class="chips"><span class="chip"><b>{TOTAL:,}</b> simulation points, 0 check errors</span>
  <span class="chip">20 experiments, all runs done</span><span class="chip">Vivado xsim 2024.2 · Verilator 5.020 · Genus 21.14 (gpdk045)</span>
  <span class="chip">E11 power with recorded activity: done (14 Dec)</span></div>
  <div class="leg"><span><span class="sw" style="background:var(--sA)"></span>{NAME['A']}</span><span><span class="sw" style="background:var(--sB)"></span>{NAME['B']}</span>
  <span><span class="sw" style="background:var(--sC)"></span>{NAME['C']}</span><span><span class="sw" style="background:var(--sD)"></span>{NAME['D']}</span></div>
</header>
<nav class="toc"><a href="#glance">Findings</a><a href="#method">Method</a><a href="#index">Index</a>{nav}</nav>
<div class="card" id="glance"><h2>Findings at a glance</h2><ol class="head">{''.join(f"<li>{x}</li>" for x in head_find)}</ol></div>
<div class="card" id="method"><h2>Designs and method</h2>
{table(['Design', 'What it is', 'Ejection buffer', 'Schedule'], design_rows, 'Four designs share one router (4 VCs, 5 flits per VC) and one NI', 'left')}
{table(['Item', 'Convention'], proto_rows, 'Run protocol of every PERF point', 'left')}
<p>Timetable (B–D): group g = (x − y) mod n; N<sub>slot</sub> = n(n+1)/2 slots per round, one per pair of groups; H<sub>max</sub> = 2(n−1);
set-up S = H<sub>max</sub>+1; subslot T = 2H<sub>max</sub>+B<sub>max</sub>−4; L<sub>slot</sub> = S + n·T (79 / 287 / 1,087 cycles); reservation:
reserve iff fill + res + B<sub>max</sub> ≤ SPACE (= 2B<sub>max</sub>+τ+1 = 28 flits), else a cancel token. Two-level frame:
F = k<sub>L</sub>·L<sub>loc</sub> + L<sub>glob</sub>; worst local gap N<sub>slot</sub>(r)·L<sub>loc</sub> + ⌈N<sub>slot</sub>(r)/k<sub>L</sub>⌉·L<sub>glob</sub>;
global round R<sub>G</sub> = N<sub>slot</sub>(n)·F.</p>
<p><b>Why equal warm-ups (D67).</b> Near the knee the queues keep growing inside the 10,000-cycle window, so a point that has run longer shows a
higher latency. Design D must warm up five epochs for its plan to settle; giving the other designs 2,000 cycles made D look 2–5× slower
at 0.9 of the knee. Latency curves therefore stop at 0.8 of the knee, and every comparison from 0.9 up gives all designs D's warm-up (E12, E14–E17).</p>
</div>
<div class="card" id="index"><h2>Experiment index</h2>{IDX}</div>
{SEC}
<footer>Generated from the CSVs in <code>results/</code> by <code>results/summary/build_html.py</code> on {today}. Charts: hover a point or bar for
its value; every chart has its numbers in the table below it. Rates are in packets/node/cycle and latency in cycles unless stated.</footer>
</div>'''
open(HTML_OUT, 'w').write('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
                                                '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
                                                + page.replace('<style>', '<style>', 1).replace('</style>\n<div class="wrap">', '</style>\n</head>\n<body>\n<div class="wrap">', 1)
                                                + '\n</body>\n</html>\n')
print('written', len(page), 'chars; total points', TOTAL)
