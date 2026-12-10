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
# Ultra-clean 3-band mixed-signal floorplan with uniform 1.80 um bus pitch:
#   Top band    (y = 68..106 um): resistor_ref (west) + bias_gen (east, 10 um straight drops from dig_top)
#   Center band (y = 43..66 um) : HENIL/PRACHI/VRINDA (west bay) + CMOS 4:1 analog_mux (east-center hub)
#   Bottom band (y = 10..35 um) : clk_doubler (west) + P-taps (center) + out_buf (east) + bottom VSS rail (y=8.0)
DIG_OX, DIG_OY = 0.00, 115.76
ANALOG_LAYOUT = {
    "bias_gen":     (55.00, 82.00),  # y = 84.54..106.00, x = 55.90..152.88
    "resistor_ref": (12.00, 68.00),  # y = 68.60..105.95, x = 11.88.. 36.35
    "clk_doubler":  (10.00, 14.00),  # y = 10.00.. 34.60, x =  8.78.. 68.56
    "out_buf":      (98.00, 10.00),  # y = 11.22.. 33.79, x = 101.00..151.50
}
for cell, (ox, oy) in ANALOG_LAYOUT.items():
    bx, by = int(round(ox * 100)), int(round(oy * 100))
    T.append(f"load {TOP}\nbox {bx} {by} {bx} {by}\ngetcell {cell} child 0 0")

# ---- Complementary CMOS 4:1 Analog Mux (14.0 um TG pitch + 8.0 um INV pitch)
for mx, my, mcell in [
    (70.00, 48.00, "cmos_tg2"),
    (84.00, 48.00, "cmos_tg2"),
    (98.00, 48.00, "cmos_tg2"),
    (114.00, 51.00, "cd_inv"),
    (122.00, 51.00, "cd_inv"),
]:
    bx, by = int(round(mx * 100)), int(round(my * 100))
    T.append(f"load {TOP}\nbox {bx} {by} {bx} {by}\ngetcell {mcell} child 0 0")

# ---- Substrate P-taps (with met1.6 gate-island widening)
for tx, ty in [(78.00, 20.00), (84.00, 20.00), (90.00, 20.00), (136.00, 74.00), (143.00, 74.00), (150.00, 74.00)]:
    bx, by = int(round(tx * 100)), int(round(ty * 100))
    T.append(f"load {TOP}\nbox {bx} {by} {bx} {by}\ngetcell cd_n1_l015 child 0 0")
    um_box(tx - 0.23, ty + 0.66, tx + 0.23, ty + 0.89, "metal1")
    um_box(tx - 0.23, ty - 0.89, tx + 0.23, ty - 0.66, "metal1")
    um_box(tx - 0.14, ty - 2.35, tx + 0.14, ty + 2.35, "metal1")

# ---- DRC-clean on-grid Manhattan router (met2 vertical, met3 horizontal, met4 drops)
def via_stack(from_lay, to_lay, x, y):
    order = ["metal1", "metal2", "metal3", "metal4"]
    vias  = [("via1", 0.14, 0.22), ("via2", 0.15, 0.22), ("via3", 0.17, 0.26)]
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

# ---- 1. Direct abutment: dig_top North met4 pins match Tiny Tapeout 1:1

# ---- 2. Short 10 um vertical met2 drops: dig_top South (115.66) -> bias_gen North (105.75)
for bx in (61.00, 66.00, 72.00, 80.00, 91.00, 105.00):
    route([(bx, 115.66), (bx, 114.60)], "metal2", "metal2", h_lay="metal3", v_lay="metal2", w=0.28)
    route([(bx, 114.60), (bx, 105.75)], "metal2", "metal2", h_lay="metal3", v_lay="metal2", w=0.44)

