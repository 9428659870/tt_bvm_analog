v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} 0 -200 0 0 {name=p_VDD lab=VDD}
N 0 -200 620 -200 {lab=VDD}
C {devices/iopin.sym} 0 200 0 0 {name=p_VSS lab=VSS}
N 0 200 620 200 {lab=VSS}
C {devices/opin.sym} 660 -20 0 0 {name=p_iout_p lab=iout_p}
C {devices/opin.sym} 660 60 0 0 {name=p_iout_n lab=iout_n}
C {sky130_fd_pr/res_xhigh_po_0p69.sym} 200 -100 0 0 {name=XRset L=414.01 W=0.69 mult=1 model=res_xhigh_po_0p69 spiceprefix=X}
N 180 -100 160 -100 {lab=VSS}
C {devices/lab_pin.sym} 160 -100 0 0 {name=l1 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} 180 100 0 0 {name=XMN L=2 W=4 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 200 100 220 100 {lab=VSS}
N 220 100 220 130 {lab=VSS}
N 200 130 220 130 {lab=VSS}
C {sky130_fd_pr/pfet_01v8.sym} 460 -100 0 0 {name=XMP L=2 W=8 nf=1 mult=1 model=pfet_01v8 spiceprefix=X}
N 480 -100 500 -100 {lab=VDD}
N 500 -100 500 -130 {lab=VDD}
N 480 -130 500 -130 {lab=VDD}
C {sky130_fd_pr/nfet_01v8.sym} 460 100 0 0 {name=XMNm L=2 W=4 nf=1 mult=1 model=nfet_01v8 spiceprefix=X}
N 480 100 500 100 {lab=VSS}
N 500 100 500 130 {lab=VSS}
N 480 130 500 130 {lab=VSS}
N 200 -200 200 -130 {lab=VDD}
N 200 -70 200 70 {lab=iout_n}
N 200 130 200 200 {lab=VSS}
N 160 100 100 100 {lab=iout_n}
N 100 100 100 20 {lab=iout_n}
N 100 20 200 20 {lab=iout_n}
N 200 20 380 20 {lab=iout_n}
N 380 20 380 100 {lab=iout_n}
N 380 100 440 100 {lab=iout_n}
N 380 60 660 60 {lab=iout_n}
N 480 -200 480 -130 {lab=VDD}
N 480 -70 480 70 {lab=iout_p}
N 480 130 480 200 {lab=VSS}
N 440 -100 380 -100 {lab=iout_p}
N 380 -100 380 -20 {lab=iout_p}
N 380 -20 480 -20 {lab=iout_p}
N 480 -20 660 -20 {lab=iout_p}
