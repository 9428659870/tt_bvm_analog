v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} 0 -260 0 0 {name=p_VDD lab=VDD}
N 0 -260 1920 -260 {lab=VDD}
C {devices/iopin.sym} 0 220 0 0 {name=p_VSS lab=VSS}
N 0 220 1920 220 {lab=VSS}
C {devices/ipin.sym} 0 100 0 0 {name=p_nbias_in lab=nbias_in}
C {devices/opin.sym} 1960 -140 0 0 {name=p_iout lab=iout}
N 220 -140 1740 -140 {lab=ncom}
N 0 100 60 100 {lab=nbias_in}
N 60 100 60 150 {lab=nbias_in}
N 60 150 1340 150 {lab=nbias_in}
C {sky130_fd_pr/nfet_01v8.sym} 200 -60 0 0 {name=XMsw0 L=0.15 W=4 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 220 -60 240 -60 {lab=VSS}
C {devices/lab_pin.sym} 240 -60 0 1 {name=l1 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} 200 100 0 0 {name=XMm0 L=2 W=4 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 220 100 240 100 {lab=VSS}
N 240 100 240 130 {lab=VSS}
N 220 130 240 130 {lab=VSS}
N 220 -140 220 -90 {lab=ncom}
N 220 -30 220 70 {lab=nd0}
N 220 130 220 220 {lab=VSS}
N 140 150 140 100 {lab=nbias_in}
N 140 100 180 100 {lab=nbias_in}
C {devices/ipin.sym} 100 -60 0 0 {name=p_b0 lab=b0}
N 100 -60 180 -60 {lab=b0}
C {sky130_fd_pr/nfet_01v8.sym} 500 -60 0 0 {name=XMsw1 L=0.15 W=4 nf=1 mult=2 model=nfet_01v8 spiceprefix=X}
N 520 -60 540 -60 {lab=VSS}
C {devices/lab_pin.sym} 540 -60 0 1 {name=l2 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} 500 100 0 0 {name=XMm1 L=2 W=4 nf=1 mult=2 model=nfet_01v8 spiceprefix=X}
N 520 100 540 100 {lab=VSS}
N 540 100 540 130 {lab=VSS}
N 520 130 540 130 {lab=VSS}
N 520 -140 520 -90 {lab=ncom}
N 520 -30 520 70 {lab=nd1}
N 520 130 520 220 {lab=VSS}
N 440 150 440 100 {lab=nbias_in}
N 440 100 480 100 {lab=nbias_in}
C {devices/ipin.sym} 400 -60 0 0 {name=p_b1 lab=b1}
N 400 -60 480 -60 {lab=b1}
C {sky130_fd_pr/nfet_01v8.sym} 800 -60 0 0 {name=XMsw2 L=0.15 W=4 nf=1 mult=4 model=nfet_01v8 spiceprefix=X}
N 820 -60 840 -60 {lab=VSS}
C {devices/lab_pin.sym} 840 -60 0 1 {name=l3 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} 800 100 0 0 {name=XMm2 L=2 W=4 nf=1 mult=4 model=nfet_01v8 spiceprefix=X}
N 820 100 840 100 {lab=VSS}
N 840 100 840 130 {lab=VSS}
N 820 130 840 130 {lab=VSS}
N 820 -140 820 -90 {lab=ncom}
N 820 -30 820 70 {lab=nd2}
N 820 130 820 220 {lab=VSS}
N 740 150 740 100 {lab=nbias_in}
N 740 100 780 100 {lab=nbias_in}
C {devices/ipin.sym} 700 -60 0 0 {name=p_b2 lab=b2}
N 700 -60 780 -60 {lab=b2}
C {sky130_fd_pr/nfet_01v8.sym} 1100 -60 0 0 {name=XMsw3 L=0.15 W=4 nf=1 mult=8 model=nfet_01v8 spiceprefix=X}
N 1120 -60 1140 -60 {lab=VSS}
C {devices/lab_pin.sym} 1140 -60 0 1 {name=l4 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} 1100 100 0 0 {name=XMm3 L=2 W=4 nf=1 mult=8 model=nfet_01v8 spiceprefix=X}
N 1120 100 1140 100 {lab=VSS}
N 1140 100 1140 130 {lab=VSS}
N 1120 130 1140 130 {lab=VSS}
N 1120 -140 1120 -90 {lab=ncom}
N 1120 -30 1120 70 {lab=nd3}
N 1120 130 1120 220 {lab=VSS}
N 1040 150 1040 100 {lab=nbias_in}
N 1040 100 1080 100 {lab=nbias_in}
C {devices/ipin.sym} 1000 -60 0 0 {name=p_b3 lab=b3}
N 1000 -60 1080 -60 {lab=b3}
C {sky130_fd_pr/nfet_01v8.sym} 1400 -60 0 0 {name=XMsw4 L=0.15 W=4 nf=1 mult=16 model=nfet_01v8 spiceprefix=X}
N 1420 -60 1440 -60 {lab=VSS}
C {devices/lab_pin.sym} 1440 -60 0 1 {name=l5 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} 1400 100 0 0 {name=XMm4 L=2 W=4 nf=1 mult=16 model=nfet_01v8 spiceprefix=X}
N 1420 100 1440 100 {lab=VSS}
N 1440 100 1440 130 {lab=VSS}
N 1420 130 1440 130 {lab=VSS}
N 1420 -140 1420 -90 {lab=ncom}
N 1420 -30 1420 70 {lab=nd4}
N 1420 130 1420 220 {lab=VSS}
N 1340 150 1340 100 {lab=nbias_in}
N 1340 100 1380 100 {lab=nbias_in}
C {devices/ipin.sym} 1300 -60 0 0 {name=p_b4 lab=b4}
N 1300 -60 1380 -60 {lab=b4}
C {sky130_fd_pr/nfet_01v8.sym} 1760 -60 0 0 {name=XMen L=0.15 W=4 nf=1 mult=16 model=nfet_01v8 spiceprefix=X}
N 1780 -60 1800 -60 {lab=VSS}
C {devices/lab_pin.sym} 1800 -60 0 1 {name=l6 sig_type=std_logic lab=VSS}
N 1740 -140 1740 -10 {lab=ncom}
N 1740 -10 1780 -10 {lab=ncom}
N 1780 -10 1780 -30 {lab=ncom}
N 1780 -90 1780 -140 {lab=iout}
N 1780 -140 1960 -140 {lab=iout}
C {devices/ipin.sym} 1640 -60 0 0 {name=p_en lab=en}
N 1640 -60 1740 -60 {lab=en}