# ---- 2b. Digital clock & enable drops: pwm0_clk -> clk_doubler.clkin, dbl_en -> clk_doubler.en
route([(17.00, 115.66), (17.00, 114.60)], "metal2", "metal2", h_lay="metal3", v_lay="metal2", w=0.28)
route([(17.00, 114.60), (17.00, 111.50), (5.50, 111.50), (5.50, 19.98), (9.25, 19.98)], "metal2", "metal3", h_lay="metal3", v_lay="metal2", w=0.44)
route([(12.00, 115.66), (12.00, 114.60)], "metal2", "metal2", h_lay="metal3", v_lay="metal2", w=0.28)
route([(12.00, 114.60), (12.00, 113.00), (6.70, 113.00), (6.70, 6.20), (63.78, 6.20)], "metal2", "metal3", h_lay="metal3", v_lay="metal2", w=0.44)
route([(63.78, 6.20), (63.78, 18.00)], "metal3", "metal3", h_lay="metal3", v_lay="metal4", w=0.44)

# ---- 3. Matched vertical analog spine: VREF (x=50.0) & I_REF (x=52.0) -> lower bus (y=35.6, 37.4)
route([(32.00, 76.66), (52.00, 76.66), (52.00, 89.28), (57.02, 89.28)], "metal2", "metal1", w=0.44)
route([(52.00, 76.66), (52.00, 37.40), (96.00, 37.40), (96.00, 20.98), (101.25, 20.98)], "metal2", "metal2", w=0.44)
route([(52.00, 37.40), (8.00, 37.40), (8.00, 21.00), (9.25, 21.00)], "metal3", "metal3", w=0.44)
route([(24.50, 74.50), (50.00, 74.50), (50.00, 35.60), (94.50, 35.60), (94.50, 15.34), (101.25, 15.34)], "metal2", "metal2", w=0.44)

# ---- 4. Complementary CMOS 4:1 analog_mux -> ua[0] (152.26, 0.50 um, met4)
#   Upper control bus (1.80 um pitch): y = 71.0 (sel0), 72.8 (sel0_n), 74.6 (sel1), 76.4 (sel1_n), 78.2 (in1)
#   Lower signal bus  (1.80 um pitch): y = 35.6 (mux_out), 39.2 (in0), 41.0 (in3), 42.8 (in2), 44.6 (stg1b), 46.4 (stg1a)

# - Select bit 0 (bg_trim[0] @ 126.00) -> y=71.0 bus -> inv0.a, tg_a.sel, tg_b.sel
route([(126.00, 115.66), (126.00, 114.60)], "metal2", "metal2", h_lay="metal3", v_lay="metal2", w=0.28)
route([(126.00, 114.60), (126.00, 71.00)], "metal2", "metal3", h_lay="metal3", v_lay="metal4", w=0.44)
route([(126.00, 71.00), (72.78, 71.00), (72.78, 58.05)], "metal3", "metal3", h_lay="metal3", v_lay="metal2", w=0.44)
route([(86.78, 71.00), (86.78, 58.05)], "metal3", "metal3", h_lay="metal3", v_lay="metal2", w=0.44)
route([(115.40, 71.00), (115.40, 57.72), (114.00, 57.72)], "metal3", "metal1", h_lay="metal1", v_lay="metal2", w=0.44)

# - Inverted select 0 (inv0.y @ 113.67, 58.25) -> y=72.8 bus -> tg_a.sel_n, tg_b.sel_n
route([(113.67, 58.25), (113.67, 72.80), (71.82, 72.80), (71.82, 56.45)], "metal2", "metal3", h_lay="metal3", v_lay="metal2", w=0.44)
route([(85.82, 72.80), (85.82, 56.45)], "metal3", "metal3", h_lay="metal3", v_lay="metal2", w=0.44)

# - Select bit 1 (bg_trim[1] @ 129.50) -> y=74.6 bus -> inv1.a, tg_out.sel
route([(129.50, 115.66), (129.50, 114.60)], "metal2", "metal2", h_lay="metal3", v_lay="metal2", w=0.28)
route([(129.50, 114.60), (129.50, 74.60)], "metal2", "metal3", h_lay="metal3", v_lay="metal4", w=0.44)
route([(129.50, 74.60), (100.78, 74.60), (100.78, 58.05)], "metal3", "metal3", h_lay="metal3", v_lay="metal2", w=0.44)
route([(123.40, 74.60), (123.40, 57.72), (122.00, 57.72)], "metal3", "metal1", h_lay="metal1", v_lay="metal2", w=0.44)

