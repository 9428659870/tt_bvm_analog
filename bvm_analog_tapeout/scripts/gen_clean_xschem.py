#!/usr/bin/env python3
"""Generate clean, textbook-wired, 0-warning Xschem schematics for all 5 SKY130A analog blocks."""

HEADER = "v {xschem version=3.4.5 file_version=1.2}\nG {}\nK {}\nV {}\nS {}\nE {}\n"

class Sch:
    def __init__(self):
        self.lines = [HEADER]
        self.lid = 0

    def wire(self, x1, y1, x2, y2, lab=""):
        if x1 == x2 and y1 == y2:
            return
        l = f"{{lab={lab}}}" if lab else "{}"
        self.lines.append(f"N {x1} {y1} {x2} {y2} {l}\n")

    def lab(self, x, y, name, rot=0, flip=0):
        self.lid += 1
        self.lines.append(
            f"C {{devices/lab_pin.sym}} {x} {y} {rot} {flip} "
            f"{{name=l{self.lid} sig_type=std_logic lab={name}}}\n"
        )

    def pin(self, x, y, name, kind="ipin", rot=0, flip=0):
        self.lines.append(f"C {{devices/{kind}.sym}} {x} {y} {rot} {flip} {{name=p_{name} lab={name}}}\n")

    def nfet(self, x, y, name, W, L, nf=1, mult=1, B="VSS", b_tie_s=False):
        self.lines.append(
            f"C {{sky130_fd_pr/nfet_01v8.sym}} {x} {y} 0 0 "
            f"{{name={name} L={L} W={W} nf={nf} mult={mult} model=nfet_01v8 spiceprefix=X}}\n"
        )
        # Pins: D=(x+20,y-30), G=(x-20,y), S=(x+20,y+30), B=(x+20,y)
        if b_tie_s:
            self.wire(x+20, y, x+40, y, B)
            self.wire(x+40, y, x+40, y+30, B)
            self.wire(x+20, y+30, x+40, y+30, B)
        elif B:
            self.wire(x+20, y, x+40, y, B)
            self.lab(x+40, y, B, rot=0, flip=1)
        return {"D": (x+20, y-30), "G": (x-20, y), "S": (x+20, y+30), "B": (x+20, y)}

    def pfet(self, x, y, name, W, L, nf=1, mult=1, B="VDD", b_tie_s=False):
        self.lines.append(
            f"C {{sky130_fd_pr/pfet_01v8.sym}} {x} {y} 0 0 "
            f"{{name={name} L={L} W={W} nf={nf} mult={mult} model=pfet_01v8 spiceprefix=X}}\n"
        )
        # Pins: S=(x+20,y-30), G=(x-20,y), D=(x+20,y+30), B=(x+20,y)
        if b_tie_s:
            self.wire(x+20, y, x+40, y, B)
            self.wire(x+40, y, x+40, y-30, B)
            self.wire(x+20, y-30, x+40, y-30, B)
        elif B:
            self.wire(x+20, y, x+40, y, B)
            self.lab(x+40, y, B, rot=0, flip=1)
        return {"S": (x+20, y-30), "G": (x-20, y), "D": (x+20, y+30), "B": (x+20, y)}

    def res(self, x, y, name, sym, model, W, L, B="VSS"):
        self.lines.append(
            f"C {{sky130_fd_pr/{sym}.sym}} {x} {y} 0 0 "
            f"{{name={name} L={L} W={W} mult=1 model={model} spiceprefix=X}}\n"
        )
        # Pins: P=(x,y-30), M=(x,y+30), B=(x-20,y)
        if B:
            self.wire(x-20, y, x-40, y, B)
            self.lab(x-40, y, B, rot=0, flip=0)
        return {"P": (x, y-30), "M": (x, y+30), "B": (x-20, y)}

    def cap(self, x, y, name, W, L):
        self.lines.append(
            f"C {{sky130_fd_pr/cap_mim_m3_1.sym}} {x} {y} 0 0 "
            f"{{name={name} L={L} W={W} mult=1 model=cap_mim_m3_1 spiceprefix=X}}\n"
        )
        return {"c0": (x, y-30), "c1": (x, y+30)}

    def write(self, path):
        with open(path, "w") as f:
            f.writelines(self.lines)
        print(f"Wrote {path}")

