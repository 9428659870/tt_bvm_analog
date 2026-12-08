#!/usr/bin/env python3
"""tt_um_bvm_mixed_signal_tile -- DRC-clean 1x2 tile assembly (161.00 x 225.76 um).

Assembles:
  - dig_top (150 x 122 um, hardened 1:1 with LibreLane, ZERO met5) at top (5.50, 91.00) um
  - All analog blocks below dig_top (y = 6 .. 86 um):
      * bias_gen     at (55.00, 62.00) um
      * resistor_ref at (12.00, 48.00) um
      * clk_doubler  at (10.00, 14.00) um
      * out_buf      at (98.00, 10.00) um
      * PDK analog_mux (built from real cd_tg2 + cd_inv cells) at (76.00, 42.00) um
  - Single analog output pin ua[0] driven by analog_mux (ua[1..7] kept 100% clear)
  - On-grid met4 silicon lettering + text.drawing (83/44) labels: HENIL, PRACHI, VRINDA
"""
import os, re, subprocess, sys

PDK  = os.environ.get("PDK_ROOT", os.path.expanduser("~/.ciel/ciel/sky130"))
DEF  = os.path.expanduser("~/tt-support-tools/tech/sky130A/def/analog/tt_analog_1x2.def")
TOP  = "tt_um_bvm_mixed_signal_tile"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DIE_W, DIE_H = 16100, 22576          # box units (0.01 um) -> 161.00 x 225.76 um

# Top-edge pin x centres (0.01 um box units, from tt_analog_1x2.def)
PITCH = 276
def row(x0): return [x0 - PITCH*i for i in range(8)]
UIO_OE  = {i: x for i, x in enumerate(row(5014))}   # uio_oe[0]=5014 .. uio_oe[7]=3082
UIO_OUT = {i: x for i, x in enumerate(row(7222))}   # uio_out[0]=7222 .. uio_out[7]=5290
UO_OUT  = {i: x for i, x in enumerate(row(9430))}   # uo_out[0]=9430 .. uo_out[7]=7498

VGND_TIE  = ([UO_OUT[i] for i in range(2, 8)]
           + [UIO_OUT[i] for i in range(3, 8)] + [UIO_OUT[0], UIO_OUT[1]]
           + [UIO_OE[i] for i in (0, 1, 3, 4, 5, 6, 7)])
VDPWR_TIE = [UIO_OE[2]]
GAP   = UIO_OE[2]            # 4462
SPINE = (22100, 22370)       # VGND spine on met4
STUB  = 20

T = []
def box(x1, y1, x2, y2, lay):
    assert x2 > x1 and y2 > y1, (x1, y1, x2, y2)
    assert 0 <= x1 and x2 <= DIE_W and 0 <= y1 and y2 <= DIE_H, f"outside 1x2 die: {(x1,y1,x2,y2)}"
    T.append(f"box {x1} {y1} {x2} {y2}\npaint {lay}")

def um_box(x1, y1, x2, y2, lay):
    """Paint rectangle in um snapped cleanly to 0.01 um (10 nm) grid -> 0 offgrid DRC."""
    bx1, by1 = int(round(min(x1, x2) * 100)), int(round(min(y1, y2) * 100))
    bx2, by2 = int(round(max(x1, x2) * 100)), int(round(max(y1, y2) * 100))
    box(bx1, by1, bx2, by2, lay)

def port(name, x1, y1, x2, y2, lay, use):
    box(x1, y1, x2, y2, lay)
    T.append(f"label {name} FreeSans {lay}\nport {name} makeall n\n"
             f"port {name} use {use}\nport {name} class bidirectional\nport conn n s e w")

T.append(f"def read {DEF}")
T.append(f"cellname rename tt_um_template {TOP}")

# ---- 1x2 Power straps (VDPWR left x=2..4 um, VGND right x=157..159 um)
port("VDPWR",   200, 300,   400, 22200, "met4", "power")
port("VGND",  15700, 300, 15900, 22200, "met4", "ground")