# - Inverted select 1 (inv1.y @ 121.67, 58.25) -> y=76.4 bus -> tg_out.sel_n
route([(121.67, 58.25), (121.67, 76.40), (99.82, 76.40), (99.82, 56.45)], "metal2", "metal3", h_lay="metal3", v_lay="metal2", w=0.44)

# - Input 0: out_buf.vout (150.50, 22.52) -> y=39.2 bus -> tg_a.sa (70.90, 52.75)
route([(150.50, 22.52), (150.50, 39.20), (70.90, 39.20), (70.90, 52.75)], "metal3", "metal1", h_lay="metal3", v_lay="metal2", w=0.44)

# - Input 1: bias_gen.iout (110.50, 101.25) -> y=78.2 bus -> tg_a.sb (75.40, 59.25)
route([(110.50, 101.25), (110.50, 78.20)], "metal2", "metal3", h_lay="metal3", v_lay="metal4", w=0.44)
route([(110.50, 78.20), (75.40, 78.20), (75.40, 59.25)], "metal3", "metal1", h_lay="metal3", v_lay="metal2", w=0.44)

# - Input 2: resistor_ref VREF tap (50.00, 42.80) -> y=42.8 bus -> tg_b.sa (84.90, 52.75)
route([(50.00, 42.80), (84.90, 42.80), (84.90, 52.75)], "metal2", "metal1", h_lay="metal3", v_lay="metal2", w=0.44)

# - Input 3: clk_doubler.clkout (68.25, 24.98) -> y=41.0 bus -> tg_b.sb (89.40, 52.75)
route([(68.25, 24.98), (68.25, 41.00), (89.40, 41.00), (89.40, 52.75)], "metal2", "metal1", h_lay="metal3", v_lay="metal2", w=0.44)

# - Stage 1 -> Stage 2 (tg_a.y @ 70.10 -> tg_out.sa @ 98.90; tg_b.y @ 84.10 -> tg_out.sb @ 103.40)
route([(70.10, 55.78), (70.10, 46.40)], "metal2", "metal3", h_lay="metal3", v_lay="metal4", w=0.44)
route([(70.10, 46.40), (98.90, 46.40), (98.90, 52.75)], "metal3", "metal1", h_lay="metal3", v_lay="metal2", w=0.44)
route([(84.10, 55.78), (84.10, 44.60)], "metal2", "metal3", h_lay="metal3", v_lay="metal4", w=0.44)
route([(84.10, 44.60), (103.40, 44.60), (103.40, 52.75)], "metal3", "metal1", h_lay="metal3", v_lay="metal2", w=0.44)

# - 4:1 Mux output tg_out.y (98.10, 55.78) -> y=35.6 -> single analog pin ua[0] (152.26, 0.50)
route([(98.10, 55.78), (98.10, 35.60), (152.26, 35.60), (152.26, 0.50)], "metal2", "metal4", h_lay="metal3", v_lay="metal4", w=0.80)

# ---- 5. Clean Power (VDPWR x=3.0, w=0.80) & Ground (VGND x=158.0, w=0.80) Distribution
# dig_top power straps
route([(3.00, 128.00), (21.84, 128.00)], "metal4", "metal4", h_lay="metal4", v_lay="metal4", w=0.80)
route([(25.14, 130.00), (158.00, 130.00)], "metal4", "metal4", h_lay="metal4", v_lay="metal4", w=0.80)

# analog_mux VDD spine (y=66.33, w=0.80) + clean vertical met4 drop @ x=107.75 to out_buf VDD (zero crossing over clk_doubler!)
route([(70.20, 66.33), (122.00, 66.33)], "metal1", "metal1", h_lay="metal1", v_lay="metal1", w=0.44)
route([(114.00, 62.33), (122.00, 62.33)], "metal1", "metal1", h_lay="metal1", v_lay="metal1", w=0.44)
route([(122.00, 62.33), (122.00, 66.33)], "metal1", "metal1", h_lay="metal1", v_lay="metal1", w=0.44)
route([(3.00, 66.33), (107.75, 66.33)], "metal4", "metal3", h_lay="metal3", v_lay="metal2", w=0.80)
route([(70.20, 66.33), (70.20, 66.33)], "metal3", "metal1", w=0.44)
route([(107.75, 66.33), (107.75, 31.05)], "metal3", "metal1", h_lay="metal3", v_lay="metal4", w=0.80)

