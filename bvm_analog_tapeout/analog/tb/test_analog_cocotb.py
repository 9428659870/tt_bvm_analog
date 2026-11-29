"""Cocotb verification suite for all 8 analog blocks + mixed-signal integration.

Runs against tt_analog_mixed_tb (real dig_top RTL + behavioral analog models)
using the existing project cocotb harness (setup/digital/cocotb/common.mk).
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
    """Start 50 MHz core clock, power up VDD, and release reset."""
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
async def test_01_resistor_ref(dut):
    """resistor_ref asserts bias_ok and generates valid NMOS/PMOS bias rails."""
    await _boot(dut)

    assert int(dut.bias_ok.value) == 1, "bias_ok must assert when vdd_ok=1"
    nbn = int(dut.nbias_n_mv.value)
    nbp = int(dut.nbias_p_mv.value)
    assert 550 <= nbn <= 650, f"nbias_n_mv={nbn} mV outside [550, 650] mV"
    assert 1100 <= nbp <= 1250, f"nbias_p_mv={nbp} mV outside [1100, 1250] mV"

    # Power-down check
    dut.vdd_ok.value = 0
    await Timer(50, "ns")
    assert int(dut.bias_ok.value) == 0, "bias_ok must drop when vdd_ok=0"
    assert int(dut.nbias_n_mv.value) == 0


@cocotb.test()
async def test_02_bias_gen_trim_sweep(dut):
    """bias_gen 5-bit trim via SPI is monotonic and gates cleanly with bias_en."""
    await _boot(dut)

    # Reset default: bias_en=1, bias_trim=16 -> 8000 nA
    assert int(dut.ibias_na.value) == 8000, f"default ibias={int(dut.ibias_na.value)} nA, want 8000"

    prev = -1
    for code in [0, 4, 8, 16, 24, 31]:
        await spi_write(dut, ADDR_BIAS_CTRL, 0x80 | code)
        await Timer(200, "ns")
        cur = int(dut.ibias_na.value)
        assert cur == code * 500, f"trim={code}: got {cur} nA, expected {code * 500} nA"
        assert cur > prev, f"non-monotonic bias_gen at code={code}: {cur} <= {prev}"
        prev = cur

    # Disable bias_gen via SPI (bit7 = 0)
    await spi_write(dut, ADDR_BIAS_CTRL, 0x10)
    await Timer(200, "ns")
    assert int(dut.ibias_na.value) == 0, "ibias must drop to 0 when bias_en=0"


@cocotb.test()
async def test_03_out_buf_tracking(dut):
    """out_buf tracks input voltage with unity gain across operating range."""
    await _boot(dut)
    dut.buf_override.value = 1

    for vin in [400, 600, 900, 1240, 1500]:
        dut.buf_ext_vin_mv.value = vin
        await Timer(100, "ns")
        vout = int(dut.vbuf_mv.value)
        assert abs(vout - vin) <= 2, f"out_buf vin={vin} mV -> vout={vout} mV (>2 mV err)"

    # Clamping check near rails
    dut.buf_ext_vin_mv.value = 1800
    await Timer(50, "ns")
    assert int(dut.vbuf_mv.value) == 1700, "out_buf should clamp at 1700 mV headroom"


@cocotb.test()
async def test_04_clk_doubler_2x(dut):
    """clk_doubler generates 2x input frequency when enabled via SPI."""
    await _boot(dut)

    # Disabled by default
    await Timer(200, "ns")
    assert int(dut.dbl_en.value) == 0
    assert int(dut.clk2x.value) == 0

    # Enable clk_doubler via SPI (ADDR_CLK_CTRL bit0 = 1)
    await spi_write(dut, ADDR_CLK_CTRL, 0x01)
    await Timer(100, "ns")
    assert int(dut.dbl_en.value) == 1

    # Count rising edges of clk2x across 20 rising edges of clk
    edges_2x = 0

    async def count_2x():
        nonlocal edges_2x
        while True:
            await RisingEdge(dut.clk2x)
            edges_2x += 1

    watcher = cocotb.start_soon(count_2x())
    for _ in range(20):
        await RisingEdge(dut.clk)
    watcher.cancel()

    assert 38 <= edges_2x <= 42, f"expected ~40 clk2x edges per 20 clk edges, got {edges_2x}"


@cocotb.test()
async def test_05_pwm_dac_levels(dut):
    """pwm_dac RC filter converts SPI-configured PWM0 duty cycles into DC levels."""
    await _boot(dut)

    # 6-bit PWM default (period = 64 clocks = 1.28 us at 50 MHz)
    cases = [
        (0x40, 450),   # 25% of 1800 mV
        (0x80, 900),   # 50% of 1800 mV
        (0xC0, 1350),  # 75% of 1800 mV
    ]
    for duty_reg, expected_mv in cases:
        await spi_write(dut, ADDR_PWM0_DUTY, duty_reg)
        # Wait > 2 full 64-clock windows for moving-average filter to settle
        for _ in range(160):
            await RisingEdge(dut.clk)
        got_mv = int(dut.vdac_mv.value)
        assert abs(got_mv - expected_mv) <= 35, (
            f"PWM0_DUTY=0x{duty_reg:02X}: vdac={got_mv} mV, expected {expected_mv} +/-35 mV"
        )


@cocotb.test()
async def test_06_analog_mux_all_4_channels(dut):
    """4:1 analog_mux routes all 4 internal analog channels to single pin ua[0]."""
    await _boot(dut)

    # Settle PWM DAC at 50% (900 mV)
    for _ in range(160):
        await RisingEdge(dut.clk)

    # Channel 0: buffered bandgap VREF (1240 mV)
    dut.mux_sel.value = 0
    await Timer(50, "ns")
    assert abs(int(dut.ua0_mv.value) - int(dut.vbuf_mv.value)) <= 1
    assert int(dut.ua0_mv.value) == 1240

    # Channel 1: bias_gen monitor voltage
    dut.mux_sel.value = 1
    await Timer(50, "ns")
    assert abs(int(dut.ua0_mv.value) - int(dut.ibias_mon_mv.value)) <= 1
    assert int(dut.ua0_mv.value) > 500

    # Channel 2: pwm_dac output (~900 mV)
    dut.mux_sel.value = 2
    await Timer(50, "ns")
    assert abs(int(dut.ua0_mv.value) - int(dut.vdac_mv.value)) <= 1
    assert 865 <= int(dut.ua0_mv.value) <= 935

    # Channel 3: clk2x monitor (0 when disabled)
    dut.mux_sel.value = 3
    await Timer(50, "ns")
    assert int(dut.ua0_mv.value) == int(dut.clk2x_mv.value)


@cocotb.test()
async def test_07_sc_ota_gain_and_polarity(dut):
    """sc_ota exhibits high-gain positive/negative swing and clean rail clamping."""
    await _boot(dut)
    dut.ota_override_en.value = 1

    # Zero differential -> mid-rail 900 mV
    dut.ota_vip_mv.value = 900
    dut.ota_vin_mv.value = 900
    await Timer(50, "ns")
    assert int(dut.vota_mv.value) == 900

    # Positive differential (+20 mV) -> saturates high (1750 mV)
    dut.ota_vip_mv.value = 920
    dut.ota_vin_mv.value = 900
    await Timer(50, "ns")
    assert int(dut.vota_mv.value) == 1750

    # Negative differential (-20 mV) -> saturates low (50 mV)
    dut.ota_vip_mv.value = 880
    dut.ota_vin_mv.value = 900
    await Timer(50, "ns")
    assert int(dut.vota_mv.value) == 50


@cocotb.test()
async def test_08_bandgap_core_trim_sweep(dut):
    """bandgap_core hits 1.240 V at trim=8 and trims monotonically via SPI."""
    await _boot(dut)

    # Reset default: bg_en=1, bg_trim=8 -> 1240 mV
    assert int(dut.vref_mv.value) == 1240, f"default vref={int(dut.vref_mv.value)} mV, want 1240"

    prev = 0
    for code in [0, 4, 8, 12, 15]:
        await spi_write(dut, ADDR_BG_CTRL, 0x80 | code)
        await Timer(200, "ns")
        vref = int(dut.vref_mv.value)
        want = 1240 + (code - 8) * 10
        assert vref == want, f"bg_trim={code}: got {vref} mV, want {want} mV"
        assert vref > prev, f"non-monotonic bg_trim at {code}"
        prev = vref

    # Disable bandgap via SPI
    await spi_write(dut, ADDR_BG_CTRL, 0x08)
    await Timer(200, "ns")
    assert int(dut.vref_mv.value) == 0


@cocotb.test()
async def test_09_mixed_signal_end_to_end(dut):
    """Full SPI -> dig_top -> bandgap_core -> out_buf -> analog_mux -> ua[0] path."""
    await _boot(dut)

    # 1. Verify SPI readback of reset defaults
    assert await spi_read(dut, ADDR_BG_CTRL) == 0x88
    assert await spi_read(dut, ADDR_BIAS_CTRL) == 0x90

    # 2. Trim bandgap +20 mV (trim=10 -> 1260 mV) via SPI and observe at ua[0]
    await spi_write(dut, ADDR_BG_CTRL, 0x8A)
    dut.mux_sel.value = 0
    await Timer(300, "ns")
    assert int(dut.ua0_mv.value) == 1260, f"ua[0] expected 1260 mV, got {int(dut.ua0_mv.value)} mV"

    # 3. Switch analog_mux to PWM DAC (ch2), program 75% duty via SPI, verify ua[0]
    await spi_write(dut, ADDR_PWM0_DUTY, 0xC0)
    dut.mux_sel.value = 2
    for _ in range(160):
        await RisingEdge(dut.clk)
    assert abs(int(dut.ua0_mv.value) - 1350) <= 35, (
        f"ua[0] on PWM DAC ch2 expected ~1350 mV, got {int(dut.ua0_mv.value)} mV"
    )
