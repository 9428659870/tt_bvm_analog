"""Cocotb wrapper running all 8 SKY130 transistor-level ngspice testbenches in batch mode."""
import os
import subprocess
from pathlib import Path
import cocotb
from cocotb.triggers import Timer

WS = Path(__file__).resolve().parents[2]
DEFAULT_PDK = Path.home() / ".ciel/ciel/sky130/versions/792ef67037d74c8c51811eab3ce23cf793491296"
LOGDIR = WS / "obj" / "cocotb_spice"


def _run_spice(name: str, rel_tb: str) -> None:
    tb_path = WS / rel_tb
    assert tb_path.is_file(), f"Missing SPICE testbench: {tb_path}"

    LOGDIR.mkdir(parents=True, exist_ok=True)
    log_path = LOGDIR / f"{name}.log"
    pdk_root = os.environ.get("PDK_ROOT", str(DEFAULT_PDK))

    # Expand $PDK_ROOT into a temporary batch deck in the same folder so relative .include paths work
    tmp_deck = tb_path.parent / f".cocotb_batch_{tb_path.name}"
    raw = tb_path.read_text(encoding="utf-8", errors="replace")
    tmp_deck.write_text(raw.replace("$PDK_ROOT", pdk_root).replace("${PDK_ROOT}", pdk_root), encoding="utf-8")

    try:
        res = subprocess.run(
            ["ngspice", "-b", tmp_deck.name],
            cwd=str(tb_path.parent),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=120,
        )
    finally:
        tmp_deck.unlink(missing_ok=True)

    log_path.write_text(res.stdout, encoding="utf-8")
    err_lines = [
        ln for ln in res.stdout.splitlines()
        if "error:" in ln.lower() or "simulation aborted" in ln.lower() or "fail:" in ln.lower()
    ]
    assert res.returncode == 0 and not err_lines, (
        f"ngspice {name} failed (rc={res.returncode}). See {log_path}. "
        f"First errors: {err_lines[:3]}"
    )


@cocotb.test()
async def test_spice_resistor_ref(dut):
    await Timer(1, "ns")
    _run_spice("resistor_ref", "analog/bandgap/fallback/spice/tb_resistor_ref.spice")


@cocotb.test()
async def test_spice_bias_gen(dut):
    await Timer(1, "ns")
    _run_spice("bias_gen", "analog/bias_gen/spice/tb_bias_gen.spice")


@cocotb.test()
async def test_spice_out_buf(dut):
    await Timer(1, "ns")
    _run_spice("out_buf", "analog/out_buf/spice/tb_out_buf.spice")


@cocotb.test()
async def test_spice_clk_doubler(dut):
    await Timer(1, "ns")
    _run_spice("clk_doubler", "analog/clk_doubler/spice/tb_clk_doubler.spice")


@cocotb.test()
async def test_spice_pwm_dac(dut):
    await Timer(1, "ns")
    _run_spice("pwm_dac", "analog/pwm_dac/spice/tb_pwm_dac.spice")


@cocotb.test()
async def test_spice_analog_mux(dut):
    await Timer(1, "ns")
    _run_spice("analog_mux", "analog/analog_mux/spice/tb_analog_mux.spice")


@cocotb.test()
async def test_spice_sc_ota(dut):
    await Timer(1, "ns")
    _run_spice("sc_ota", "analog/bandgap/spice/tb_sc_ota.spice")


@cocotb.test()
async def test_spice_bandgap_core(dut):
    await Timer(1, "ns")
    _run_spice("bandgap_core", "analog/bandgap/spice/tb_bg_core.spice")