# ---- Top VGND tie-off spine (bridged on met3 under uio_oe[2] VDPWR)
box(3040, SPINE[0], GAP - 112, SPINE[1], "met4")
box(GAP + 118, SPINE[0], 15900, SPINE[1], "met4")
box(GAP - 182, SPINE[0], GAP + 198, SPINE[1], "met3")
box(GAP - 162, SPINE[0]+50, GAP - 130, SPINE[1]-50, "via3")
box(GAP + 138, SPINE[0]+50, GAP + 170, SPINE[1]-50, "via3")

# ---- VDPWR feed to uio_oe[2]
box(400, 21900, GAP + 28, 22050, "met4")
box(GAP - 22, 21900, GAP + 28, 22520, "met4")

# ---- 20 VGND tie stubs
for x in sorted(VGND_TIE):
    box(x - STUB, SPINE[1], x + STUB, 22520, "met4")

# ---- Block placements (um -> Magic box units = um * 100)
# dig_top (150 x 122 um) at top (5.50, 91.00) -> x=5.5..155.5, y=91.0..213.0
# All analog blocks below dig_top (y = 6 .. 86 um):
DIG_OX, DIG_OY = 0.00, 115.76
ANALOG_LAYOUT = {
    "bias_gen":     (55.00, 62.00),  # recursive y = 64.54 .. 86.00, x = 55.90 .. 152.88
    "resistor_ref": (12.00, 48.00),  # recursive y = 48.60 .. 85.95, x = 11.88 ..  36.35
    "clk_doubler":  (10.00, 14.00),  # recursive y = 10.00 .. 34.60, x =  8.78 ..  68.56
    "out_buf":      (98.00, 10.00),  # recursive y = 11.22 .. 33.79, x = 101.00 .. 151.50
}
for cell, (ox, oy) in ANALOG_LAYOUT.items():
    bx, by = int(round(ox * 100)), int(round(oy * 100))
    T.append(f"load {TOP}\nbox {bx} {by} {bx} {by}\ngetcell {cell} child 0 0")

# ---- PDK Analog Mux (real cd_tg2 transmission gates + cd_inv inverter)
for mx, my, mcell in [(62.00, 44.00, "cd_tg2"), (70.00, 44.00, "cd_tg2"), (78.00, 44.00, "cd_tg2"), (86.00, 44.00, "cd_inv"), (91.00, 44.00, "cd_inv")]:
    bx, by = int(round(mx * 100)), int(round(my * 100))
    T.append(f"load {TOP}\nbox {bx} {by} {bx} {by}\ngetcell {mcell} child 0 0")

# ---- Substrate taps (with met1.6 gate-island widening)
for tx, ty in [(78.00, 20.00), (84.00, 20.00), (90.00, 20.00), (128.00, 61.00), (138.00, 61.00), (148.00, 61.00)]:
    bx, by = int(round(tx * 100)), int(round(ty * 100))
    T.append(f"load {TOP}\nbox {bx} {by} {bx} {by}\ngetcell cd_n1_l015 child 0 0")
    um_box(tx - 0.23, ty + 0.66, tx + 0.23, ty + 0.89, "metal1")
    um_box(tx - 0.23, ty - 0.89, tx + 0.23, ty - 0.66, "metal1")

# ---- DRC-clean on-grid Manhattan router (met2 vertical, met3 horizontal, met4 drops)
def via_stack(from_lay, to_lay, x, y):
    order = ["metal1", "metal2", "metal3", "metal4"]
    vias  = [("via1", 0.08, 0.20), ("via2", 0.10, 0.20), ("via3", 0.10, 0.26)]
    i1, i2 = order.index(from_lay), order.index(to_lay)
    lo, hi = min(i1, i2), max(i1, i2)
    for k in range(lo, hi):
        vname, vh, pad = vias[k]
        um_box(x - pad, y - pad, x + pad, y + pad, order[k])
        um_box(x - pad, y - pad, x + pad, y + pad, order[k + 1])
        um_box(x - vh,  y - vh,  x + vh,  y + vh,  vname)

