"""Tapeout Sign-Off Co-Simulation: Extreme dig_top <-> Analog Coordination Suite.

Verifies real dig_top RTL (spi_slave, reg_bank, pwm0/1, bg_seq rev2, 2-FF
bias_ok synchronizer) operating in closed-loop coordination with all 8 analog
blocks and the 4:1 analog_mux (sel[1:0] = bg_trim[1:0] -> ua[0]) under extreme
tapeout scenarios.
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
    CLK_PERIOD_NS  = 20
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

ADDR_PWM1_CTRL = 0x06
ADDR_BG_SEQ    = 0x08


async def _boot(dut, vdd_up=True):
    cocotb.start_soon(Clock(dut.clk, CLK_PERIOD_NS, "ns").start())
    dut.ena.value = 1
    dut.vdd_ok.value = 1 if vdd_up else 0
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


async def _bg_seq_safety_monitor(dut, state):
    """Continuously enforces bg_seq rev2 safety invariants on every clock edge."""
    prev_cap = 0
    prev_phi2 = 0
    while True:
        await RisingEdge(dut.clk)
        p1 = int(dut.phi1.value)
        p2 = int(dut.phi2.value)
        cp = int(dut.cap.value)
        state["cycles"] += 1
        if p1 and p2:
            state["overlap_errors"] += 1
        # rev2 rule: cap must never fall on the same clock edge as phi2
        if (prev_cap == 1 and cp == 0) and (prev_phi2 == 1 and p2 == 0):
            state["cap_phi2_edge_errors"] += 1
        if p1:
            state["saw_phi1"] = True
        if p2:
            state["saw_phi2"] = True
        if cp:
            state["saw_cap"] = True
        prev_cap, prev_phi2 = cp, p2


async def _gds_4to1_mux_bridge(dut):
    """Mirrors the physical GDS 4:1 analog_mux wiring: sel[1:0] = bg_trim[1:0]."""
    while True:
        await RisingEdge(dut.clk)
        dut.mux_sel.value = int(dut.bg_trim.value) & 0x3


@cocotb.test()
async def test_signoff_01_cold_boot_bg_seq_and_status_handshake(dut):
    """Cold start: VDD ramp -> bias_ok 2-FF sync -> bg_seq rev2 invariants -> STATUS=0x03."""
    await _boot(dut, vdd_up=False)

    # While VDD is off, bias_ok=0 -> STATUS bit0 (bg_ok_combined) must be 0
    assert int(dut.bias_ok.value) == 0
    assert (await spi_read(dut, ADDR_STATUS) & 0x01) == 0

    # Set fastest sequencer slot (div_sel=0 -> 16 clocks/slot) for thorough phase coverage
    await spi_write(dut, ADDR_BG_CTRL, 0x08)
    await spi_write(dut, ADDR_BG_SEQ, 0x00)
    await spi_write(dut, ADDR_BG_CTRL, 0x88)

    # Power up analog VDD rail
    dut.vdd_ok.value = 1

    mon_state = {"cycles": 0, "overlap_errors": 0, "cap_phi2_edge_errors": 0,
                 "saw_phi1": False, "saw_phi2": False, "saw_cap": False}
    mon = cocotb.start_soon(_bg_seq_safety_monitor(dut, mon_state))

    # Run enough cycles for bg_seq to complete startup updates & assert bg_valid
    for _ in range(400):
        await RisingEdge(dut.clk)
    mon.cancel()

    assert mon_state["overlap_errors"] == 0, f"phi1/phi2 overlap detected: {mon_state}"
    assert mon_state["cap_phi2_edge_errors"] == 0, f"bg_seq rev2 violation: cap & phi2 fell together"
    assert mon_state["saw_phi1"] and mon_state["saw_phi2"] and mon_state["saw_cap"], (
        f"bg_seq did not cycle all phases: {mon_state}"
    )

    status = await spi_read(dut, ADDR_STATUS)
    assert status == 0x03, f"Expected STATUS=0x03 (bg_valid=1, bg_ok_combined=1), got 0x{status:02X}"
    assert int(dut.ua0_mv.value) == 1240


@cocotb.test()
async def test_signoff_02_dig_top_spi_controls_4to1_mux_to_ua0(dut):
    """Exact GDS 4:1 mux coordination: SPI bg_trim[1:0] selects all 4 analog channels on ua[0]."""
    await _boot(dut)
    bridge = cocotb.start_soon(_gds_4to1_mux_bridge(dut))

    # Configure distinct, recognizable analog values on all 4 channels via SPI
    await spi_write(dut, ADDR_BIAS_CTRL, 0x94)   # bias_en=1, trim=20 -> ibias_mon > 700 mV
    await spi_write(dut, ADDR_PWM0_DUTY, 0xC0)   # 75% duty -> ~1350 mV
    await spi_write(dut, ADDR_CLK_CTRL, 0x01)    # clk_doubler ON
    for _ in range(160):
        await RisingEdge(dut.clk)

    # ch0: bg_trim = 0b1000 (8, sel=00) -> buffered VREF = 1240 mV
    await spi_write(dut, ADDR_BG_CTRL, 0x88)
    for _ in range(5):
        await RisingEdge(dut.clk)
    assert int(dut.ua0_mv.value) == int(dut.vbuf_mv.value) == 1240

    # ch1: bg_trim = 0b1001 (9, sel=01) -> bias_gen monitor
    await spi_write(dut, ADDR_BG_CTRL, 0x89)
    for _ in range(5):
        await RisingEdge(dut.clk)
    assert int(dut.ua0_mv.value) == int(dut.ibias_mon_mv.value)
    assert int(dut.ua0_mv.value) > 700

    # ch2: bg_trim = 0b1010 (10, sel=10) -> pwm_dac (~1350 mV)
    await spi_write(dut, ADDR_BG_CTRL, 0x8A)
    for _ in range(5):
        await RisingEdge(dut.clk)
    assert abs(int(dut.ua0_mv.value) - 1350) <= 35

    # ch3: bg_trim = 0b1011 (11, sel=11) -> clk2x toggling on ua[0]
    await spi_write(dut, ADDR_BG_CTRL, 0x8B)
    saw_high, saw_low = False, False
    for _ in range(20):
        await Timer(5, "ns")
        v = int(dut.ua0_mv.value)
        if v >= 1600:
            saw_high = True
        if v == 0:
            saw_low = True
    assert saw_high and saw_low, "ch3 (clk2x) did not toggle cleanly at ua[0]"

    bridge.cancel()


@cocotb.test()
async def test_signoff_03_live_clock_doubler_and_8bit_pwm_coordination(dut):
    """Live clock-domain switch: enable clk2x, switch PWM0/1 to 2x & 8-bit mode, then switch back."""
    await _boot(dut)

    # Enable clk_doubler and switch BOTH PWM0 (8-bit, 2x) and PWM1 (6-bit, 2x)
    await spi_write(dut, ADDR_CLK_CTRL, 0x01)
    await spi_write(dut, ADDR_PWM0_CTRL, 0x07)   # en=1, width=1 (8-bit), clk_sel=1 (clk2x)
    await spi_write(dut, ADDR_PWM1_CTRL, 0x05)   # en=1, width=0 (6-bit), clk_sel=1 (clk2x)

    # Sweep PWM0 duty 0% -> 50% -> 100%
    await spi_write(dut, ADDR_PWM0_DUTY, 0x00)
    for _ in range(180):
        await RisingEdge(dut.clk)
    assert int(dut.vdac_mv.value) == 0

    await spi_write(dut, ADDR_PWM0_DUTY, 0xFF)
    for _ in range(180):
        await RisingEdge(dut.clk)
    assert int(dut.vdac_mv.value) >= 1740

    # Switch cleanly back to 50 MHz core clock and 6-bit 50% duty, disable clk_doubler
    await spi_write(dut, ADDR_PWM0_CTRL, 0x01)
    await spi_write(dut, ADDR_PWM1_CTRL, 0x01)
    await spi_write(dut, ADDR_CLK_CTRL, 0x00)
    await spi_write(dut, ADDR_PWM0_DUTY, 0x80)
    for _ in range(160):
        await RisingEdge(dut.clk)
    assert abs(int(dut.vdac_mv.value) - 900) <= 35
    assert int(dut.clk2x.value) == 0


@cocotb.test()
async def test_signoff_04_brownout_during_active_sequencer_and_recovery(dut):
    """VDD brownout mid-sequencer clears bg_ok_combined via 2-FF sync and recovers cleanly."""
    await _boot(dut)
    await spi_write(dut, ADDR_BG_CTRL, 0x08)
    await spi_write(dut, ADDR_BG_SEQ, 0x00)
    await spi_write(dut, ADDR_BG_CTRL, 0x88)
    await spi_write(dut, ADDR_BG_CTRL, 0x8C)    # trim=12 -> 1280 mV
    await spi_write(dut, ADDR_BIAS_CTRL, 0x9A)  # trim=26 -> 13000 nA

    for _ in range(300):
        await RisingEdge(dut.clk)
    assert await spi_read(dut, ADDR_STATUS) == 0x03

    # Inject sudden analog VDD brownout while dig_top stays clocked
    dut.vdd_ok.value = 0
    for _ in range(6):
        await RisingEdge(dut.clk)

    assert int(dut.bias_ok.value) == 0
    assert int(dut.bg_ok_combined.value) == 0
    assert (await spi_read(dut, ADDR_STATUS) & 0x01) == 0
    assert int(dut.vref_mv.value) == 0
    assert int(dut.ibias_na.value) == 0

    # Restore VDD -> 2-FF synchronizer must re-assert bg_ok_combined & analog outputs
    dut.vdd_ok.value = 1
    for _ in range(6):
        await RisingEdge(dut.clk)

    assert int(dut.bg_ok_combined.value) == 1
    assert await spi_read(dut, ADDR_STATUS) == 0x03
    assert int(dut.vref_mv.value) == 1280
    assert int(dut.ibias_na.value) == 13000


@cocotb.test()
async def test_signoff_05_async_reset_mid_spi_byte_recovery(dut):
    """Async rst_n=0 mid-SPI-byte leaves SPI slave unlocked and restores safe analog defaults."""
    await _boot(dut)
    await spi_write(dut, ADDR_BG_CTRL, 0x8F)    # max trim 15
    await spi_write(dut, ADDR_BIAS_CTRL, 0x9F)  # max trim 31

    # Start a partial SPI transaction (4 SCK pulses), then yank rst_n=0 mid-byte!
    dut.spi_cs_n.value = 0
    for _ in range(4):
        dut.spi_mosi.value = 1
        await Timer(50, "ns")
        dut.spi_sck.value = 1
        await Timer(50, "ns")
        dut.spi_sck.value = 0

    dut.rst_n.value = 0
    await Timer(200, "ns")
    await spi_idle(dut)
    dut.rst_n.value = 1
    for _ in range(10):
        await RisingEdge(dut.clk)

    # Must be back at safe defaults and immediately accept new SPI transactions
    assert int(dut.vref_mv.value) == 1240
    assert int(dut.ibias_na.value) == 8000
    assert await spi_read(dut, ADDR_BG_CTRL) == 0x88

    await spi_write(dut, ADDR_BIAS_CTRL, 0x8A)  # trim=10 -> 5000 nA
    await Timer(100, "ns")
    assert int(dut.ibias_na.value) == 5000


@cocotb.test()
async def test_signoff_06_shuttle_ena_gating_and_resume(dut):
    """Tiny Tapeout ena=0 gates off bg_seq & PWMs while preserving SPI config; ena=1 resumes."""
    await _boot(dut)
    await spi_write(dut, ADDR_BG_CTRL, 0x08)
    await spi_write(dut, ADDR_BG_SEQ, 0x00)
    await spi_write(dut, ADDR_BG_CTRL, 0x88)
    await spi_write(dut, ADDR_PWM0_DUTY, 0x40)  # 25% duty
    for _ in range(250):
        await RisingEdge(dut.clk)
    assert int(dut.bg_valid.value) == 1

    # Deselect tile on Tiny Tapeout shuttle (ena = 0)
    dut.ena.value = 0
    for _ in range(10):
        await RisingEdge(dut.clk)
    assert int(dut.bg_valid.value) == 0
    assert int(dut.phi1.value) == 0 and int(dut.phi2.value) == 0
    assert int(dut.pwm0_out.value) == 0 and int(dut.pwm1_out.value) == 0

    # Re-select tile (ena = 1): PWM0_DUTY must still be 0x40 and bg_seq must re-lock
    dut.ena.value = 1
    assert await spi_read(dut, ADDR_PWM0_DUTY) == 0x40
    for _ in range(250):
        await RisingEdge(dut.clk)
    assert int(dut.bg_valid.value) == 1
    assert abs(int(dut.vdac_mv.value) - 450) <= 35


@cocotb.test()
async def test_signoff_07_max_simultaneous_switching_stress(dut):
    """Worst-case simultaneous switching: burst bg_seq + clk2x + dual PWMs + rapid SPI + mux hopping."""
    await _boot(dut)
    bridge = cocotb.start_soon(_gds_4to1_mux_bridge(dut))

    # Max activity across all digital + analog blocks simultaneously
    await spi_write(dut, ADDR_BG_SEQ, 0x08)      # div_sel=0, burst=1
    await spi_write(dut, ADDR_CLK_CTRL, 0x01)    # clk2x ON
    await spi_write(dut, ADDR_PWM0_CTRL, 0x05)   # PWM0 on clk2x
    await spi_write(dut, ADDR_PWM1_CTRL, 0x05)   # PWM1 on clk2x

    mon_state = {"cycles": 0, "overlap_errors": 0, "cap_phi2_edge_errors": 0,
                 "saw_phi1": False, "saw_phi2": False, "saw_cap": False}
    mon = cocotb.start_soon(_bg_seq_safety_monitor(dut, mon_state))

    # Hammer SPI writes & readbacks while switching mux channels & bias trims
    for step in range(8):
        bg_val = 0x80 | ((step * 3) & 0x0F)
        bias_val = 0x80 | ((step * 4 + 3) & 0x1F)
        duty_val = (step * 32) & 0xFF
        await spi_write(dut, ADDR_BG_CTRL, bg_val)
        await spi_write(dut, ADDR_BIAS_CTRL, bias_val)
        await spi_write(dut, ADDR_PWM0_DUTY, duty_val)
        assert await spi_read(dut, ADDR_BG_CTRL) == bg_val
        assert await spi_read(dut, ADDR_BIAS_CTRL) == bias_val
        assert await spi_read(dut, ADDR_PWM0_DUTY) == duty_val

    mon.cancel()
    bridge.cancel()

    assert mon_state["overlap_errors"] == 0, "phi1/phi2 overlap under max switching!"
    assert mon_state["cap_phi2_edge_errors"] == 0, "cap/phi2 edge violation under max switching!"


@cocotb.test()
async def test_signoff_08_end_to_end_silicon_bringup_sequence(dut):
    """Full lab silicon bring-up sequence through SPI and single bonded analog pin ua[0]."""
    await _boot(dut)
    bridge = cocotb.start_soon(_gds_4to1_mux_bridge(dut))

    # Step 1: Verify SPI & sequencer lock
    await spi_write(dut, ADDR_BG_CTRL, 0x08)
    await spi_write(dut, ADDR_BG_SEQ, 0x00)
    await spi_write(dut, ADDR_BG_CTRL, 0x88)
    for _ in range(250):
        await RisingEdge(dut.clk)
    assert await spi_read(dut, ADDR_STATUS) == 0x03

    # Step 2: Trim bias_gen via SPI and observe monotonic ramp on ua[0] (ch1)
    await spi_write(dut, ADDR_BG_CTRL, 0x89)  # sel=01 -> bias_gen monitor
    prev_v = -1
    for code in [4, 12, 20, 28]:
        await spi_write(dut, ADDR_BIAS_CTRL, 0x80 | code)
        for _ in range(5):
            await RisingEdge(dut.clk)
        v = int(dut.ua0_mv.value)
        assert v > prev_v, f"ua[0] ch1 not monotonic at bias code {code}: {v} <= {prev_v}"
        prev_v = v

    # Step 3: Measure trimmed VREF on ua[0] (ch0)
    await spi_write(dut, ADDR_BG_CTRL, 0x88)  # trim=8, sel=00 -> VREF
    for _ in range(5):
        await RisingEdge(dut.clk)
    assert int(dut.ua0_mv.value) == 1240

    # Step 4: Measure PWM DAC 50% level on ua[0] (ch2)
    await spi_write(dut, ADDR_PWM0_DUTY, 0x80)
    await spi_write(dut, ADDR_BG_CTRL, 0x8A)  # sel=10 -> PWM DAC
    for _ in range(160):
        await RisingEdge(dut.clk)
    assert abs(int(dut.ua0_mv.value) - 900) <= 35

    bridge.cancel()
