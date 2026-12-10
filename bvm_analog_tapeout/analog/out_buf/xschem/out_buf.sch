v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} 0 -240 0 0 {name=p_VDD lab=VDD}
N 0 -240 1280 -240 {lab=VDD}
C {devices/iopin.sym} 0 280 0 0 {name=p_VSS lab=VSS}
N 0 280 1280 280 {lab=VSS}
C {devices/ipin.sym} 0 40 0 0 {name=p_vin lab=vin}
C {devices/ipin.sym} 0 180 0 0 {name=p_vbias_n lab=vbias_n}
C {devices/opin.sym} 1320 0 0 0 {name=p_vout lab=vout}
C {sky130_fd_pr/pfet_01v8.sym} 220 -120 0 0 {name=XM3 L=1 W=4 nf=1 mult=1 model=pfet_01v8 spiceprefix=X}
N 240 -120 260 -120 {lab=VDD}
N 260 -120 260 -150 {lab=VDD}
N 240 -150 260 -150 {lab=VDD}
C {sky130_fd_pr/pfet_01v8.sym} 520 -120 0 0 {name=XM4 L=1 W=4 nf=1 mult=1 model=pfet_01v8 spiceprefix=X}
N 540 -120 560 -120 {lab=VDD}
N 560 -120 560 -150 {lab=VDD}
N 540 -150 560 -150 {lab=VDD}
C {sky130_fd_pr/nfet_01v8.sym} 220 40 0 0 {name=XM1 L=1 W=4 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 240 40 260 40 {lab=VSS}
C {devices/lab_pin.sym} 260 40 0 1 {name=l1 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} 520 40 0 0 {name=XM2 L=1 W=4 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 540 40 560 40 {lab=VSS}
C {devices/lab_pin.sym} 560 40 0 1 {name=l2 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} 360 180 0 0 {name=XMtail L=1 W=4 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 380 180 400 180 {lab=VSS}
N 400 180 400 210 {lab=VSS}
N 380 210 400 210 {lab=VSS}
C {sky130_fd_pr/res_high_po_0p35.sym} 760 -40 0 0 {name=XRz L=4.38 W=0.35 mult=1 model=res_high_po_0p35 spiceprefix=X}
N 740 -40 720 -40 {lab=VSS}
C {devices/lab_pin.sym} 720 -40 0 0 {name=l3 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/cap_mim_m3_1.sym} 920 -40 0 0 {name=XCc L=22.17 W=22.17 mult=1 model=cap_mim_m3_1 spiceprefix=X}
C {sky130_fd_pr/pfet_01v8.sym} 1140 -120 0 0 {name=XM7 L=0.5 W=20 nf=4 mult=1 model=pfet_01v8 spiceprefix=X}
N 1160 -120 1180 -120 {lab=VDD}
N 1180 -120 1180 -150 {lab=VDD}
N 1160 -150 1180 -150 {lab=VDD}
C {sky130_fd_pr/nfet_01v8.sym} 1140 140 0 0 {name=XM8 L=1 W=16 nf=4 mult=1 model=nfet_01v8 spiceprefix=X}
N 1160 140 1180 140 {lab=VSS}
N 1180 140 1180 170 {lab=VSS}
N 1160 170 1180 170 {lab=VSS}
N 240 -240 240 -150 {lab=VDD}
N 540 -240 540 -150 {lab=VDD}
N 1160 -240 1160 -150 {lab=VDD}
N 380 210 380 280 {lab=VSS}
N 1160 170 1160 280 {lab=VSS}
N 240 -90 240 10 {lab=n1}
N 200 -120 140 -120 {lab=n1}
N 140 -120 140 -40 {lab=n1}
N 140 -40 240 -40 {lab=n1}
N 200 -120 500 -120 {lab=n1}
N 540 -90 540 10 {lab=n2}
N 540 -40 680 -40 {lab=n2}
N 680 -40 680 -120 {lab=n2}
N 680 -120 1120 -120 {lab=n2}
N 760 -120 760 -70 {lab=n2}
N 760 -10 760 20 {lab=nz}
N 760 20 920 20 {lab=nz}
N 920 20 920 -10 {lab=nz}
N 920 -70 920 -90 {lab=vout}
N 920 -90 1020 -90 {lab=vout}
N 1020 -90 1020 0 {lab=vout}
N 1020 0 1320 0 {lab=vout}
N 1160 -90 1160 110 {lab=vout}
N 200 40 140 40 {lab=vout}
C {devices/lab_pin.sym} 140 40 0 0 {name=l4 sig_type=std_logic lab=vout}
N 240 70 240 110 {lab=ntail}
N 540 70 540 110 {lab=ntail}
N 240 110 540 110 {lab=ntail}
N 380 110 380 150 {lab=ntail}
N 0 40 60 40 {lab=vin}
C {devices/lab_pin.sym} 60 40 0 0 {name=l5 sig_type=std_logic lab=vin}
N 500 40 440 40 {lab=vin}
C {devices/lab_pin.sym} 440 40 0 0 {name=l6 sig_type=std_logic lab=vin}
N 0 180 280 180 {lab=vbias_n}
N 280 180 340 180 {lab=vbias_n}
N 280 180 280 230 {lab=vbias_n}
N 280 230 1040 230 {lab=vbias_n}
N 1040 230 1040 140 {lab=vbias_n}
N 1040 140 1120 140 {lab=vbias_n}