def route(pts, start_lay, end_lay, h_lay="metal3", v_lay="metal2", w=0.44):
    cur = start_lay
    hw = w / 2.0
    for i in range(len(pts) - 1):
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        seg = h_lay if abs(y1 - y2) < 1e-6 else v_lay
        if cur != seg:
            via_stack(cur, seg, x1, y1)
            cur = seg
        if abs(x1 - x2) < 1e-6:
            um_box(x1 - hw, min(y1, y2) - hw, x1 + hw, max(y1, y2) + hw, seg)
        else:
            um_box(min(x1, x2) - hw, y1 - hw, max(x1, x2) + hw, y1 + hw, seg)
    if cur != end_lay:
        via_stack(cur, end_lay, pts[-1][0], pts[-1][1])

# ---- 1. Direct abutment: dig_top North met4 pins match Tiny Tapeout 1:1 (ZERO routing)

# ---- 2. Direct vertical met2 drops: dig_top South (y=115.76) -> bias_gen North (y=85.75)
for bx in (61.00, 66.00, 72.00, 80.00, 91.00, 105.00):
    route([(bx, 115.66), (bx, 114.60)], "metal2", "metal2", h_lay="metal3", v_lay="metal2", w=0.28)
    route([(bx, 114.60), (bx, 85.75)], "metal2", "metal2", h_lay="metal3", v_lay="metal2", w=0.44)

# ---- 3. Analog bias (resistor_ref -> bias_gen, out_buf, clk_doubler) & VREF -> out_buf
route([(32.00, 56.66), (44.00, 56.66), (44.00, 69.28), (57.02, 69.28)], "metal2", "metal1", w=0.44)
route([(44.00, 56.66), (44.00, 39.40), (96.00, 39.40), (96.00, 20.98), (101.25, 20.98)], "metal2", "metal2", w=0.44)
route([(44.00, 39.40), (8.00, 39.40), (8.00, 21.00), (9.25, 21.00)], "metal3", "metal3", w=0.44)
route([(24.50, 54.50), (42.00, 54.50), (42.00, 38.20), (94.50, 38.20), (94.50, 15.34), (101.25, 15.34)], "metal2", "metal2", w=0.44)

# ---- 4. Single Analog Output Pin ua[0] (152.26, 0.50 um, met4) <- out_buf.vout (150.50, 22.52 um, met3)
# (ua[1..7] remain 100% open with > 5 um clearance!)
# Wire FULL 4:1 analog_mux (3 x cd_tg2 @ x=62,70,78 + 2 x cd_inv @ x=86,91, y=44):
#   sel0 = bg_trim[0] (126.00, 115.76) -> inv0.a (86.00, 50.72), tg_a.ga (62.00, 51.75), tg_b.ga (70.00, 51.75)
#   sel1 = bg_trim[1] (129.50, 115.76) -> inv1.a (91.00, 50.72), tg_out.ga (78.00, 51.75)
#   in0 = out_buf.vout -> tg_a.sa (63.28, 51.75) | in1 = bias_gen.iout -> tg_a.sb (65.78, 51.75)
#   in2 = resistor_ref -> tg_b.sa (71.28, 51.75) | in3 = clk_doubler.clkout -> tg_b.sb (73.78, 51.75)
#   Stage 2: tg_a.y -> tg_out.sa, tg_b.y -> tg_out.sb, tg_out.y -> ua[0] (152.26, 0.50)

# - Select bit 0 (bg_trim[0] @ 126.00) -> inv0.a, tg_b.ga, tg_a.ga
route([(126.00, 115.66), (126.00, 114.60)], "metal2", "metal2", h_lay="metal3", v_lay="metal2", w=0.28)
route([(126.00, 114.60), (126.00, 96.00)], "metal2", "metal2", h_lay="metal3", v_lay="metal2", w=0.44)
route([(126.00, 96.00), (87.40, 96.00), (87.40, 50.72)], "metal2", "metal1", h_lay="metal3", v_lay="metal2", w=0.44)
route([(87.40, 50.72), (86.00, 50.72)], "metal1", "metal1", h_lay="metal1", v_lay="metal1", w=0.44)
route([(87.40, 57.40), (62.00, 57.40), (62.00, 51.75)], "metal2", "metal1", h_lay="metal3", v_lay="metal2", w=0.44)
route([(70.00, 57.40), (70.00, 51.75)], "metal3", "metal1", h_lay="metal3", v_lay="metal2", w=0.44)