# ==============================================================================
# 1. resistor_ref.sch (Clean 2-branch current reference with full rails & wires)
# ==============================================================================
s = Sch()
s.pin(0, -200, "VDD", "iopin"); s.wire(0, -200, 620, -200, "VDD")
s.pin(0,  200, "VSS", "iopin"); s.wire(0,  200, 620,  200, "VSS")
s.pin(660, -20, "iout_p", "opin")
s.pin(660,  60, "iout_n", "opin")

r  = s.res (200, -100, "XRset", "res_xhigh_po_0p69", "res_xhigh_po_0p69", 0.69, 414.01, B="VSS")
mn = s.nfet(180,  100, "XMN",  4, 2, B="VSS", b_tie_s=True)
mp = s.pfet(460, -100, "XMP",  8, 2, B="VDD", b_tie_s=True)
mm = s.nfet(460,  100, "XMNm", 4, 2, B="VSS", b_tie_s=True)

# Branch 1: VDD -> XRset -> iout_n -> XMN -> VSS (diode connected)
s.wire(r["P"][0], -200, r["P"][0], r["P"][1], "VDD")
s.wire(r["M"][0], r["M"][1], mn["D"][0], mn["D"][1], "iout_n")
s.wire(mn["S"][0], mn["S"][1], mn["S"][0], 200, "VSS")
s.wire(mn["G"][0], mn["G"][1], 100, 100, "iout_n")
s.wire(100, 100, 100, 20, "iout_n")
s.wire(100, 20, 200, 20, "iout_n")
# Mirror gate bus iout_n -> XMNm.G & output pin
s.wire(200, 20, 380, 20, "iout_n")
s.wire(380, 20, 380, 100, "iout_n")
s.wire(380, 100, mm["G"][0], mm["G"][1], "iout_n")
s.wire(380, 60, 660, 60, "iout_n")

# Branch 2: VDD -> XMP (diode connected) -> iout_p -> XMNm -> VSS
s.wire(mp["S"][0], -200, mp["S"][0], mp["S"][1], "VDD")
s.wire(mp["D"][0], mp["D"][1], mm["D"][0], mm["D"][1], "iout_p")
s.wire(mm["S"][0], mm["S"][1], mm["S"][0], 200, "VSS")
s.wire(mp["G"][0], mp["G"][1], 380, -100, "iout_p")
s.wire(380, -100, 380, -20, "iout_p")
s.wire(380, -20, 480, -20, "iout_p")
s.wire(480, -20, 660, -20, "iout_p")
s.write("analog/bandgap/xschem/resistor_ref.sch")

# ==============================================================================
# 2. bias_gen.sch (5-bit binary-weighted mirror array + enable switch)
# ==============================================================================
s = Sch()
s.pin(0, -260, "VDD", "iopin"); s.wire(0, -260, 1920, -260, "VDD")
s.pin(0,  220, "VSS", "iopin"); s.wire(0,  220, 1920,  220, "VSS")
s.pin(0,  100, "nbias_in", "ipin")
s.pin(1960, -140, "iout", "opin")

# Shared ncom bus at y=-140 & shared nbias_in gate bus at y=100
s.wire(220, -140, 1740, -140, "ncom")
s.wire(0, 100, 60, 100, "nbias_in")
s.wire(60, 100, 60, 150, "nbias_in")
s.wire(60, 150, 1340, 150, "nbias_in")

