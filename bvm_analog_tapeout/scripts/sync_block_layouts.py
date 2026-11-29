#!/usr/bin/env python3
"""Sync per-block .mag layout cells into analog/<block>/layout/ per constraints.yaml."""
import shutil
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
SRC_DIR = WS / "analog" / "bandgap" / "layout"

BLOCK_FILES = {
    "resistor_ref": ["resistor_ref.mag", "rset_1p2m.mag", "ref_n4_l2.mag", "ref_p8_l2.mag"],
    "bias_gen": [
        "bias_gen.mag", "bg_n4_l2.mag",
        "bg_sw1.mag", "bg_sw2.mag", "bg_sw2_w.mag",
        "bg_sw4.mag", "bg_sw4_w.mag",
        "bg_sw8.mag", "bg_sw8_w.mag",
        "bg_sw16.mag", "bg_sw16_w.mag",
    ],
    "out_buf": [
        "out_buf.mag", "ob_n4_l1.mag", "ob_n16_l1_f4.mag", "ob_xm8.mag",
        "ob_p4_l1.mag", "ob_p20_l0p5_f4.mag", "ob_xm7.mag", "rz_4k.mag", "cc_1p.mag",
    ],
    "clk_doubler": [
        "clk_doubler.mag", "cd_c40f.mag", "cd_p2_l1.mag", "cd_n1_l1.mag",
        "cd_n1_l015.mag", "cd_p2_l015.mag", "cd_starved_inv.mag", "cd_inv.mag",
        "cd_tg2.mag", "cd_p4_l015.mag", "cd_n4_l015.mag", "cd_nand2.mag",
        "cd_p8_l015.mag", "cd_obuf.mag",
    ],
    "analog_mux": ["cd_tg2.mag", "cd_inv.mag"],
    "pwm_dac": ["rdac_2m.mag"],
}


def main() -> None:
    copied = 0
    missing = []
    for block, files in BLOCK_FILES.items():
        dst_dir = WS / "analog" / block / "layout"
        dst_dir.mkdir(parents=True, exist_ok=True)
        for fname in files:
            src = SRC_DIR / fname
            dst = dst_dir / fname
            if src.is_file():
                if src.resolve() != dst.resolve():
                    shutil.copy2(src, dst)
                    copied += 1
            else:
                missing.append(f"{block}/{fname}")
    print(f"Synced {copied} layout .mag files into analog/<block>/layout/ directories.")
    if missing:
        print("Note - not found in analog/bandgap/layout/:", ", ".join(missing))


if __name__ == "__main__":
    main()