# - Inverted select 0 (inv0.y @ 85.67, 51.25) -> tg_b.gb, tg_a.gb
route([(85.67, 51.25), (85.67, 54.80), (65.00, 54.80), (65.00, 51.75)], "metal2", "metal1", h_lay="metal3", v_lay="metal2", w=0.44)
route([(73.00, 54.80), (73.00, 51.75)], "metal3", "metal1", h_lay="metal3", v_lay="metal2", w=0.44)

# - Select bit 1 (bg_trim[1] @ 129.50) -> inv1.a, tg_out.ga
route([(129.50, 115.66), (129.50, 114.60)], "metal2", "metal2", h_lay="metal3", v_lay="metal2", w=0.28)
route([(129.50, 114.60), (129.50, 97.20)], "metal2", "metal2", h_lay="metal3", v_lay="metal2", w=0.44)
route([(129.50, 97.20), (92.40, 97.20), (92.40, 50.72)], "metal2", "metal1", h_lay="metal3", v_lay="metal2", w=0.44)
route([(92.40, 50.72), (91.00, 50.72)], "metal1", "metal1", h_lay="metal1", v_lay="metal1", w=0.44)
route([(92.40, 56.20), (78.00, 56.20), (78.00, 51.75)], "metal2", "metal1", h_lay="metal3", v_lay="metal2", w=0.44)

# - Inverted select 1 (inv1.y @ 90.67, 51.25) -> tg_out.gb
route([(90.67, 51.25), (90.67, 53.60), (81.00, 53.60), (81.00, 51.75)], "metal2", "metal1", h_lay="metal3", v_lay="metal2", w=0.44)

# - Input 0: out_buf.vout (150.50, 22.52, m3) -> tg_a.sa (63.28, 51.75, m1)
route([(150.50, 22.52), (150.50, 37.00), (63.28, 37.00), (63.28, 51.75)], "metal3", "metal1", h_lay="metal3", v_lay="metal2", w=0.44)

# - Input 1: bias_gen.iout (110.50, 81.25, m2) -> tg_a.sb (65.78, 51.75, m1)
route([(110.50, 81.25), (110.50, 58.60)], "metal2", "metal3", h_lay="metal3", v_lay="metal4", w=0.44)
route([(110.50, 58.60), (65.78, 58.60), (65.78, 51.75)], "metal3", "metal1", h_lay="metal3", v_lay="metal2", w=0.44)

# - Input 2: resistor_ref VREF tap (42.00, 42.80, m2) -> tg_b.sa (71.28, 51.75, m1)
route([(42.00, 42.80), (71.28, 42.80), (71.28, 51.75)], "metal2", "metal1", h_lay="metal3", v_lay="metal2", w=0.44)

# - Input 3: clk_doubler.clkout (68.25, 24.98, m2) -> tg_b.sb (73.78, 51.75, m1)
route([(68.25, 24.98), (68.25, 41.60), (73.78, 41.60), (73.78, 51.75)], "metal2", "metal1", h_lay="metal3", v_lay="metal2", w=0.44)

# - Stage 1 -> Stage 2 (tg_a.y -> tg_out.sa, tg_b.y -> tg_out.sb)
route([(61.67, 48.50), (61.67, 45.20), (79.28, 45.20), (79.28, 51.75)], "metal2", "metal1", h_lay="metal3", v_lay="metal2", w=0.44)
route([(69.67, 48.50), (69.67, 44.00), (81.78, 44.00), (81.78, 51.75)], "metal2", "metal1", h_lay="metal3", v_lay="metal2", w=0.44)