for idx, (m, bx) in enumerate([(1, 200), (2, 500), (4, 800), (8, 1100), (16, 1400)]):
    sw = s.nfet(bx, -60, f"XMsw{idx}", 4, 0.15, mult=m, B="VSS")
    mm = s.nfet(bx, 100, f"XMm{idx}",  4, 2,    mult=m, B="VSS", b_tie_s=True)
    # Switch drain -> ncom, source -> mirror drain, mirror source -> VSS
    s.wire(sw["D"][0], -140, sw["D"][0], sw["D"][1], "ncom")
    s.wire(sw["S"][0], sw["S"][1], mm["D"][0], mm["D"][1], f"nd{idx}")
    s.wire(mm["S"][0], mm["S"][1], mm["S"][0], 220, "VSS")
    # Mirror gate -> nbias_in bus at y=150 (clear of B=VSS at y=100)
    s.wire(bx-60, 150, bx-60, 100, "nbias_in")
    s.wire(bx-60, 100, mm["G"][0], 100, "nbias_in")
    # Bit control pin b0..b4
    s.pin(bx-100, -60, f"b{idx}", "ipin")
    s.wire(bx-100, -60, sw["G"][0], sw["G"][1], f"b{idx}")

# Master enable switch (ncom -> iout)
en_sw = s.nfet(1760, -60, "XMen", 4, 0.15, mult=16, B="VSS")
s.wire(1740, -140, 1740, -10, "ncom")
s.wire(1740, -10, en_sw["S"][0], -10, "ncom")
s.wire(en_sw["S"][0], -10, en_sw["S"][0], en_sw["S"][1], "ncom")
s.wire(en_sw["D"][0], en_sw["D"][1], en_sw["D"][0], -140, "iout")
s.wire(en_sw["D"][0], -140, 1960, -140, "iout")
s.pin(1640, -60, "en", "ipin")
s.wire(1640, -60, en_sw["G"][0], en_sw["G"][1], "en")
s.write("analog/bias_gen/xschem/bias_gen.sch")

# ==============================================================================
# 3. out_buf.sch (Textbook 2-stage Miller-compensated unity-gain op-amp follower)
# ==============================================================================
s = Sch()
s.pin(0, -240, "VDD", "iopin"); s.wire(0, -240, 1280, -240, "VDD")
s.pin(0,  280, "VSS", "iopin"); s.wire(0,  280, 1280,  280, "VSS")
s.pin(0,   40, "vin", "ipin")
s.pin(0,  180, "vbias_n", "ipin")
s.pin(1320, 0, "vout", "opin")

m3 = s.pfet(220, -120, "XM3",    4, 1,   B="VDD", b_tie_s=True)
m4 = s.pfet(520, -120, "XM4",    4, 1,   B="VDD", b_tie_s=True)
m1 = s.nfet(220,   40, "XM1",    4, 1,   B="VSS")
m2 = s.nfet(520,   40, "XM2",    4, 1,   B="VSS")
mt = s.nfet(360,  180, "XMtail", 4, 1,   B="VSS", b_tie_s=True)
rz = s.res (760,  -40, "XRz", "res_high_po_0p35", "res_high_po_0p35", 0.35, 4.38, B="VSS")
cc = s.cap (920,  -40, "XCc", 22.17, 22.17)
m7 = s.pfet(1140,-120, "XM7",   20, 0.5, nf=4, B="VDD", b_tie_s=True)
m8 = s.nfet(1140, 140, "XM8",   16, 1,   nf=4, B="VSS", b_tie_s=True)

# Supply rails to sources
s.wire(m3["S"][0], -240, m3["S"][0], m3["S"][1], "VDD")
s.wire(m4["S"][0], -240, m4["S"][0], m4["S"][1], "VDD")
s.wire(m7["S"][0], -240, m7["S"][0], m7["S"][1], "VDD")
s.wire(mt["S"][0], mt["S"][1], mt["S"][0], 280, "VSS")
s.wire(m8["S"][0], m8["S"][1], m8["S"][0], 280, "VSS")

# Diff-pair drains & diode mirror n1
s.wire(m3["D"][0], m3["D"][1], m1["D"][0], m1["D"][1], "n1")
s.wire(m3["G"][0], -120, 140, -120, "n1")
s.wire(140, -120, 140, -40, "n1")
s.wire(140, -40, 240, -40, "n1")
s.wire(m3["G"][0], -120, m4["G"][0], -120, "n1")

