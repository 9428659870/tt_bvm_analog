"""Extreme-case & stress cocotb verification for bvm_analog_tapeout.

Tests brownouts, async reset mid-flight, exhaustive 32-code bias & 16-code
bandgap trim sweeps, rail-clamping/overvoltage, 0%/100% PWM DAC + 8-bit + 2x
clock mode, rapid analog_mux switching isolation, OTA overdrive, and invalid
SPI writes.
"""

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer

try:
    from spi_bfm import (
        spi_write, spi_read, spi_idle, CLK_PERIOD_NS,
        ADDR_BG_CTRL, ADDR_BIAS_CTRL, ADDR_CLK_CTRL,
        ADDR_PWM0_DUTY, ADDR_PWM0_CTRL, ADDR_PWM1_DUTY, ADDR_STATUS,
    )
except ImportError:
    CLK_PERIOD_NS = 20
    ADDR_BG_CTRL   = 0x00
    ADDR_BIAS_CTRL = 0x01
    ADDR_CLK_CTRL  = 0x02
    ADDR_PWM0_DUTY = 0x03
    ADDR_PWM0_CTRL = 0x04
    ADDR_PWM1_DUTY = 0x05
    ADDR_STATUS    = 0x07

    async def spi_idle(dut):
        dut.spi_cs_n.value = 1
        dut.spi_sck.value = 0
        dut.spi_mosi.value = 0

    async def _spi_transfer(dut, tx_byte):
        rx = 0
        for bit in range(7, -1, -1):
            dut.spi_mosi.value = (tx_byte >> bit) & 1
            await Timer(50, "ns")
            dut.spi_sck.value = 1
            await Timer(50, "ns")
            rx = (rx << 1) | int(dut.spi_miso.value)
            dut.spi_sck.value = 0
        return rx

    async def spi_write(dut, addr, data):
        dut.spi_cs_n.value = 0
        await Timer(50, "ns")
        await _spi_transfer(dut, 0x80 | (addr & 0x7F))
        await _spi_transfer(dut, data & 0xFF)
        await Timer(50, "ns")
        dut.spi_cs_n.value = 1
        await Timer(100, "ns")

    async def spi_read(dut, addr):
        dut.spi_cs_n.value = 0
        await Timer(50, "ns")
        await _spi_transfer(dut, addr & 0x7F)
        val = await _spi_transfer(dut, 0x00)
        await Timer(50, "ns")
        dut.spi_cs_n.value = 1
        await Timer(100, "ns")
        return val


async def _boot(dut):
    cocotb.start_soon(Clock(dut.clk, CLK_PERIOD_NS, "ns").start())
    dut.ena.value = 1
    dut.vdd_ok.value = 1
    dut.mux_sel.value = 0
    dut.buf_override.value = 0
    dut.buf_ext_vin_mv.value = 0
    dut.ota_override_en.value = 0
    dut.ota_vip_mv.value = 900
    dut.ota_vin_mv.value = 900
    dut.rst_n.value = 0
    await spi_idle(dut)
    await Timer(300, "ns")
    dut.rst_n.value = 1
    for _ in range(10):
        await RisingEdge(dut.clk)


@cocotb.test()
async def test_ext_01_vdd_brownout_and_recovery(dut):
    """VDD brownout forces all analog rails safely to 0 and recovers cleanly."""
    await _boot(dut)

    # Program non-default active state
    await spi_write(dut, ADDR_BG_CTRL, 0x8C)    # trim=12 -> 1280 mV
    await spi_write(dut, ADDR_BIAS_CTRL, 0x98)  # trim=24 -> 12000 nA
    await spi_write(dut, ADDR_CLK_CTRL, 0x01)   # dbl_en=1
    await Timer(200, "ns")
    assert int(dut.vref_mv.value) == 1280
    assert int(dut.ibias_na.value) == 12000

    # Inject sudden VDD brownout
    dut.vdd_ok.value = 0
    await Timer(150, "ns")
    assert int(dut.bias_ok.value) == 0
    assert int(dut.nbias_n_mv.value) == 0
    assert int(dut.vref_mv.value) == 0
    assert int(dut.ibias_na.value) == 0
    assert int(dut.vbuf_mv.value) == 0
    assert int(dut.ua0_mv.value) == 0
    assert int(dut.clk2x.value) == 0

    # Restore VDD and verify full recovery to programmed SPI state
    dut.vdd_ok.value = 1
    await Timer(150, "ns")
    assert int(dut.bias_ok.value) == 1
    assert int(dut.vref_mv.value) == 1280
    assert int(dut.ibias_na.value) == 12000
    assert int(dut.ua0_mv.value) == 1280


