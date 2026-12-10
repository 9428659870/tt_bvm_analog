v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} 0 -340 0 0 {name=p_VDD lab=VDD}
N 0 -340 2860 -340 {lab=VDD}
C {devices/iopin.sym} 0 340 0 0 {name=p_VSS lab=VSS}
N 0 340 2860 340 {lab=VSS}
C {devices/ipin.sym} 0 -100 0 0 {name=p_clkin lab=clkin}
N 0 -100 60 -100 {lab=clkin}
C {devices/lab_pin.sym} 60 -100 0 0 {name=l1 sig_type=std_logic lab=clkin}
C {devices/ipin.sym} 0 0 0 0 {name=p_en lab=en}
N 0 0 60 0 {lab=en}
C {devices/lab_pin.sym} 60 0 0 0 {name=l2 sig_type=std_logic lab=en}
C {devices/ipin.sym} 0 100 0 0 {name=p_vbias_n lab=vbias_n}
N 0 100 60 100 {lab=vbias_n}
C {devices/lab_pin.sym} 60 100 0 0 {name=l3 sig_type=std_logic lab=vbias_n}
C {devices/opin.sym} 2900 0 0 0 {name=p_clkout lab=clkout}
C {sky130_fd_pr/pfet_01v8.sym} 220 -220 0 0 {name=XMps1 L=1 W=2 nf=1 mult=1 model=pfet_01v8 spiceprefix=X}
N 240 -220 260 -220 {lab=VDD}
N 260 -220 260 -250 {lab=VDD}
N 240 -250 260 -250 {lab=VDD}
C {sky130_fd_pr/pfet_01v8.sym} 220 -80 0 0 {name=XMp1 L=0.15 W=2 nf=1 mult=1 model=pfet_01v8 spiceprefix=X}
N 240 -80 260 -80 {lab=VDD}
C {devices/lab_pin.sym} 260 -80 0 1 {name=l4 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/nfet_01v8.sym} 220 80 0 0 {name=XMn1 L=0.15 W=1 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 240 80 260 80 {lab=VSS}
C {devices/lab_pin.sym} 260 80 0 1 {name=l5 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} 220 220 0 0 {name=XMns1 L=1 W=1 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 240 220 260 220 {lab=VSS}
N 260 220 260 250 {lab=VSS}
N 240 250 260 250 {lab=VSS}
C {sky130_fd_pr/cap_mim_m3_1.sym} 380 80 0 0 {name=XCd1 L=4.29 W=4.29 mult=1 model=cap_mim_m3_1 spiceprefix=X}
N 240 -340 240 -250 {lab=VDD}
N 240 -190 240 -110 {lab=np1}
N 240 -50 240 50 {lab=nd1}
N 240 110 240 190 {lab=nn1}
N 240 250 240 340 {lab=VSS}
N 240 0 380 0 {lab=nd1}
N 380 0 380 50 {lab=nd1}
N 380 110 380 340 {lab=VSS}
C {devices/lab_pin.sym} 380 0 0 1 {name=l6 sig_type=std_logic lab=nd1}
N 200 -80 160 -80 {lab=clkin}
N 200 80 160 80 {lab=clkin}
N 160 -80 160 80 {lab=clkin}
N 160 0 140 0 {lab=clkin}
C {devices/lab_pin.sym} 140 0 0 0 {name=l7 sig_type=std_logic lab=clkin}
N 200 -220 160 -220 {lab=vbias_n}
C {devices/lab_pin.sym} 160 -220 0 0 {name=l8 sig_type=std_logic lab=vbias_n}
N 200 220 160 220 {lab=vbias_n}
C {devices/lab_pin.sym} 160 220 0 0 {name=l9 sig_type=std_logic lab=vbias_n}
C {sky130_fd_pr/pfet_01v8.sym} 580 -220 0 0 {name=XMps2 L=1 W=2 nf=1 mult=1 model=pfet_01v8 spiceprefix=X}
N 600 -220 620 -220 {lab=VDD}
N 620 -220 620 -250 {lab=VDD}
N 600 -250 620 -250 {lab=VDD}
C {sky130_fd_pr/pfet_01v8.sym} 580 -80 0 0 {name=XMp2 L=0.15 W=2 nf=1 mult=1 model=pfet_01v8 spiceprefix=X}
N 600 -80 620 -80 {lab=VDD}
C {devices/lab_pin.sym} 620 -80 0 1 {name=l10 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/nfet_01v8.sym} 580 80 0 0 {name=XMn2 L=0.15 W=1 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 600 80 620 80 {lab=VSS}
C {devices/lab_pin.sym} 620 80 0 1 {name=l11 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} 580 220 0 0 {name=XMns2 L=1 W=1 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 600 220 620 220 {lab=VSS}
N 620 220 620 250 {lab=VSS}
N 600 250 620 250 {lab=VSS}
C {sky130_fd_pr/cap_mim_m3_1.sym} 740 80 0 0 {name=XCd2 L=4.29 W=4.29 mult=1 model=cap_mim_m3_1 spiceprefix=X}
N 600 -340 600 -250 {lab=VDD}
N 600 -190 600 -110 {lab=np2}
N 600 -50 600 50 {lab=nd2}
N 600 110 600 190 {lab=nn2}
N 600 250 600 340 {lab=VSS}
N 600 0 740 0 {lab=nd2}
N 740 0 740 50 {lab=nd2}
N 740 110 740 340 {lab=VSS}
C {devices/lab_pin.sym} 740 0 0 1 {name=l12 sig_type=std_logic lab=nd2}
N 560 -80 520 -80 {lab=nd1}
N 560 80 520 80 {lab=nd1}
N 520 -80 520 80 {lab=nd1}
N 520 0 500 0 {lab=nd1}
C {devices/lab_pin.sym} 500 0 0 0 {name=l13 sig_type=std_logic lab=nd1}
N 560 -220 520 -220 {lab=vbias_n}
C {devices/lab_pin.sym} 520 -220 0 0 {name=l14 sig_type=std_logic lab=vbias_n}
N 560 220 520 220 {lab=vbias_n}
C {devices/lab_pin.sym} 520 220 0 0 {name=l15 sig_type=std_logic lab=vbias_n}
C {sky130_fd_pr/pfet_01v8.sym} 940 -220 0 0 {name=XMps3 L=1 W=2 nf=1 mult=1 model=pfet_01v8 spiceprefix=X}
N 960 -220 980 -220 {lab=VDD}
N 980 -220 980 -250 {lab=VDD}
N 960 -250 980 -250 {lab=VDD}
C {sky130_fd_pr/pfet_01v8.sym} 940 -80 0 0 {name=XMp3 L=0.15 W=2 nf=1 mult=1 model=pfet_01v8 spiceprefix=X}
N 960 -80 980 -80 {lab=VDD}
C {devices/lab_pin.sym} 980 -80 0 1 {name=l16 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/nfet_01v8.sym} 940 80 0 0 {name=XMn3 L=0.15 W=1 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 960 80 980 80 {lab=VSS}
C {devices/lab_pin.sym} 980 80 0 1 {name=l17 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} 940 220 0 0 {name=XMns3 L=1 W=1 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 960 220 980 220 {lab=VSS}
N 980 220 980 250 {lab=VSS}
N 960 250 980 250 {lab=VSS}
C {sky130_fd_pr/cap_mim_m3_1.sym} 1100 80 0 0 {name=XCd3 L=4.29 W=4.29 mult=1 model=cap_mim_m3_1 spiceprefix=X}
N 960 -340 960 -250 {lab=VDD}
N 960 -190 960 -110 {lab=np3}
N 960 -50 960 50 {lab=nd3}
N 960 110 960 190 {lab=nn3}
N 960 250 960 340 {lab=VSS}
N 960 0 1100 0 {lab=nd3}
N 1100 0 1100 50 {lab=nd3}
N 1100 110 1100 340 {lab=VSS}
C {devices/lab_pin.sym} 1100 0 0 1 {name=l18 sig_type=std_logic lab=nd3}
N 920 -80 880 -80 {lab=nd2}
N 920 80 880 80 {lab=nd2}
N 880 -80 880 80 {lab=nd2}
N 880 0 860 0 {lab=nd2}
C {devices/lab_pin.sym} 860 0 0 0 {name=l19 sig_type=std_logic lab=nd2}
N 920 -220 880 -220 {lab=vbias_n}
C {devices/lab_pin.sym} 880 -220 0 0 {name=l20 sig_type=std_logic lab=vbias_n}
N 920 220 880 220 {lab=vbias_n}
C {devices/lab_pin.sym} 880 220 0 0 {name=l21 sig_type=std_logic lab=vbias_n}
C {sky130_fd_pr/pfet_01v8.sym} 1300 -220 0 0 {name=XMps4 L=1 W=2 nf=1 mult=1 model=pfet_01v8 spiceprefix=X}
N 1320 -220 1340 -220 {lab=VDD}
N 1340 -220 1340 -250 {lab=VDD}
N 1320 -250 1340 -250 {lab=VDD}
C {sky130_fd_pr/pfet_01v8.sym} 1300 -80 0 0 {name=XMp4 L=0.15 W=2 nf=1 mult=1 model=pfet_01v8 spiceprefix=X}
N 1320 -80 1340 -80 {lab=VDD}
C {devices/lab_pin.sym} 1340 -80 0 1 {name=l22 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/nfet_01v8.sym} 1300 80 0 0 {name=XMn4 L=0.15 W=1 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 1320 80 1340 80 {lab=VSS}
C {devices/lab_pin.sym} 1340 80 0 1 {name=l23 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} 1300 220 0 0 {name=XMns4 L=1 W=1 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 1320 220 1340 220 {lab=VSS}
N 1340 220 1340 250 {lab=VSS}
N 1320 250 1340 250 {lab=VSS}
C {sky130_fd_pr/cap_mim_m3_1.sym} 1460 80 0 0 {name=XCd4 L=4.29 W=4.29 mult=1 model=cap_mim_m3_1 spiceprefix=X}
N 1320 -340 1320 -250 {lab=VDD}
N 1320 -190 1320 -110 {lab=np4}
N 1320 -50 1320 50 {lab=ndly}
N 1320 110 1320 190 {lab=nn4}
N 1320 250 1320 340 {lab=VSS}
N 1320 0 1460 0 {lab=ndly}
N 1460 0 1460 50 {lab=ndly}
N 1460 110 1460 340 {lab=VSS}
C {devices/lab_pin.sym} 1460 0 0 1 {name=l24 sig_type=std_logic lab=ndly}
N 1280 -80 1240 -80 {lab=nd3}
N 1280 80 1240 80 {lab=nd3}
N 1240 -80 1240 80 {lab=nd3}
N 1240 0 1220 0 {lab=nd3}
C {devices/lab_pin.sym} 1220 0 0 0 {name=l25 sig_type=std_logic lab=nd3}
N 1280 -220 1240 -220 {lab=vbias_n}
C {devices/lab_pin.sym} 1240 -220 0 0 {name=l26 sig_type=std_logic lab=vbias_n}
N 1280 220 1240 220 {lab=vbias_n}
C {devices/lab_pin.sym} 1240 220 0 0 {name=l27 sig_type=std_logic lab=vbias_n}
C {sky130_fd_pr/pfet_01v8.sym} 1680 -100 0 0 {name=XMinv1p L=0.15 W=2 nf=1 mult=1 model=pfet_01v8 spiceprefix=X}
N 1700 -100 1720 -100 {lab=VDD}
N 1720 -100 1720 -130 {lab=VDD}
N 1700 -130 1720 -130 {lab=VDD}
C {sky130_fd_pr/nfet_01v8.sym} 1680 100 0 0 {name=XMinv1n L=0.15 W=1 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 1700 100 1720 100 {lab=VSS}
N 1720 100 1720 130 {lab=VSS}
N 1700 130 1720 130 {lab=VSS}
N 1700 -340 1700 -130 {lab=VDD}
N 1700 130 1700 340 {lab=VSS}
N 1700 -70 1700 70 {lab=nclk}
N 1700 0 1740 0 {lab=nclk}
C {devices/lab_pin.sym} 1740 0 0 1 {name=l28 sig_type=std_logic lab=nclk}
N 1660 -100 1620 -100 {lab=clkin}
N 1660 100 1620 100 {lab=clkin}
N 1620 -100 1620 100 {lab=clkin}
N 1620 0 1600 0 {lab=clkin}
C {devices/lab_pin.sym} 1600 0 0 0 {name=l29 sig_type=std_logic lab=clkin}
C {sky130_fd_pr/pfet_01v8.sym} 1940 -100 0 0 {name=XMinv2p L=0.15 W=2 nf=1 mult=1 model=pfet_01v8 spiceprefix=X}
N 1960 -100 1980 -100 {lab=VDD}
N 1980 -100 1980 -130 {lab=VDD}
N 1960 -130 1980 -130 {lab=VDD}
C {sky130_fd_pr/nfet_01v8.sym} 1940 100 0 0 {name=XMinv2n L=0.15 W=1 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 1960 100 1980 100 {lab=VSS}
N 1980 100 1980 130 {lab=VSS}
N 1960 130 1980 130 {lab=VSS}
N 1960 -340 1960 -130 {lab=VDD}
N 1960 130 1960 340 {lab=VSS}
N 1960 -70 1960 70 {lab=ndlyb}
N 1960 0 2000 0 {lab=ndlyb}
C {devices/lab_pin.sym} 2000 0 0 1 {name=l30 sig_type=std_logic lab=ndlyb}
N 1920 -100 1880 -100 {lab=ndly}
N 1920 100 1880 100 {lab=ndly}
N 1880 -100 1880 100 {lab=ndly}
N 1880 0 1860 0 {lab=ndly}
C {devices/lab_pin.sym} 1860 0 0 0 {name=l31 sig_type=std_logic lab=ndly}
C {sky130_fd_pr/nfet_01v8.sym} 2220 -100 0 0 {name=XMtga L=0.15 W=1 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 2240 -100 2260 -100 {lab=VSS}
C {devices/lab_pin.sym} 2260 -100 0 1 {name=l32 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} 2220 100 0 0 {name=XMtgb L=0.15 W=1 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 2240 100 2260 100 {lab=VSS}
C {devices/lab_pin.sym} 2260 100 0 1 {name=l33 sig_type=std_logic lab=VSS}
N 2240 -130 2240 -150 {lab=nxor}
N 2240 -150 2320 -150 {lab=nxor}
N 2320 -150 2320 50 {lab=nxor}
N 2320 50 2240 50 {lab=nxor}
N 2240 50 2240 70 {lab=nxor}
N 2320 0 2360 0 {lab=nxor}
C {devices/lab_pin.sym} 2360 0 0 1 {name=l34 sig_type=std_logic lab=nxor}
N 2200 -100 2160 -100 {lab=clkin}
C {devices/lab_pin.sym} 2160 -100 0 0 {name=l35 sig_type=std_logic lab=clkin}
N 2200 100 2160 100 {lab=nclk}
C {devices/lab_pin.sym} 2160 100 0 0 {name=l36 sig_type=std_logic lab=nclk}
N 2240 -70 2240 -40 {lab=ndly}
C {devices/lab_pin.sym} 2240 -40 0 1 {name=l37 sig_type=std_logic lab=ndly}
N 2240 130 2240 160 {lab=ndlyb}
C {devices/lab_pin.sym} 2240 160 0 1 {name=l38 sig_type=std_logic lab=ndlyb}
C {sky130_fd_pr/pfet_01v8.sym} 2500 -140 0 0 {name=XMnand_p1 L=0.15 W=4 nf=1 mult=1 model=pfet_01v8 spiceprefix=X}
N 2520 -140 2540 -140 {lab=VDD}
N 2540 -140 2540 -170 {lab=VDD}
N 2520 -170 2540 -170 {lab=VDD}
C {sky130_fd_pr/pfet_01v8.sym} 2620 -140 0 0 {name=XMnand_p2 L=0.15 W=4 nf=1 mult=1 model=pfet_01v8 spiceprefix=X}
N 2640 -140 2660 -140 {lab=VDD}
N 2660 -140 2660 -170 {lab=VDD}
N 2640 -170 2660 -170 {lab=VDD}
C {sky130_fd_pr/nfet_01v8.sym} 2540 60 0 0 {name=XMnand_n1 L=0.15 W=4 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 2560 60 2580 60 {lab=VSS}
C {devices/lab_pin.sym} 2580 60 0 1 {name=l39 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} 2540 200 0 0 {name=XMnand_n2 L=0.15 W=4 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 2560 200 2580 200 {lab=VSS}
N 2580 200 2580 230 {lab=VSS}
N 2560 230 2580 230 {lab=VSS}
N 2520 -340 2520 -170 {lab=VDD}
N 2640 -340 2640 -170 {lab=VDD}
N 2520 -110 2520 -40 {lab=ngate}
N 2640 -110 2640 -40 {lab=ngate}
N 2520 -40 2640 -40 {lab=ngate}
N 2560 -40 2560 30 {lab=ngate}
N 2560 90 2560 170 {lab=nmid}
N 2560 230 2560 340 {lab=VSS}
N 2480 -140 2450 -140 {lab=nxor}
C {devices/lab_pin.sym} 2450 -140 0 0 {name=l40 sig_type=std_logic lab=nxor}
N 2600 -140 2580 -140 {lab=en}
C {devices/lab_pin.sym} 2580 -140 0 0 {name=l41 sig_type=std_logic lab=en}
N 2520 60 2480 60 {lab=nxor}
C {devices/lab_pin.sym} 2480 60 0 0 {name=l42 sig_type=std_logic lab=nxor}
N 2520 200 2480 200 {lab=en}
C {devices/lab_pin.sym} 2480 200 0 0 {name=l43 sig_type=std_logic lab=en}
C {sky130_fd_pr/pfet_01v8.sym} 2820 -100 0 0 {name=XMobuf_p L=0.15 W=8 nf=1 mult=1 model=pfet_01v8 spiceprefix=X}
N 2840 -100 2860 -100 {lab=VDD}
N 2860 -100 2860 -130 {lab=VDD}
N 2840 -130 2860 -130 {lab=VDD}
C {sky130_fd_pr/nfet_01v8.sym} 2820 100 0 0 {name=XMobuf_n L=0.15 W=4 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 2840 100 2860 100 {lab=VSS}
N 2860 100 2860 130 {lab=VSS}
N 2840 130 2860 130 {lab=VSS}
N 2840 -340 2840 -130 {lab=VDD}
N 2840 130 2840 340 {lab=VSS}
N 2840 -70 2840 70 {lab=clkout}
N 2840 0 2900 0 {lab=clkout}
N 2640 -40 2740 -40 {lab=ngate}
N 2740 -100 2740 100 {lab=ngate}
N 2740 -100 2800 -100 {lab=ngate}
N 2740 100 2800 100 {lab=ngate}