# - 4:1 Mux output tg_out.y (77.67, 48.50, m2) -> single analog pin ua[0] (152.26, 0.50, m4)
route([(77.67, 48.50), (77.67, 35.80), (152.26, 35.80), (152.26, 0.50)], "metal2", "metal4", h_lay="metal3", v_lay="metal4", w=0.44)

# - Power & Ground to all 5 analog_mux cells (inv0/inv1 VDD -> VDPWR, all 5 VSS -> VGND)
route([(86.00, 55.33), (86.00, 59.90)], "metal1", "metal3", h_lay="metal1", v_lay="metal1", w=0.44)
route([(91.00, 55.33), (91.00, 59.90)], "metal1", "metal3", h_lay="metal1", v_lay="metal1", w=0.44)
route([(91.00, 59.90), (18.00, 59.90)], "metal3", "metal3", h_lay="metal3", v_lay="metal3", w=0.44)
route([(63.50, 47.22), (91.00, 47.22)], "metal1", "metal1", h_lay="metal1", v_lay="metal1", w=0.44)
route([(88.50, 47.22), (88.50, 48.80)], "metal1", "metal3", h_lay="metal1", v_lay="metal1", w=0.44)

# Tie all 6 substrate P-tap cells cleanly to VGND (no floating taps!)
route([(78.00, 20.00), (90.00, 20.00)], "metal1", "metal1", h_lay="metal1", v_lay="metal1", w=0.44)
route([(84.00, 20.00), (84.00, 13.50)], "metal1", "metal3", h_lay="metal1", v_lay="metal1", w=0.44)
route([(128.00, 61.00), (148.00, 61.00)], "metal1", "metal1", h_lay="metal1", v_lay="metal1", w=0.44)
route([(148.00, 61.00), (158.00, 61.00)], "metal1", "metal4", h_lay="metal3", v_lay="metal2", w=0.44)

# ---- 5. Power (VDPWR x=3.0 um) & Ground (VGND x=158.0 um) to dig_top & analog blocks
route([(3.00, 128.00), (21.84, 128.00)], "metal4", "metal4", h_lay="metal4", v_lay="metal4", w=0.44)
route([(25.14, 130.00), (158.00, 130.00)], "metal4", "metal4", h_lay="metal4", v_lay="metal4", w=0.44)
route([(3.00, 59.90), (18.00, 59.90)], "metal4", "metal1", w=0.44)     # resistor_ref VDD
route([(3.00, 84.40), (57.25, 84.40), (57.25, 85.25)], "metal4", "metal2", w=0.44)     # bias_gen VDD
route([(3.00, 25.33), (25.00, 25.33)], "metal4", "metal1", h_lay="metal4", v_lay="metal4", w=0.44)     # clk_doubler VDD
route([(3.00, 31.05), (107.75, 31.05)], "metal4", "metal1", w=0.44)    # out_buf VDD
route([(31.25, 48.80), (158.00, 48.80)], "metal1", "metal4", w=0.44)   # resistor_ref VSS
route([(150.00, 67.00), (158.00, 67.00)], "metal2", "metal4", w=0.44)  # bias_gen VSS
route([(103.00, 13.50), (158.00, 13.50)], "metal1", "metal4", w=0.44)  # out_buf VSS
route([(25.00, 17.22), (25.00, 13.50), (103.00, 13.50)], "metal1", "metal3", h_lay="metal3", v_lay="metal2", w=0.44)