# Stage-1 output n2 -> XRz.P & XM7.G
s.wire(m4["D"][0], m4["D"][1], m2["D"][0], m2["D"][1], "n2")
s.wire(540, -40, 680, -40, "n2")
s.wire(680, -40, 680, -120, "n2")
s.wire(680, -120, m7["G"][0], m7["G"][1], "n2")
s.wire(760, -120, rz["P"][0], rz["P"][1], "n2")

# Miller RC (XRz.M -> nz -> XCc.c1, XCc.c0 -> vout)
s.wire(rz["M"][0], rz["M"][1], rz["M"][0], 20, "nz")
s.wire(rz["M"][0], 20, cc["c1"][0], 20, "nz")
s.wire(cc["c1"][0], 20, cc["c1"][0], cc["c1"][1], "nz")
s.wire(cc["c0"][0], cc["c0"][1], cc["c0"][0], -90, "vout")
s.wire(cc["c0"][0], -90, 1020, -90, "vout")
s.wire(1020, -90, 1020, 0, "vout")
s.wire(1020, 0, 1320, 0, "vout")

# Output stage drains -> vout & unity-gain feedback to XM1.G
s.wire(m7["D"][0], m7["D"][1], m8["D"][0], m8["D"][1], "vout")
s.wire(m1["G"][0], 40, 140, 40, "vout"); s.lab(140, 40, "vout")

# Tail node ntail
s.wire(m1["S"][0], m1["S"][1], m1["S"][0], 110, "ntail")
s.wire(m2["S"][0], m2["S"][1], m2["S"][0], 110, "ntail")
s.wire(m1["S"][0], 110, m2["S"][0], 110, "ntail")
s.wire(mt["D"][0], 110, mt["D"][0], mt["D"][1], "ntail")

# Inputs vin & vbias_n
s.wire(0, 40, 60, 40, "vin"); s.lab(60, 40, "vin")
s.wire(m2["G"][0], 40, 440, 40, "vin"); s.lab(440, 40, "vin")
s.wire(0, 180, 280, 180, "vbias_n")
s.wire(280, 180, mt["G"][0], 180, "vbias_n")
s.wire(280, 180, 280, 230, "vbias_n")
s.wire(280, 230, 1040, 230, "vbias_n")
s.wire(1040, 230, 1040, 140, "vbias_n")
s.wire(1040, 140, m8["G"][0], m8["G"][1], "vbias_n")
s.write("analog/out_buf/xschem/out_buf.sch")

# ==============================================================================
# 4. analog_mux.sch (Clean 2-inverter + 6 complementary CMOS TG 4:1 tree)
# ==============================================================================
s = Sch()
s.pin(0, -300, "VDD", "iopin"); s.wire(0, -300, 1540, -300, "VDD")
s.pin(0,  320, "VSS", "iopin"); s.wire(0,  320, 1540,  320, "VSS")
for idx, p in enumerate(["in0_vref", "in1_ibias", "in2_dac", "in3_clk2x", "sel0", "sel1"]):
    y = -200 + idx * 80
    s.pin(0, y, p, "ipin"); s.wire(0, y, 40, y, p); s.lab(40, y, p)
s.pin(1580, 0, "mux_out", "opin"); s.wire(1500, 0, 1580, 0, "mux_out")