@cocotb.test()
async def test_ext_02_async_reset_mid_operation(dut):
    """Asynchronous rst_n=0 mid-flight restores safe analog power-on defaults."""
    await _boot(dut)

    # Push all control registers to max extremes
    await spi_write(dut, ADDR_BG_CTRL, 0x8F)    # max trim 15 -> 1310 mV
    await spi_write(dut, ADDR_BIAS_CTRL, 0x9F)  # max trim 31 -> 15500 nA
    await spi_write(dut, ADDR_CLK_CTRL, 0x01)   # doubler ON
    await spi_write(dut, ADDR_PWM0_DUTY, 0xFF)  # max duty
    await Timer(200, "ns")
    assert int(dut.vref_mv.value) == 1310
    assert int(dut.ibias_na.value) == 15500
    assert int(dut.dbl_en.value) == 1

    # Assert async reset
    dut.rst_n.value = 0
    await Timer(200, "ns")
    dut.rst_n.value = 1
    for _ in range(10):
        await RisingEdge(dut.clk)

    # Defaults must be restored: bg_trim=8 (1240 mV), bias_trim=16 (8000 nA), dbl_en=0
    assert int(dut.vref_mv.value) == 1240
    assert int(dut.ibias_na.value) == 8000
    assert int(dut.dbl_en.value) == 0
    assert await spi_read(dut, ADDR_PWM0_DUTY) == 0x80


@cocotb.test()
async def test_ext_03_bias_gen_all_32_codes_exhaustive(dut):
    """Exhaustive 0..31 bias_gen trim sweep is strictly monotonic with exact endpoints."""
    await _boot(dut)

    prev = -1
    for code in range(32):
        await spi_write(dut, ADDR_BIAS_CTRL, 0x80 | code)
        await Timer(80, "ns")
        cur = int(dut.ibias_na.value)
        assert cur == code * 500, f"code {code}: got {cur} nA, expected {code * 500}"
        assert cur > prev, f"non-monotonic at code {code}: {cur} <= {prev}"
        prev = cur

    # Verify max code 31 gated off cleanly when bias_en=0
    await spi_write(dut, ADDR_BIAS_CTRL, 0x1F)
    await Timer(100, "ns")
    assert int(dut.ibias_na.value) == 0
    assert int(dut.ibias_mon_mv.value) == 0


@cocotb.test()
async def test_ext_04_bandgap_all_16_codes_exhaustive(dut):
    """Exhaustive 0..15 bandgap_core trim sweep is strictly monotonic and gates off cleanly."""
    await _boot(dut)

    prev = -1
    for code in range(16):
        await spi_write(dut, ADDR_BG_CTRL, 0x80 | code)
        await Timer(80, "ns")
        vref = int(dut.vref_mv.value)
        want = 1240 + (code - 8) * 10
        assert vref == want, f"bg_trim={code}: got {vref} mV, expected {want} mV"
        assert vref > prev, f"non-monotonic bg_trim at {code}"
        prev = vref

    # Disable bandgap even at max trim code 15
    await spi_write(dut, ADDR_BG_CTRL, 0x0F)
    await Timer(100, "ns")
    assert int(dut.vref_mv.value) == 0
    assert int(dut.vbuf_mv.value) == 0


@cocotb.test()
async def test_ext_05_out_buf_rail_clamping_extremes(dut):
    """out_buf clamps cleanly at 100 mV floor and 1700 mV ceiling under extreme inputs."""
    await _boot(dut)
    dut.buf_override.value = 1

    cases = [
        (0,    100),   # shorted to VGND -> lower headroom clamp
        (50,   100),
        (99,   100),
        (100,  100),   # exact lower linear boundary
        (1700, 1700),  # exact upper linear boundary
        (1701, 1700),
        (1800, 1700),  # rail hit
        (2500, 1700),  # over-voltage stress
    ]
    for vin, want in cases:
        dut.buf_ext_vin_mv.value = vin
        await Timer(50, "ns")
        got = int(dut.vbuf_mv.value)
        assert got == want, f"out_buf vin={vin} mV -> got {got} mV, want {want} mV"