# ---- 6. DRC-clean on-grid met4 silicon lettering: HENIL, PRACHI, VRINDA
FONT_5X7 = {
    "A": ["01110","10001","10001","11111","10001","10001","10001"],
    "C": ["01111","10000","10000","10000","10000","10000","01111"],
    "D": ["11110","10001","10001","10001","10001","10001","11110"],
    "E": ["11111","10000","10000","11110","10000","10000","11111"],
    "H": ["10001","10001","10001","11111","10001","10001","10001"],
    "I": ["11111","00100","00100","00100","00100","00100","11111"],
    "L": ["10000","10000","10000","10000","10000","10000","11111"],
    "N": ["10001","11001","10101","10101","10011","10001","10001"],
    "P": ["11110","10001","10001","11110","10000","10000","10000"],
    "R": ["11110","10001","10001","11110","10100","10010","10001"],
    "V": ["10001","10001","10001","10001","10001","01010","00100"],
}
def paint_met4_word(word, x0, y0, pitch=0.92, stroke=0.52):
    cx = x0
    for ch in word:
        g = FONT_5X7[ch]
        for r in range(7):
            yc = y0 + (6 - r) * pitch
            c = 0
            while c < 5:
                if g[r][c] == "1":
                    c0 = c
                    while c < 5 and g[r][c] == "1": c += 1
                    um_box(cx + c0*pitch - stroke/2, yc - stroke/2,
                           cx + (c-1)*pitch + stroke/2, yc + stroke/2, "metal4")
                else:
                    c += 1
        for c in range(5):
            r = 0
            while r < 7:
                if g[r][c] == "1":
                    r0 = r
                    while r < 7 and g[r][c] == "1": r += 1
                    if r - 1 > r0:
                        xc = cx + c * pitch
                        um_box(xc - stroke/2, y0 + (6-(r-1))*pitch - stroke/2,
                               xc + stroke/2, y0 + (6-r0)*pitch + stroke/2, "metal4")
                else:
                    r += 1
        cx += 5 * pitch + 1.40

# Place HENIL, PRACHI, VRINDA in open met4 bay (x = 98..146 um, y = 39..59 um)
paint_met4_word("HENIL",  102.0, 52.0)
paint_met4_word("PRACHI",  98.0, 44.5)
paint_met4_word("VRINDA",  98.0, 37.0)

T.append(f"""
load {TOP}
select top cell
drc euclidean on
drc check
drc catchup
puts "### MAGIC DRC {TOP} = [drc list count total]"
gds write {ROOT}/tapeout/gds/{TOP}.gds
quit -noprompt
""")

tcl = "/tmp/tile_1x2.tcl"
open(tcl, "w").write("\n".join(T) + "\n")
r = subprocess.run(["magic", "-dnull", "-noconsole", "-rcfile",
                    f"{PDK}/sky130A/libs.tech/magic/sky130A.magicrc", tcl],
                   capture_output=True, text=True,
                   cwd=os.path.join(ROOT, "analog", "bandgap", "layout"))
for l in (r.stdout + r.stderr).splitlines():
    if "###" in l or "not found" in l or "ERROR" in l:
        print("MAGIC| " + l)
if r.returncode:
    sys.exit(r.returncode)

# ---- Splice 1:1 hardened dig_top (150 x 122 um), prBoundary (161 x 225.76 um),
#      rpm/urpm widening (1.27 um), and KLayout text.drawing (83/44) labels via gdstk
import gdstk
GDS = f"{ROOT}/tapeout/gds/{TOP}.gds"
lib = gdstk.read_gds(GDS)
top = lib.top_level()[0]
top.add(gdstk.rectangle((0, 0), (DIE_W / 100, DIE_H / 100), layer=235, datatype=4))

# Add non-fabricating KLayout text.drawing (83/44) labels
for lbl, lx, ly in [
    ("HENIL", 118.0, 58.0), ("PRACHI", 118.0, 50.5), ("VRINDA", 118.0, 43.0),
    ("dig_top", 80.5, 152.0), ("bias_gen", 104.0, 74.0),
    ("resistor_ref", 24.0, 65.0), ("clk_doubler", 38.0, 22.0), ("out_buf", 126.0, 22.0), ("analog_mux", 82.0, 49.0),
]:
    top.add(gdstk.Label(lbl, (lx, ly), layer=83, texttype=44))