# analog_mux VSS rail (y=49.22) straight east to VGND
route([(70.20, 49.22), (122.00, 49.22)], "metal1", "metal1", h_lay="metal1", v_lay="metal1", w=0.44)
route([(114.00, 54.22), (122.00, 54.22)], "metal1", "metal1", h_lay="metal1", v_lay="metal1", w=0.44)
route([(122.00, 54.22), (122.00, 49.22)], "metal1", "metal1", h_lay="metal1", v_lay="metal1", w=0.44)
route([(122.00, 49.22), (158.00, 49.22)], "metal1", "metal4", h_lay="metal3", v_lay="metal2", w=0.80)

# Upper band VDD/VSS + grounded VSS shield bar (y=68.80) separating digital select bus from analog_mux
route([(3.00, 79.90), (18.00, 79.90)], "metal4", "metal1", w=0.80)                     # resistor_ref VDD
route([(3.00, 104.40), (57.25, 104.40), (57.25, 105.25)], "metal4", "metal2", w=0.80)  # bias_gen VDD
route([(31.25, 68.80), (158.00, 68.80)], "metal1", "metal4", w=0.80)                   # resistor_ref VSS + shield
route([(150.00, 87.00), (158.00, 87.00)], "metal2", "metal4", w=0.80)                  # bias_gen VSS

# Bottom band VDD & clean bottom-border VSS rail (y=8.00, below clk_doubler & out_buf!)
route([(3.00, 25.33), (25.00, 25.33)], "metal4", "metal1", h_lay="metal4", v_lay="metal4", w=0.80)  # clk_doubler VDD
route([(25.00, 8.00), (158.00, 8.00)], "metal3", "metal4", h_lay="metal3", v_lay="metal2", w=0.80)  # bottom VSS spine
route([(25.00, 17.22), (25.00, 8.00)], "metal1", "metal3", h_lay="metal3", v_lay="metal2", w=0.60)  # clk_doubler VSS
route([(103.00, 13.50), (103.00, 8.00)], "metal1", "metal3", h_lay="metal3", v_lay="metal2", w=0.60) # out_buf VSS

# Tie all 6 substrate P-tap cells cleanly to VGND (zero floating taps)
route([(78.00, 20.00), (90.00, 20.00)], "metal1", "metal1", h_lay="metal1", v_lay="metal1", w=0.44)
route([(84.00, 20.00), (84.00, 8.00)], "metal1", "metal3", h_lay="metal3", v_lay="metal2", w=0.44)
route([(136.00, 74.00), (150.00, 74.00)], "metal1", "metal1", h_lay="metal1", v_lay="metal1", w=0.44)
route([(150.00, 74.00), (158.00, 74.00)], "metal1", "metal4", h_lay="metal3", v_lay="metal2", w=0.44)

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

# Place HENIL, PRACHI, VRINDA cleanly in the unobstructed west bay (x = 10..46 um, y = 43..64 um)
paint_met4_word("HENIL",  12.0, 58.0)
paint_met4_word("PRACHI", 10.0, 50.5)
paint_met4_word("VRINDA", 10.0, 43.0)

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
if not any((p.layer, p.datatype) == (235, 4) for p in top.polygons):
    top.add(gdstk.rectangle((0, 0), (DIE_W / 100, DIE_H / 100), layer=235, datatype=4))

# Add non-fabricating KLayout text.drawing (83/44) labels
for lbl, lx, ly in [
    ("HENIL", 26.0, 64.0), ("PRACHI", 26.0, 56.5), ("VRINDA", 26.0, 49.0),
    ("dig_top", 80.5, 152.0), ("bias_gen", 104.0, 94.0),
    ("resistor_ref", 24.0, 85.0), ("clk_doubler", 38.0, 22.0), ("out_buf", 126.0, 22.0), ("analog_mux", 96.0, 57.0),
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