@cocotb.test()
async def test_ext_06_pwm_dac_0_and_100_percent_with_2x_clk(dut):
    """PWM DAC handles 0% and ~100% extremes plus 2x doubled clock mode."""
    await _boot(dut)

    # Enable clk_doubler and route clk2x to PWM0 (bit2=1, bit0=1 -> 0x05)
    await spi_write(dut, ADDR_CLK_CTRL, 0x01)
    await spi_write(dut, ADDR_PWM0_CTRL, 0x05)

    # Extreme 0%: duty = 0x00 -> 0 mV
    await spi_write(dut, ADDR_PWM0_DUTY, 0x00)
    for _ in range(100):
        await RisingEdge(dut.clk)
    assert int(dut.vdac_mv.value) == 0, f"0% PWM gave {int(dut.vdac_mv.value)} mV"

    # Extreme ~100%: duty = 0xFC (63/64 = 98.4% in 6-bit mode -> ~1771 mV)
    await spi_write(dut, ADDR_PWM0_DUTY, 0xFC)
    for _ in range(100):
        await RisingEdge(dut.clk)
    got = int(dut.vdac_mv.value)
    assert got >= 1740, f"max PWM gave {got} mV, expected >= 1740 mV"


@cocotb.test()
async def test_ext_07_analog_mux_rapid_switching_and_isolation(dut):
    """Rapid analog_mux channel hopping has zero crosstalk from unselected channels."""
    await _boot(dut)

    # Park mux on ch0 (VREF = 1240 mV) while slamming PWM0 duty and bias_trim
    dut.mux_sel.value = 0
    await Timer(50, "ns")
    assert int(dut.ua0_mv.value) == 1240

    await spi_write(dut, ADDR_PWM0_DUTY, 0x00)
    await spi_write(dut, ADDR_BIAS_CTRL, 0x9F)
    await Timer(200, "ns")
    assert int(dut.ua0_mv.value) == 1240, "Crosstalk onto ua[0] ch0 from PWM/bias activity!"

    # Rapidly hop across all channel transitions
    for sel in [0, 3, 1, 2, 0, 2, 3, 1, 0]:
        dut.mux_sel.value = sel
        await Timer(20, "ns")
        expected = [
            int(dut.vbuf_mv.value),
            int(dut.ibias_mon_mv.value),
            int(dut.vdac_mv.value),
            int(dut.clk2x_mv.value),
        ][sel]
        assert int(dut.ua0_mv.value) == expected, f"mux sel={sel} mismatch"


@cocotb.test()
async def test_ext_08_sc_ota_extreme_overdrive_and_disabled(dut):
    """sc_ota survives +/-1.8 V rail-to-rail overdrive, +/-1 mV sensitivity, and disable."""
    await _boot(dut)
    dut.ota_override_en.value = 1

    # Full positive overdrive (+1800 mV)
    dut.ota_vip_mv.value = 1800
    dut.ota_vin_mv.value = 0
    await Timer(40, "ns")
    assert int(dut.vota_mv.value) == 1750

    # Full negative overdrive (-1800 mV)
    dut.ota_vip_mv.value = 0
    dut.ota_vin_mv.value = 1800
    await Timer(40, "ns")
    assert int(dut.vota_mv.value) == 50

    # Small-signal +/-1 mV sensitivity (40 dB gain = +/-100 mV around 900 mV)
    dut.ota_vip_mv.value = 901
    dut.ota_vin_mv.value = 900
    await Timer(40, "ns")
    assert int(dut.vota_mv.value) == 1000

    dut.ota_vip_mv.value = 899
    dut.ota_vin_mv.value = 900
    await Timer(40, "ns")
    assert int(dut.vota_mv.value) == 800

    # Disabled OTA returns to high-Z mid-rail (900 mV)
    dut.ota_override_en.value = 0
    await spi_write(dut, ADDR_BG_CTRL, 0x08)  # bg_en=0 -> ota_en=0
    await Timer(100, "ns")
    assert int(dut.vota_mv.value) == 900


@cocotb.test()
async def test_ext_09_invalid_spi_writes_protect_analog(dut):
    """Writes to read-only STATUS and unmapped SPI addresses cannot corrupt analog trims."""
    await _boot(dut)

    before_bg = int(dut.vref_mv.value)
    before_ibias = int(dut.ibias_na.value)

    for bad_addr in [ADDR_STATUS, 0x1F, 0x55, 0x7F]:
        await spi_write(dut, bad_addr, 0xAA)
        await Timer(100, "ns")

    assert int(dut.vref_mv.value) == before_bg, "Invalid SPI write corrupted bandgap!"
    assert int(dut.ibias_na.value) == before_ibias, "Invalid SPI write corrupted bias_gen!"
    assert await spi_read(dut, 0x7F) == 0x00, "Unmapped address must read back 0x00"
