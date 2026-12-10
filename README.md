# BVM Mixed-Signal Analog Tile (`tt_um_bvm_mixed_signal_tile`)

[[https://github.com/9428659870/tt_bvm_analog/actions/workflows/gds.yaml/badge.svg]](https://github.com/9428659870/tt_bvm_analog/actions/workflows/gds.yaml)
[[https://github.com/9428659870/tt_bvm_analog/actions/workflows/docs.yaml/badge.svg]](https://github.com/9428659870/tt_bvm_analog/actions/workflows/docs.yaml)

A custom **SKY130A `1x2` mixed-signal analog tile** (`161.00 × 225.76 µm`, `1.8 V` single supply) designed for Tiny Tapeout (`TTSKY26d`) by **Henil, Prachi, and Vrinda** (BVM Engineering College / IC Works).

See [docs/info.md](docs/info.md) for the full Tiny Tapeout datasheet and [bvm_analog_tapeout/](bvm_analog_tapeout/) for the RTL, Xschem schematics, ngspice decks, cocotb/AMS testbenches, and GDS layout scripts.

## Architecture Overview

The tile uses a **3-band mixed-signal floorplan** with `dig_top` in the north half, a grounded `VSS` shield bar (`y = 68.80 µm`) isolating the analog domain, uniform `1.80 µm` `met3` bus pitch, `0.80 µm` power/ground rails and `ua[0]` output trace, tied-off P-tap dummy gates, and unobstructed `met4` team lettering (`HENIL`, `PRACHI`, `VRINDA`).

- **Digital Control Macro (`dig_top`, `161.00 × 110.00 µm`)**: Hardened in LibreLane (zero `met5`) at full tile width with north pins abutting the Tiny Tapeout frame directly. Contains an SPI slave (mode 0, 16-bit frames), 9-register control bank (`0x00`–`0x08`), dual 6/8-bit PWMs (`uo[0]`, `uo[1]`), and a phase sequencer.
- **Taped-Out Analog Subsystem (5 custom SKY130A blocks)**:
  - **`resistor_ref`**: Self-starting voltage & bias reference (`VREF = 0.719 V`, `VBIAS_N = 0.599 V`, `I(VDD) = 2.02 µA`).
  - **`bias_gen`**: 5-bit SPI-trimmable monotonic NMOS current-sink DAC (`56.4 nA/LSB`, codes `0`–`31`).
  - **`out_buf`**: Unity-gain Miller-compensated output buffer (`f_-3dB = 13.09 MHz`, `0.685 mV` 100 mV step error).
  - **`clk_doubler`**: SPI-enabled `2×` clock doubler wired to `dig_top`'s `pwm0_clk` and `dbl_en` (`49.33%` duty cycle, rail-to-rail `0`–`1.8 V`).
  - **`analog_mux`**: Complementary CMOS (`W=4 µm` NMOS + `W=8 µm` PMOS, `3 × cmos_tg2` + `2 × cd_inv`) 4:1 multiplexer routing internal analog nodes to **`ua[0]`** (`ua[1..7]` remain isolated template stubs).

### 4:1 Analog Mux Mapping (`BG_CTRL[1:0]` → `ua[0]`)

| `bg_trim[1:0]` | Selected Node | Extracted-Layout `ua[0]` (`tt`, `1.8 V`, `27 °C`) |
| --- | --- | --- |
| `00` | `out_buf` (buffered `VREF`) | `0.7179 V` (`0.32 mV` offset) |
| `01` | `bias_gen` (`IBIAS` NMOS sink) | `0.58 µV` unloaded (`0.24 V` w/ `100 kΩ` pull-up) |
| `10` | `resistor_ref` (`VREF` direct) | `0.7175 V` (`0.04 mV` mux loss) |
| `11` | `clk_doubler` (`CLK2X`) | `0.000`–`1.800 V` rail-to-rail |

## Pinout Summary

| Pin | Signal | Direction | Description |
| --- | --- | --- | --- |
| `clk` | `clk` | Input | 50 MHz system clock |
| `rst_n` | `rst_n` | Input | Active-low asynchronous reset |
| `ena` | `ena` | Input | Tile enable |
| `uio[0]` | `spi_cs_n` | Input | SPI chip select (active-low) |
| `uio[1]` | `spi_mosi` | Input | SPI MOSI |
| `uio[2]` | `spi_miso` | Output | SPI MISO (`uio_oe[2] = 1`, all other `uio_oe` tied to `VGND`) |
| `uio[3]` | `spi_sck` | Input | SPI clock |
| `uo[0]` | `pwm0_out` | Output | PWM channel 0 output (50% duty at reset; also clocks `clk_doubler`) |
| `uo[1]` | `pwm1_out` | Output | PWM channel 1 output (50% duty at reset) |
| `ua[0]` | `ua[0]` | Analog I/O | Single muxed analog output (`analog_pins: 1`) |

## Verification Summary

| Verification Suite | Scope | Status |
| --- | --- | --- |
| Tiny Tapeout Precheck (`gds.yaml`) | Magic `drc(full) = 0`, 0 antenna, 0 block overlaps, 1 `prBoundary`, KLayout FEOL/BEOL/offgrid, Pin/Power/Analog checks | **Pass** |
| Extracted GDS Wiring & Netgen LVS | All 10 `dig_top` south drops + internal analog buses + per-block Netgen LVS | **16 / 16 Wiring + LVS Clean** |
| SKY130 BSIM4 Block Sims (`ngspice`, `tt / 1.8 V / 27 °C`) | `resistor_ref`, `bias_gen`, `out_buf`, `clk_doubler`, `analog_mux` | **5 / 5 Pass** |
| Full Extracted-Layout Analog Chain (`ngspice`) | `dig_top` south pins → all 5 extracted blocks → `ua[0]` across all 4 mux channels | **Pass** |
| Live `dig_top` RTL SPI ↔ SKY130 BSIM4 Co-Sim (`cocotbext-ams`) | Real Verilog `dig_top` SPI writes driving BSIM4 analog netlist (`0.00 mV` error across `ch0..ch3`) | **1 / 1 Pass** |
| Xschem Schematics (`scripts/gen_clean_xschem.py`) | All 5 analog `.sch` files verified in Xschem netlister | **5 / 5 (0 warnings / 0 errors)** |

## Repository Layout

- `gds/tt_um_bvm_mixed_signal_tile.gds` & `lef/tt_um_bvm_mixed_signal_tile.lef` — Final sign-off GDS and LEF macro.
- `info.yaml` & `docs/info.md` — Tiny Tapeout shuttle metadata and datasheet.
- `src/` & `test/` — Tiny Tapeout wrapper and precheck test harness.
- `bvm_analog_tapeout/` — Full design repository snapshot (RTL, Xschem schematics, ngspice decks, layout scripts, and cocotb/AMS testbenches).
