"""SKY130 extreme PVT corner transistor-level cocotb tests.

Runs real ngspice BSIM4 simulations of key analog blocks at the two extreme
corners:
  - SS_COLD_LOWV : corner=ss, VDD=1.62 V (-10%), T=-40 C
  - FF_HOT_HIGHV : corner=ff, VDD=1.98 V (+10%), T=+125 C
"""

import os
import re
import subprocess
from pathlib import Path
import cocotb
from cocotb.triggers import Timer

WS = Path(__file__).resolve().parents[2]
DEFAULT_PDK = Path.home() / ".ciel/ciel/sky130/versions/792ef67037d74c8c51811eab3ce23cf793491296"
LOGDIR = WS / "obj" / "cocotb_spice_pvt"


def _run_pvt_corner(name: str, rel_tb: str, corner: str, vdd: float, temp_c: int) -> None:
    tb_path = WS / rel_tb
    assert tb_path.is_file(), f"Missing SPICE testbench: {tb_path}"

    LOGDIR.mkdir(parents=True, exist_ok=True)
    tag = f"{name}_{corner}_v{int(round(vdd * 100))}_t{temp_c}"
    log_path = LOGDIR / f"{tag}.log"
    pdk_root = os.environ.get("PDK_ROOT", str(DEFAULT_PDK))

    raw = tb_path.read_text(encoding="utf-8", errors="replace")
    txt = raw.replace("$PDK_ROOT", pdk_root).replace("${PDK_ROOT}", pdk_root)

    # Swap SKY130 process corner (tt -> ss / ff) and inject .temp
    txt = re.sub(
        r"(sky130\.lib\.spice\s+)tt\b",
        rf"\g<1>{corner}\n.temp {temp_c}",
        txt,
        count=1,
    )

    # Scale VDD supply & digital stimulus levels to the corner VDD
    vdd_s = f"{vdd:.2f}"
    txt = re.sub(r"(\.param\s+VDD_V\s*=\s*)1\.8\b", rf"\g<1>{vdd_s}", txt)
    txt = re.sub(r"(Vdd\s+VDD\s+0\s+)1\.8\b", rf"\g<1>{vdd_s}", txt)
    txt = re.sub(r"(Ven\s+en\s+0\s+)1\.8\b", rf"\g<1>{vdd_s}", txt)
    txt = txt.replace("PULSE(0 1.8 ", f"PULSE(0 {vdd_s} ")
    txt = txt.replace("* 1.8", f"* {vdd_s}")
    txt = txt.replace("/ 1.8", f"/ {vdd_s}")

    # Keep analog_mux select & channel 3 inside the corner VDD rail
    if name == "analog_mux":
        txt = txt.replace(" 1.8", f" {vdd_s}")
        if vdd < 1.7:
            txt = txt.replace("1.650", "1.450")

    tmp_deck = tb_path.parent / f".cocotb_pvt_{tag}.spice"
    tmp_deck.write_text(txt, encoding="utf-8")

    try:
        res = subprocess.run(
            ["ngspice", "-b", tmp_deck.name],
            cwd=str(tb_path.parent),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=150,
        )
    finally:
        tmp_deck.unlink(missing_ok=True)

    log_path.write_text(res.stdout, encoding="utf-8")
    err_lines = [
        ln for ln in res.stdout.splitlines()
        if "error:" in ln.lower() or "simulation aborted" in ln.lower() or "fail:" in ln.lower()
    ]
    assert res.returncode == 0 and not err_lines, (
        f"PVT {tag} failed (rc={res.returncode}). See {log_path}. "
        f"First errors: {err_lines[:3]}"
    )


@cocotb.test()
async def test_pvt_01_resistor_ref_ss_cold_lowv(dut):
    await Timer(1, "ns")
    _run_pvt_corner("resistor_ref", "analog/bandgap/fallback/spice/tb_resistor_ref.spice", "ss", 1.62, -40)


@cocotb.test()
async def test_pvt_02_resistor_ref_ff_hot_highv(dut):
    await Timer(1, "ns")
    _run_pvt_corner("resistor_ref", "analog/bandgap/fallback/spice/tb_resistor_ref.spice", "ff", 1.98, 125)


@cocotb.test()
async def test_pvt_03_bias_gen_ss_cold_lowv(dut):
    await Timer(1, "ns")
    _run_pvt_corner("bias_gen", "analog/bias_gen/spice/tb_bias_gen.spice", "ss", 1.62, -40)


@cocotb.test()
async def test_pvt_04_bias_gen_ff_hot_highv(dut):
    await Timer(1, "ns")
    _run_pvt_corner("bias_gen", "analog/bias_gen/spice/tb_bias_gen.spice", "ff", 1.98, 125)


@cocotb.test()
async def test_pvt_05_out_buf_ss_cold_lowv(dut):
    await Timer(1, "ns")
    _run_pvt_corner("out_buf", "analog/out_buf/spice/tb_out_buf.spice", "ss", 1.62, -40)


@cocotb.test()
async def test_pvt_06_out_buf_ff_hot_highv(dut):
    await Timer(1, "ns")
    _run_pvt_corner("out_buf", "analog/out_buf/spice/tb_out_buf.spice", "ff", 1.98, 125)


@cocotb.test()
async def test_pvt_07_clk_doubler_ss_cold_lowv(dut):
    await Timer(1, "ns")
    _run_pvt_corner("clk_doubler", "analog/clk_doubler/spice/tb_clk_doubler.spice", "ss", 1.62, -40)


@cocotb.test()
async def test_pvt_08_clk_doubler_ff_hot_highv(dut):
    await Timer(1, "ns")
    _run_pvt_corner("clk_doubler", "analog/clk_doubler/spice/tb_clk_doubler.spice", "ff", 1.98, 125)


@cocotb.test()
async def test_pvt_09_analog_mux_ss_cold_lowv(dut):
    await Timer(1, "ns")
    _run_pvt_corner("analog_mux", "analog/analog_mux/spice/tb_analog_mux.spice", "ss", 1.62, -40)


@cocotb.test()
async def test_pvt_10_analog_mux_ff_hot_highv(dut):
    await Timer(1, "ns")
    _run_pvt_corner("analog_mux", "analog/analog_mux/spice/tb_analog_mux.spice", "ff", 1.98, 125)
