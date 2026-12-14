"""FSM diagrams with Graphviz: black on white, serif font, HTML labels for subscripts."""
import subprocess
OUT = "/mnt/user-data/outputs/fig_p2"
HEAD = '''digraph G {
  graph [rankdir=LR, bgcolor=white, pad=0.15, nodesep=0.6, ranksep=0.75, fontname="Liberation Serif"];
  node  [shape=ellipse, style=solid, color=black, fontcolor=black, fontname="Liberation Serif", fontsize=14, penwidth=1.3, margin="0.12,0.06"];
  edge  [color=black, fontcolor=black, fontname="Liberation Serif", fontsize=12, arrowsize=0.8, penwidth=1.0];
  start [shape=point, width=0.12, label=""];
'''
S = lambda t: f"<SUB>{t}</SUB>"
BM = "<I>B</I>" + S("max")

FSMS = {
"fig05_fsm_input_vc": HEAD + '''
  IDLE; ROUTED; ACTIVE; BYPASS [style=dashed];
  start -> IDLE;
  IDLE -> ROUTED [label=<head written<BR/>(BW+RC: output port)>];
  ROUTED -> ACTIVE [label=<head wins VC + switch<BR/>(VA+SA)>];
  ROUTED -> IDLE [label=<1-flit packet leaves>];
  ROUTED -> BYPASS [label=<bypass source<BR/>takes whole packet>];
  ACTIVE -> IDLE [label=<tail leaves (ST)>];
  BYPASS -> IDLE [label=<tail popped<BR/>by bypass>];
  ACTIVE -> ACTIVE [label=<body flit wins switch>];
  ROUTED -> ROUTED [label=<wait>];
}''',
"fig06_fsm_bypass_source": HEAD + f'''
  IDLE; PICK; STREAM;
  start -> IDLE;
  IDLE:s -> IDLE:s [label=<no turn<BR/>turn + cancel token: skip<BR/>turn + nothing eligible: no-show>];
  IDLE -> PICK [label=<turn starts (cycle <I>t</I>)<BR/>no cancel token<BR/>whole packets for partner>];
  PICK -> STREAM [label=<choose packets, &Sigma;<I>L</I>{S("i")} &le; {BM}<BR/>hold VCs, launch lookahead>];
  STREAM -> STREAM [label=<flit <I>j</I> at <I>t</I>+1+<I>j</I>>];
  STREAM -> IDLE [label=<last flit sent>];
}}''',
"fig07_fsm_reservation": HEAD + f'''
  IDLE; DECIDE; RESERVED; RECEIVING;
  start -> IDLE;
  IDLE -> DECIDE [label=<decision cycle<BR/>(one subslot ahead)>];
  DECIDE -> RESERVED [label=<<I>fill</I> + <I>res</I> + {BM} &le; <I>SPACE</I><BR/>/ <I>res</I> += {BM}>];
  DECIDE -> IDLE [label=<else / send cancel token>];
  RESERVED -> RECEIVING [label=<lookahead arrives<BR/>/ <I>res</I> = burst length>];
  RESERVED -> IDLE [label=<no burst (no-show)<BR/>/ release>];
  RECEIVING -> RECEIVING [label=<flit written<BR/><I>fill</I>+1, <I>res</I>&minus;1>];
  RECEIVING -> IDLE [label=<last flit / release>];
}}''',
"fig10_fsm_phase_sequencer": HEAD + f'''
  FRAME [label=<FRAME<BR/>START>]; LSET [label=<LOCAL<BR/>SETUP>]; LSUB [label=<LOCAL<BR/>SUBSLOTS>];
  GSET [label=<GLOBAL<BR/>SETUP>]; GSUB [label=<GLOBAL<BR/>SUBSLOTS>];
  {{rank=same; LSET; GSET}}
  {{rank=same; LSUB; GSUB}}
  start -> FRAME;
  FRAME -> LSET [label=<<I>k</I>{S("L")} &gt; 0 / load plan, <I>lc</I> = 0>];
  FRAME -> GSET [label=<<I>k</I>{S("L")} = 0 (BuffeRS)>];
  LSET -> LSUB [label=<<I>S</I>{S("r")} cycles>];
  LSUB -> LSET [label=<<I>r</I> subslots of <I>T</I>{S("r")}; <I>lc</I>+1 &lt; <I>k</I>{S("L")}>];
  LSUB -> GSET [label=<<I>lc</I>+1 = <I>k</I>{S("L")}>];
  GSET -> GSUB [label=<<I>S</I> cycles>];
  GSUB -> FRAME [label=<<I>n</I> subslots of <I>T</I>>];
}}''',
# fig13 (controller) is drawn by fsm_ctrl.py
}

for name, dot in FSMS.items():
    p = f"/tmp/fig/src/{name}.dot"
    open(p, "w").write(dot)
    subprocess.run(["dot", "-Tpng", "-Gdpi=300", p, "-o", f"{OUT}/{name}.png"], check=True)
    subprocess.run(["dot", "-Tsvg", p, "-o", f"{OUT}/{name}.svg"], check=True)
    print("saved", name)
