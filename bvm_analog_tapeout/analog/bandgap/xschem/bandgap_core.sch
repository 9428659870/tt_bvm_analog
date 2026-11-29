v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
N 60 -320 1240 -320 {lab=VDD}
N 60 320 1240 320 {lab=VSS}
N 160 -320 160 -260 {lab=VDD}
N 320 -320 320 -260 {lab=VDD}
N 460 -320 460 -260 {lab=VDD}
N 200 -230 420 -230 {lab=npd}
N 240 -230 240 -160 {lab=npd}
N 160 -160 240 -160 {lab=npd}
N 160 -200 160 160 {lab=npd}
N 160 220 160 320 {lab=VSS}
N 80 190 120 190 {lab=vbias_n}
N 320 -200 320 140 {lab=ve}
N 320 220 320 320 {lab=VSS}
N 460 -200 460 -120 {lab=nx8}
N 460 -60 460 -20 {lab=ve}
N 320 -20 460 -20 {lab=ve}
N 460 -140 560 -140 {lab=nx8}
N 560 -140 560 -120 {lab=nx8}
N 560 -60 560 320 {lab=VSS}
N 320 -20 640 -20 {lab=ve}
N 700 -20 740 -20 {lab=ca_b}
N 820 -20 860 -20 {lab=x}
N 320 100 740 100 {lab=ve}
N 820 100 860 100 {lab=x}
N 860 -160 860 100 {lab=x}
N 860 -160 900 -160 {lab=x}
N 980 -160 1020 -160 {lab=cf_b}
N 1080 -160 1120 -160 {lab=nout}
N 1120 -160 1120 20 {lab=nout}
N 860 0 900 0 {lab=x}
N 840 40 900 40 {lab=vcm}
N 960 -40 960 -80 {lab=VDD}
N 1000 -40 1000 -80 {lab=ota_en}
N 960 80 960 320 {lab=VSS}
N 1000 80 1000 120 {lab=vbias_n}
N 1060 20 1160 20 {lab=nout}
N 1220 20 1260 20 {lab=vref}
N 1220 20 1220 100 {lab=vref}
N 1220 160 1220 320 {lab=VSS}
C {devices/iopin.sym} 60 -320 0 0 {name=p_vdd lab=VDD}
C {devices/iopin.sym} 60 320 0 0 {name=p_vss lab=VSS}
C {devices/ipin.sym} 80 190 0 0 {name=p_vbn lab=vbias_n}
C {devices/ipin.sym} 840 40 0 0 {name=p_vcm lab=vcm}
C {devices/opin.sym} 1260 20 0 0 {name=p_vref lab=vref}
C {sky130_fd_pr/nfet_01v8.sym} 140 190 0 0 {name=XMnref L=4 W=4 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
C {sky130_fd_pr/pfet_01v8.sym} 180 -230 0 1 {name=XMpd L=2 W=5 nf=1 mult=1 model=pfet_01v8 spiceprefix=X}
C {sky130_fd_pr/pfet_01v8.sym} 300 -230 0 0 {name=XMp1 L=2 W=5 nf=1 mult=1 model=pfet_01v8 spiceprefix=X}
C {sky130_fd_pr/pfet_01v8.sym} 440 -230 0 0 {name=XMp7 L=2 W=5 nf=1 mult=7 model=pfet_01v8 spiceprefix=X}
C {sky130_fd_pr/nfet_01v8.sym} 440 -90 0 0 {name=XS8a L=0.15 W=1.25 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
C {sky130_fd_pr/nfet_01v8.sym} 540 -90 0 0 {name=XS8b L=0.15 W=1.25 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
C {sky130_fd_pr/pnp_05v5.sym} 320 180 0 0 {name=XQ1 model=pnp_05v5_W3p40L3p40 spiceprefix=X}
C {sky130_fd_pr/nfet_01v8.sym} 670 -20 1 0 {name=XS1 L=0.15 W=1.25 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
C {sky130_fd_pr/cap_mim_m3_1.sym} 780 -20 1 0 {name=CAc W=5 L=5 MF=4 model=cap_mim_m3_1 spiceprefix=X}
C {sky130_fd_pr/cap_mim_m3_1.sym} 780 100 1 0 {name=CBc W=5 L=5 MF=40 model=cap_mim_m3_1 spiceprefix=X}
C {sky130_fd_pr/cap_mim_m3_1.sym} 940 -160 1 0 {name=CFc W=5 L=5 MF=4 model=cap_mim_m3_1 spiceprefix=X}
C {sky130_fd_pr/nfet_01v8.sym} 1050 -160 1 0 {name=XS6n L=0.15 W=1.25 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
C {sky130_fd_pr/pfet_01v8.sym} 1050 -200 1 0 {name=XS6p L=0.15 W=5 nf=1 mult=1 model=pfet_01v8 spiceprefix=X}
C {sc_ota.sym} 980 20 0 0 {name=Xota}
C {sky130_fd_pr/nfet_01v8.sym} 1190 20 1 0 {name=XS8n L=0.15 W=1.25 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
C {sky130_fd_pr/pfet_01v8.sym} 1190 -20 1 0 {name=XS8p L=0.15 W=5 nf=1 mult=1 model=pfet_01v8 spiceprefix=X}
C {sky130_fd_pr/cap_mim_m3_1.sym} 1220 130 0 0 {name=CHc W=22.17 L=22.17 MF=1 model=cap_mim_m3_1 spiceprefix=X}
C {devices/lab_pin.sym} 960 -80 1 0 {name=l_ota_vdd sig_type=std_logic lab=VDD}
C {devices/ipin.sym} 1000 -80 1 0 {name=p_ota_en lab=ota_en}
C {devices/lab_pin.sym} 1000 120 3 0 {name=l_ota_vbn sig_type=std_logic lab=vbias_n}
