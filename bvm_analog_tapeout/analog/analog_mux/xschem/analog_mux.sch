v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} 0 -300 0 0 {name=p_VDD lab=VDD}
N 0 -300 1540 -300 {lab=VDD}
C {devices/iopin.sym} 0 320 0 0 {name=p_VSS lab=VSS}
N 0 320 1540 320 {lab=VSS}
C {devices/ipin.sym} 0 -200 0 0 {name=p_in0_vref lab=in0_vref}
N 0 -200 40 -200 {lab=in0_vref}
C {devices/lab_pin.sym} 40 -200 0 0 {name=l1 sig_type=std_logic lab=in0_vref}
C {devices/ipin.sym} 0 -120 0 0 {name=p_in1_ibias lab=in1_ibias}
N 0 -120 40 -120 {lab=in1_ibias}
C {devices/lab_pin.sym} 40 -120 0 0 {name=l2 sig_type=std_logic lab=in1_ibias}
C {devices/ipin.sym} 0 -40 0 0 {name=p_in2_dac lab=in2_dac}
N 0 -40 40 -40 {lab=in2_dac}
C {devices/lab_pin.sym} 40 -40 0 0 {name=l3 sig_type=std_logic lab=in2_dac}
C {devices/ipin.sym} 0 40 0 0 {name=p_in3_clk2x lab=in3_clk2x}
N 0 40 40 40 {lab=in3_clk2x}
C {devices/lab_pin.sym} 40 40 0 0 {name=l4 sig_type=std_logic lab=in3_clk2x}
C {devices/ipin.sym} 0 120 0 0 {name=p_sel0 lab=sel0}
N 0 120 40 120 {lab=sel0}
C {devices/lab_pin.sym} 40 120 0 0 {name=l5 sig_type=std_logic lab=sel0}
C {devices/ipin.sym} 0 200 0 0 {name=p_sel1 lab=sel1}
N 0 200 40 200 {lab=sel1}
C {devices/lab_pin.sym} 40 200 0 0 {name=l6 sig_type=std_logic lab=sel1}
C {devices/opin.sym} 1580 0 0 0 {name=p_mux_out lab=mux_out}
N 1500 0 1580 0 {lab=mux_out}
C {sky130_fd_pr/pfet_01v8.sym} 240 -140 0 0 {name=XMinv0p L=0.15 W=2 nf=1 mult=1 model=pfet_01v8 spiceprefix=X}
N 260 -140 280 -140 {lab=VDD}
N 280 -140 280 -170 {lab=VDD}
N 260 -170 280 -170 {lab=VDD}
C {sky130_fd_pr/nfet_01v8.sym} 240 140 0 0 {name=XMinv0n L=0.15 W=1 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 260 140 280 140 {lab=VSS}
N 280 140 280 170 {lab=VSS}
N 260 170 280 170 {lab=VSS}
N 260 -300 260 -170 {lab=VDD}
N 260 170 260 320 {lab=VSS}
N 260 -110 260 110 {lab=sel0_n}
N 260 0 300 0 {lab=sel0_n}
C {devices/lab_pin.sym} 300 0 0 1 {name=l7 sig_type=std_logic lab=sel0_n}
N 220 -140 180 -140 {lab=sel0}
N 220 140 180 140 {lab=sel0}
N 180 -140 180 140 {lab=sel0}
N 180 0 160 0 {lab=sel0}
C {devices/lab_pin.sym} 160 0 0 0 {name=l8 sig_type=std_logic lab=sel0}
C {sky130_fd_pr/pfet_01v8.sym} 500 -140 0 0 {name=XMinv1p L=0.15 W=2 nf=1 mult=1 model=pfet_01v8 spiceprefix=X}
N 520 -140 540 -140 {lab=VDD}
N 540 -140 540 -170 {lab=VDD}
N 520 -170 540 -170 {lab=VDD}
C {sky130_fd_pr/nfet_01v8.sym} 500 140 0 0 {name=XMinv1n L=0.15 W=1 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 520 140 540 140 {lab=VSS}
N 540 140 540 170 {lab=VSS}
N 520 170 540 170 {lab=VSS}
N 520 -300 520 -170 {lab=VDD}
N 520 170 520 320 {lab=VSS}
N 520 -110 520 110 {lab=sel1_n}
N 520 0 560 0 {lab=sel1_n}
C {devices/lab_pin.sym} 560 0 0 1 {name=l9 sig_type=std_logic lab=sel1_n}
N 480 -140 440 -140 {lab=sel1}
N 480 140 440 140 {lab=sel1}
N 440 -140 440 140 {lab=sel1}
N 440 0 420 0 {lab=sel1}
C {devices/lab_pin.sym} 420 0 0 0 {name=l10 sig_type=std_logic lab=sel1}
C {sky130_fd_pr/pfet_01v8.sym} 800 -220 0 0 {name=XMtg0p L=0.15 W=8 nf=1 mult=1 model=pfet_01v8 spiceprefix=X}
N 820 -220 840 -220 {lab=VDD}
C {devices/lab_pin.sym} 840 -220 0 1 {name=l11 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/nfet_01v8.sym} 800 -100 0 0 {name=XMtg0n L=0.15 W=4 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 820 -100 840 -100 {lab=VSS}
C {devices/lab_pin.sym} 840 -100 0 1 {name=l12 sig_type=std_logic lab=VSS}
N 820 -190 820 -130 {lab=mid0}
N 820 -160 870 -160 {lab=mid0}
C {devices/lab_pin.sym} 870 -160 0 1 {name=l13 sig_type=std_logic lab=mid0}
N 820 -250 820 -260 {lab=in0_vref}
N 820 -260 720 -260 {lab=in0_vref}
N 720 -260 720 -60 {lab=in0_vref}
N 720 -60 820 -60 {lab=in0_vref}
N 820 -60 820 -70 {lab=in0_vref}
C {devices/lab_pin.sym} 720 -160 0 0 {name=l14 sig_type=std_logic lab=in0_vref}
N 780 -220 750 -220 {lab=sel0}
C {devices/lab_pin.sym} 750 -220 0 0 {name=l15 sig_type=std_logic lab=sel0}
N 780 -100 750 -100 {lab=sel0_n}
C {devices/lab_pin.sym} 750 -100 0 0 {name=l16 sig_type=std_logic lab=sel0_n}
C {sky130_fd_pr/pfet_01v8.sym} 1100 -220 0 0 {name=XMtg1p L=0.15 W=8 nf=1 mult=1 model=pfet_01v8 spiceprefix=X}
N 1120 -220 1140 -220 {lab=VDD}
C {devices/lab_pin.sym} 1140 -220 0 1 {name=l17 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/nfet_01v8.sym} 1100 -100 0 0 {name=XMtg1n L=0.15 W=4 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 1120 -100 1140 -100 {lab=VSS}
C {devices/lab_pin.sym} 1140 -100 0 1 {name=l18 sig_type=std_logic lab=VSS}
N 1120 -190 1120 -130 {lab=mid0}
N 1120 -160 1170 -160 {lab=mid0}
C {devices/lab_pin.sym} 1170 -160 0 1 {name=l19 sig_type=std_logic lab=mid0}
N 1120 -250 1120 -260 {lab=in1_ibias}
N 1120 -260 1020 -260 {lab=in1_ibias}
N 1020 -260 1020 -60 {lab=in1_ibias}
N 1020 -60 1120 -60 {lab=in1_ibias}
N 1120 -60 1120 -70 {lab=in1_ibias}
C {devices/lab_pin.sym} 1020 -160 0 0 {name=l20 sig_type=std_logic lab=in1_ibias}
N 1080 -220 1050 -220 {lab=sel0_n}
C {devices/lab_pin.sym} 1050 -220 0 0 {name=l21 sig_type=std_logic lab=sel0_n}
N 1080 -100 1050 -100 {lab=sel0}
C {devices/lab_pin.sym} 1050 -100 0 0 {name=l22 sig_type=std_logic lab=sel0}
C {sky130_fd_pr/pfet_01v8.sym} 800 80 0 0 {name=XMtg2p L=0.15 W=8 nf=1 mult=1 model=pfet_01v8 spiceprefix=X}
N 820 80 840 80 {lab=VDD}
C {devices/lab_pin.sym} 840 80 0 1 {name=l23 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/nfet_01v8.sym} 800 200 0 0 {name=XMtg2n L=0.15 W=4 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 820 200 840 200 {lab=VSS}
C {devices/lab_pin.sym} 840 200 0 1 {name=l24 sig_type=std_logic lab=VSS}
N 820 110 820 170 {lab=mid1}
N 820 140 870 140 {lab=mid1}
C {devices/lab_pin.sym} 870 140 0 1 {name=l25 sig_type=std_logic lab=mid1}
N 820 50 820 40 {lab=in2_dac}
N 820 40 720 40 {lab=in2_dac}
N 720 40 720 240 {lab=in2_dac}
N 720 240 820 240 {lab=in2_dac}
N 820 240 820 230 {lab=in2_dac}
C {devices/lab_pin.sym} 720 140 0 0 {name=l26 sig_type=std_logic lab=in2_dac}
N 780 80 750 80 {lab=sel0}
C {devices/lab_pin.sym} 750 80 0 0 {name=l27 sig_type=std_logic lab=sel0}
N 780 200 750 200 {lab=sel0_n}
C {devices/lab_pin.sym} 750 200 0 0 {name=l28 sig_type=std_logic lab=sel0_n}
C {sky130_fd_pr/pfet_01v8.sym} 1100 80 0 0 {name=XMtg3p L=0.15 W=8 nf=1 mult=1 model=pfet_01v8 spiceprefix=X}
N 1120 80 1140 80 {lab=VDD}
C {devices/lab_pin.sym} 1140 80 0 1 {name=l29 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/nfet_01v8.sym} 1100 200 0 0 {name=XMtg3n L=0.15 W=4 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 1120 200 1140 200 {lab=VSS}
C {devices/lab_pin.sym} 1140 200 0 1 {name=l30 sig_type=std_logic lab=VSS}
N 1120 110 1120 170 {lab=mid1}
N 1120 140 1170 140 {lab=mid1}
C {devices/lab_pin.sym} 1170 140 0 1 {name=l31 sig_type=std_logic lab=mid1}
N 1120 50 1120 40 {lab=in3_clk2x}
N 1120 40 1020 40 {lab=in3_clk2x}
N 1020 40 1020 240 {lab=in3_clk2x}
N 1020 240 1120 240 {lab=in3_clk2x}
N 1120 240 1120 230 {lab=in3_clk2x}
C {devices/lab_pin.sym} 1020 140 0 0 {name=l32 sig_type=std_logic lab=in3_clk2x}
N 1080 80 1050 80 {lab=sel0_n}
C {devices/lab_pin.sym} 1050 80 0 0 {name=l33 sig_type=std_logic lab=sel0_n}
N 1080 200 1050 200 {lab=sel0}
C {devices/lab_pin.sym} 1050 200 0 0 {name=l34 sig_type=std_logic lab=sel0}
C {sky130_fd_pr/pfet_01v8.sym} 1420 -220 0 0 {name=XMtg4p L=0.15 W=8 nf=1 mult=1 model=pfet_01v8 spiceprefix=X}
N 1440 -220 1460 -220 {lab=VDD}
C {devices/lab_pin.sym} 1460 -220 0 1 {name=l35 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/nfet_01v8.sym} 1420 -100 0 0 {name=XMtg4n L=0.15 W=4 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 1440 -100 1460 -100 {lab=VSS}
C {devices/lab_pin.sym} 1460 -100 0 1 {name=l36 sig_type=std_logic lab=VSS}
N 1440 -190 1440 -130 {lab=mux_out}
N 1440 -160 1490 -160 {lab=mux_out}
C {devices/lab_pin.sym} 1490 -160 0 1 {name=l37 sig_type=std_logic lab=mux_out}
N 1440 -250 1440 -260 {lab=mid0}
N 1440 -260 1340 -260 {lab=mid0}
N 1340 -260 1340 -60 {lab=mid0}
N 1340 -60 1440 -60 {lab=mid0}
N 1440 -60 1440 -70 {lab=mid0}
C {devices/lab_pin.sym} 1340 -160 0 0 {name=l38 sig_type=std_logic lab=mid0}
N 1400 -220 1370 -220 {lab=sel1}
C {devices/lab_pin.sym} 1370 -220 0 0 {name=l39 sig_type=std_logic lab=sel1}
N 1400 -100 1370 -100 {lab=sel1_n}
C {devices/lab_pin.sym} 1370 -100 0 0 {name=l40 sig_type=std_logic lab=sel1_n}
C {sky130_fd_pr/pfet_01v8.sym} 1420 80 0 0 {name=XMtg5p L=0.15 W=8 nf=1 mult=1 model=pfet_01v8 spiceprefix=X}
N 1440 80 1460 80 {lab=VDD}
C {devices/lab_pin.sym} 1460 80 0 1 {name=l41 sig_type=std_logic lab=VDD}
C {sky130_fd_pr/nfet_01v8.sym} 1420 200 0 0 {name=XMtg5n L=0.15 W=4 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 1440 200 1460 200 {lab=VSS}
C {devices/lab_pin.sym} 1460 200 0 1 {name=l42 sig_type=std_logic lab=VSS}
N 1440 110 1440 170 {lab=mux_out}
N 1440 140 1490 140 {lab=mux_out}
C {devices/lab_pin.sym} 1490 140 0 1 {name=l43 sig_type=std_logic lab=mux_out}
N 1440 50 1440 40 {lab=mid1}
N 1440 40 1340 40 {lab=mid1}
N 1340 40 1340 240 {lab=mid1}
N 1340 240 1440 240 {lab=mid1}
N 1440 240 1440 230 {lab=mid1}
C {devices/lab_pin.sym} 1340 140 0 0 {name=l44 sig_type=std_logic lab=mid1}
N 1400 80 1370 80 {lab=sel1_n}
C {devices/lab_pin.sym} 1370 80 0 0 {name=l45 sig_type=std_logic lab=sel1_n}
N 1400 200 1370 200 {lab=sel1}
C {devices/lab_pin.sym} 1370 200 0 0 {name=l46 sig_type=std_logic lab=sel1}
N 1490 -160 1500 -160 {lab=mux_out}
N 1490 140 1500 140 {lab=mux_out}
N 1500 -160 1500 140 {lab=mux_out}