# Select inverters inv0 (sel0 -> sel0_n) and inv1 (sel1 -> sel1_n)
for bx, inp, outp, k in [(240, "sel0", "sel0_n", "0"), (500, "sel1", "sel1_n", "1")]:
    mp = s.pfet(bx, -140, f"XMinv{k}p", 2, 0.15, B="VDD", b_tie_s=True)
    mn = s.nfet(bx,  140, f"XMinv{k}n", 1, 0.15, B="VSS", b_tie_s=True)
    s.wire(mp["S"][0], -300, mp["S"][0], mp["S"][1], "VDD")
    s.wire(mn["S"][0], mn["S"][1], mn["S"][0], 320, "VSS")
    s.wire(mp["D"][0], mp["D"][1], mn["D"][0], mn["D"][1], outp)
    s.wire(mp["D"][0], 0, mp["D"][0]+40, 0, outp); s.lab(mp["D"][0]+40, 0, outp, flip=1)
    s.wire(mp["G"][0], -140, bx-60, -140, inp)
    s.wire(mn["G"][0],  140, bx-60,  140, inp)
    s.wire(bx-60, -140, bx-60, 140, inp)
    s.wire(bx-60, 0, bx-80, 0, inp); s.lab(bx-80, 0, inp)

# 6 complementary CMOS transmission gates (widely spaced, parallel S/D wired cleanly)
tgs = [
    (800,  -160, "0", "in0_vref",  "mid0",    "sel0_n", "sel0"),
    (1100, -160, "1", "in1_ibias", "mid0",    "sel0",   "sel0_n"),
    (800,   140, "2", "in2_dac",   "mid1",    "sel0_n", "sel0"),
    (1100,  140, "3", "in3_clk2x", "mid1",    "sel0",   "sel0_n"),
    (1420, -160, "4", "mid0",      "mux_out", "sel1_n", "sel1"),
    (1420,  140, "5", "mid1",      "mux_out", "sel1",   "sel1_n"),
]
for bx, by, k, inp, outp, gn, gp in tgs:
    mp = s.pfet(bx, by-60, f"XMtg{k}p", 8, 0.15, B="VDD")
    mn = s.nfet(bx, by+60, f"XMtg{k}n", 4, 0.15, B="VSS")
    # Connect PMOS.D & NMOS.D -> outp (center node)
    s.wire(mp["D"][0], mp["D"][1], mn["D"][0], mn["D"][1], outp)
    s.wire(mp["D"][0], by, mp["D"][0]+50, by, outp); s.lab(mp["D"][0]+50, by, outp, flip=1)
    # Connect PMOS.S & NMOS.S -> inp (loop around left of gates at bx-80)
    s.wire(mp["S"][0], mp["S"][1], mp["S"][0], by-100, inp)
    s.wire(mp["S"][0], by-100, bx-80, by-100, inp)
    s.wire(bx-80, by-100, bx-80, by+100, inp)
    s.wire(bx-80, by+100, mn["S"][0], by+100, inp)
    s.wire(mn["S"][0], by+100, mn["S"][0], mn["S"][1], inp)
    s.lab(bx-80, by, inp)
    # Complementary gates
    s.wire(mp["G"][0], by-60, bx-50, by-60, gp); s.lab(bx-50, by-60, gp)
    s.wire(mn["G"][0], by+60, bx-50, by+60, gn); s.lab(bx-50, by+60, gn)
# Tie Stage-2 mux_out right to output pin
s.wire(1490, -160, 1500, -160, "mux_out")
s.wire(1490,  140, 1500,  140, "mux_out")
s.wire(1500, -160, 1500,  140, "mux_out")
s.write("analog/analog_mux/xschem/analog_mux.sch")

# ==============================================================================
# 5. clk_doubler.sch (4 starved delay stages + inv1/inv2 + XOR TG + NAND2 + OBUF)
# ==============================================================================
s = Sch()
s.pin(0, -340, "VDD", "iopin"); s.wire(0, -340, 2860, -340, "VDD")
s.pin(0,  340, "VSS", "iopin"); s.wire(0,  340, 2860,  340, "VSS")
s.pin(0, -100, "clkin",   "ipin"); s.wire(0, -100, 60, -100, "clkin"); s.lab(60, -100, "clkin")
s.pin(0,    0, "en",      "ipin"); s.wire(0,    0, 60,    0, "en");    s.lab(60,    0, "en")
s.pin(0,  100, "vbias_n", "ipin"); s.wire(0,  100, 60,  100, "vbias_n"); s.lab(60,  100, "vbias_n")
s.pin(2900, 0, "clkout",  "opin")