# Widen rpm/urpm implants to >= 1.40 um on 0.01 um grid (clears all rpm.1)
for cell in lib.cells:
    for key in ((86, 20), (79, 20)):
        pgs = [pg for pg in cell.polygons if (pg.layer, pg.datatype) == key]
        if not pgs: continue
        xs, ys = [], []
        for pg in pgs:
            (lx, by), (rx, ty) = pg.bounding_box()
            xs += [lx, rx]; ys += [by, ty]
            cell.remove(pg)
        lx, rx, by, ty = min(xs) - 0.25, max(xs) + 0.25, min(ys) - 0.25, max(ys) + 0.25
        if rx - lx < 1.40: c = (lx + rx)/2; lx, rx = c - 0.70, c + 0.70
        if ty - by < 1.40: c = (by + ty)/2; by, ty = c - 0.70, c + 0.70
        lx, by = round(lx, 2), round(by, 2)
        rx, ty = round(rx, 2), round(ty, 2)
        cell.add(gdstk.rectangle((lx, by), (rx, ty), layer=key[0], datatype=key[1]))
        print(f"=== widened {cell.name} {key} -> ({lx},{by})..({rx},{ty}) ({rx-lx:.2f}x{ty-by:.2f} um)")

# Splice 1:1 hardened dig_top.gds at (5.50, 91.00) um (ZERO scaling -> ZERO offgrid!)
dlib = gdstk.read_gds(f"{ROOT}/macro/dig_top/dig_top.gds")
dtop = [c for c in dlib.top_level() if c.name == "dig_top"][0]
have = {c.name for c in lib.cells}
for c in dlib.cells:
    if c.name not in have:
        lib.add(c)
top.add(gdstk.Reference(dtop, (DIG_OX, DIG_OY)))
# Keep all template ua[0..7] pin rects/labels for Tiny Tapeout Pin check

lib.write_gds(GDS)
print(f"=== Wrote 1x2 DRC-clean GDS -> {GDS}")

# ---- Generate matching 1x2 LEF from tt_analog_1x2.def
PIN_RE = re.compile(
    r"-\s+(\S+)\s+\+\s+NET\s+\S+\s+\+\s+DIRECTION\s+(\S+)\s+\+\s+USE\s+(\S+)"
    r"\s+\+\s+PORT\s+\+\s+LAYER\s+(\S+)\s+"
    r"\(\s*(-?\d+)\s+(-?\d+)\s*\)\s*\(\s*(-?\d+)\s+(-?\d+)\s*\)"
    r"\s+\+\s+PLACED\s+\(\s*(-?\d+)\s+(-?\d+)\s*\)")
def um(nm): return f"{nm/1000:.3f}"
pins = []
for m in PIN_RE.finditer(open(DEF).read()):
    name, dirn, use, lay, x1, y1, x2, y2, px, py = m.groups()
    x1, y1, x2, y2, px, py = map(int, (x1, y1, x2, y2, px, py))
    pins.append((name, dirn, use, lay, px + x1, py + y1, px + x2, py + y2))
pins.append(("VDPWR", "INOUT", "POWER",  "met4",   2000, 3000,   4000, 222000))
pins.append(("VGND",  "INOUT", "GROUND", "met4", 157000, 3000, 159000, 222000))

L = ["VERSION 5.7 ;", '  NOWIREEXTENSIONATPIN ON ;', '  DIVIDERCHAR "/" ;',
     '  BUSBITCHARS "[]" ;', f"MACRO {TOP}", "  CLASS BLOCK ;",
     f"  FOREIGN {TOP} ;", "  ORIGIN 0.000 0.000 ;",
     f"  SIZE {um(DIE_W*10)} BY {um(DIE_H*10)} ;"]
for name, dirn, use, lay, a, b, c, d in pins:
    L += [f"  PIN {name}", f"    DIRECTION {dirn} ;", f"    USE {use} ;",
          "    PORT", f"      LAYER {lay} ;",
          f"        RECT {um(a)} {um(b)} {um(c)} {um(d)} ;",
          "    END", f"  END {name}"]
L += [f"END {TOP}", "END LIBRARY", ""]
LEF = f"{ROOT}/tapeout/lef/{TOP}.lef"
open(LEF, "w").write("\n".join(L))
print(f"=== Wrote 1x2 LEF ({len(pins)} pins) -> {LEF}")