# 4 current-starved inverter delay stages + 40 fF MIM load caps (360-unit pitch)
stages = [("1","clkin","nd1"), ("2","nd1","nd2"), ("3","nd2","nd3"), ("4","nd3","ndly")]
for idx, (k, a, ynet) in enumerate(stages):
    bx = 220 + idx * 360
    mps = s.pfet(bx, -220, f"XMps{k}", 2, 1,    B="VDD", b_tie_s=True)
    mp  = s.pfet(bx,  -80, f"XMp{k}",  2, 0.15, B="VDD")
    mn  = s.nfet(bx,   80, f"XMn{k}",  1, 0.15, B="VSS")
    mns = s.nfet(bx,  220, f"XMns{k}", 1, 1,    B="VSS", b_tie_s=True)
    cd  = s.cap (bx+160, 80, f"XCd{k}", 4.29, 4.29)
    # Vertical stack: VDD -> mps -> np -> mp -> ynet -> mn -> nn -> mns -> VSS
    s.wire(mps["S"][0], -340, mps["S"][0], mps["S"][1], "VDD")
    s.wire(mps["D"][0], mps["D"][1], mp["S"][0], mp["S"][1], f"np{k}")
    s.wire(mp["D"][0],  mp["D"][1],  mn["D"][0], mn["D"][1], ynet)
    s.wire(mn["S"][0],  mn["S"][1],  mns["D"][0],mns["D"][1], f"nn{k}")
    s.wire(mns["S"][0], mns["S"][1], mns["S"][0], 340, "VSS")
    # Output node ynet -> cap c0 -> next stage
    s.wire(mp["D"][0], 0, cd["c0"][0], 0, ynet)
    s.wire(cd["c0"][0], 0, cd["c0"][0], cd["c0"][1], ynet)
    s.wire(cd["c1"][0], cd["c1"][1], cd["c1"][0], 340, "VSS")
    s.lab(cd["c0"][0], 0, ynet, flip=1)
    # Tied inverter gates (a) & starved bias gates (vbias_n)
    s.wire(mp["G"][0], -80, bx-60, -80, a)
    s.wire(mn["G"][0],  80, bx-60,  80, a)
    s.wire(bx-60, -80, bx-60, 80, a)
    s.wire(bx-60, 0, bx-80, 0, a); s.lab(bx-80, 0, a)
    s.wire(mps["G"][0], -220, bx-60, -220, "vbias_n"); s.lab(bx-60, -220, "vbias_n")
    s.wire(mns["G"][0],  220, bx-60,  220, "vbias_n"); s.lab(bx-60,  220, "vbias_n")

# inv1 (clkin -> nclk) & inv2 (ndly -> ndlyb)
for bx, inp, outp, k in [(1680, "clkin", "nclk", "1"), (1940, "ndly", "ndlyb", "2")]:
    mp = s.pfet(bx, -100, f"XMinv{k}p", 2, 0.15, B="VDD", b_tie_s=True)
    mn = s.nfet(bx,  100, f"XMinv{k}n", 1, 0.15, B="VSS", b_tie_s=True)
    s.wire(mp["S"][0], -340, mp["S"][0], mp["S"][1], "VDD")
    s.wire(mn["S"][0], mn["S"][1], mn["S"][0], 340, "VSS")
    s.wire(mp["D"][0], mp["D"][1], mn["D"][0], mn["D"][1], outp)
    s.wire(mp["D"][0], 0, mp["D"][0]+40, 0, outp); s.lab(mp["D"][0]+40, 0, outp, flip=1)
    s.wire(mp["G"][0], -100, bx-60, -100, inp)
    s.wire(mn["G"][0],  100, bx-60,  100, inp)
    s.wire(bx-60, -100, bx-60, 100, inp)
    s.wire(bx-60, 0, bx-80, 0, inp); s.lab(bx-80, 0, inp)

# XOR pass-gate (clkin/nclk -> nxor)
tga = s.nfet(2220, -100, "XMtga", 1, 0.15, B="VSS")
tgb = s.nfet(2220,  100, "XMtgb", 1, 0.15, B="VSS")
s.wire(tga["D"][0], tga["D"][1], tga["D"][0], -150, "nxor")
s.wire(tga["D"][0], -150, 2320, -150, "nxor")
s.wire(2320, -150, 2320, 50, "nxor")
s.wire(2320, 50, tgb["D"][0], 50, "nxor")
s.wire(tgb["D"][0], 50, tgb["D"][0], tgb["D"][1], "nxor")
s.wire(2320, 0, 2360, 0, "nxor"); s.lab(2360, 0, "nxor", flip=1)
s.wire(tga["G"][0], -100, 2160, -100, "clkin"); s.lab(2160, -100, "clkin")
s.wire(tgb["G"][0],  100, 2160,  100, "nclk");  s.lab(2160,  100, "nclk")
s.wire(tga["S"][0], tga["S"][1], tga["S"][0], -40, "ndly");  s.lab(tga["S"][0], -40, "ndly", flip=1)
s.wire(tgb["S"][0], tgb["S"][1], tgb["S"][0], 160, "ndlyb"); s.lab(tgb["S"][0], 160, "ndlyb", flip=1)

# NAND2 (nxor, en -> ngate)
np1 = s.pfet(2500, -140, "XMnand_p1", 4, 0.15, B="VDD", b_tie_s=True)
np2 = s.pfet(2620, -140, "XMnand_p2", 4, 0.15, B="VDD", b_tie_s=True)
nn1 = s.nfet(2540,   60, "XMnand_n1", 4, 0.15, B="VSS")
nn2 = s.nfet(2540,  200, "XMnand_n2", 4, 0.15, B="VSS", b_tie_s=True)
s.wire(np1["S"][0], -340, np1["S"][0], np1["S"][1], "VDD")
s.wire(np2["S"][0], -340, np2["S"][0], np2["S"][1], "VDD")
s.wire(np1["D"][0], np1["D"][1], np1["D"][0], -40, "ngate")
s.wire(np2["D"][0], np2["D"][1], np2["D"][0], -40, "ngate")
s.wire(np1["D"][0], -40, np2["D"][0], -40, "ngate")
s.wire(nn1["D"][0], -40, nn1["D"][0], nn1["D"][1], "ngate")
s.wire(nn1["S"][0], nn1["S"][1], nn2["D"][0], nn2["D"][1], "nmid")
s.wire(nn2["S"][0], nn2["S"][1], nn2["S"][0], 340, "VSS")
s.wire(np1["G"][0], -140, 2450, -140, "nxor"); s.lab(2450, -140, "nxor")
s.wire(np2["G"][0], -140, 2580, -140, "en");   s.lab(2580, -140, "en")
s.wire(nn1["G"][0],   60, 2480,   60, "nxor"); s.lab(2480,   60, "nxor")
s.wire(nn2["G"][0],  200, 2480,  200, "en");   s.lab(2480,  200, "en")

# Output buffer obuf (ngate -> clkout)
op = s.pfet(2820, -100, "XMobuf_p", 8, 0.15, B="VDD", b_tie_s=True)
on = s.nfet(2820,  100, "XMobuf_n", 4, 0.15, B="VSS", b_tie_s=True)
s.wire(op["S"][0], -340, op["S"][0], op["S"][1], "VDD")
s.wire(on["S"][0], on["S"][1], on["S"][0], 340, "VSS")
s.wire(op["D"][0], op["D"][1], on["D"][0], on["D"][1], "clkout")
s.wire(op["D"][0], 0, 2900, 0, "clkout")
s.wire(np2["D"][0], -40, 2740, -40, "ngate")
s.wire(2740, -100, 2740, 100, "ngate")
s.wire(2740, -100, op["G"][0], -100, "ngate")
s.wire(2740,  100, on["G"][0],  100, "ngate")
s.write("analog/clk_doubler/xschem/clk_doubler.sch")
