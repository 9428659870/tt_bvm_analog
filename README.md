# BVM Mixed-Signal Analog Tile (`tt_um_bvm_mixed_signal_tile`)

[gds](https://www.google.com/search?q=https://github.com/9428659870/tt_bvm_analog/actions/workflows/gds.yaml)
[docs](https://www.google.com/search?q=https://github.com/9428659870/tt_bvm_analog/actions/workflows/docs.yaml)

A custom **SKY130A `1x2` mixed-signal analog tile** (`161.00 × 225.76 µm`, `1.8 V` single supply) designed for Tiny Tapeout by **Henil, Prachi, and Vrinda** (BVM Engineering College).

See [docs/info.md](https://www.google.com/search?q=docs/info.md) for the full Tiny Tapeout datasheet and [bvm\_analog\_tapeout/](https://www.google.com/search?q=bvm_analog_tapeout/) for the complete RTL, Xschem schematics, ngspice decks, cocotb testbenches, and layout scripts.

## Architecture Overview

- **Digital Control Macro (`dig_top`, `161.00 × 110.00 µm`)**: Hardened in LibreLane (zero `met5`) at full tile width with north pins abutting the Tiny Tapeout frame directly. Contains an SPI slave, 9-register control bank (`0x00`–`0x08`), dual 6/8-bit PWMs (`pwm0_out`, `pwm1_out`), and a switched-capacitor bandgap phase sequencer (`phi1`, `phi2`, `cap`, `ota_en`, `i8_en`).
- **Analog Subsystem**:
  - `resistor_ref`: Self-starting bias reference asserting `bias_ok` into `dig_top`.
  - `bias_gen`: 5-bit SPI-trimmable current bias generator (`0`–`31` codes).
  - `bandgap_core` + `sc_ota`: Switched-capacitor bandgap reference with 4-bit SPI trim (`bg_trim[3:0]`).
  - `out_buf`: Unity-gain Miller-compensated output buffer driving the pad load (`500 Ω` series + `5 pF`).
  - `clk_doubler`: SPI-enabled `2×` clock doubler selectable for `pwm0` / `pwm1`.
  - `analog_mux`: Transmission-gate multiplexer routing internal analog test nodes to the single active analog pin **`ua[0]`** (`ua[1..7]` remain unconnected template stubs).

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
| `uo[0]` | `pwm0_out` | Output | PWM channel 0 output (50% duty at reset) |
| `uo[1]` | `pwm1_out` | Output | PWM channel 1 output (50% duty at reset) |
| `ua[0]` | `ua[0]` | Analog I/O | Single muxed analog output (`analog_pins: 1`) |

## Verification Summary

| Verification Suite | Scope | Status |
| --- | --- | --- |
| Tiny Tapeout Precheck (`gds.yaml`) | Magic `drc(full)`, KLayout FEOL/BEOL/offgrid, Pin, Boundary, Power, Layer, Analog pin, Verilog syntax | **Pass** |
| Mixed-Signal Cocotb (`analog/tb/test_analog_cocotb.py`) | Real `dig_top` RTL + all 8 analog blocks + SPI-to-`ua[0]` path | **9 / 9 Pass** |
| Extreme Stress Cocotb (`analog/tb/test_analog_extremes.py`) | VDD brownout/recovery, async reset, all 32 bias & 16 bandgap codes, rail clamps, 0%/100% PWM + 2× clock, mux isolation, OTA overdrive, invalid SPI | **9 / 9 Pass** |
| SKY130 Nominal SPICE Cocotb (`analog/tb/test_analog_spice.py`) | All 8 SKY130 transistor-level `ngspice` testbenches (`tt / 1.8 V / 27 °C`) | **8 / 8 Pass** |
| SKY130 Extreme PVT Cocotb (`analog/tb/test_analog_pvt_extremes.py`) | Extreme corners (`ss / 1.62 V / -40 °C` and `ff / 1.98 V / +125 °C`) across `resistor_ref`, `bias_gen`, `out_buf`, `clk_doubler`, `analog_mux` | **10 / 10 Pass** |

## Running the Analog Cocotb Suite Locally

```bash
cd bvm_analog_tapeout
# Fast mixed-signal nominal + extreme stress suites (< 3 s)
make -C analog/tb
make -C analog/tb extremes

# Full SKY130 transistor-level SPICE + extreme PVT suites
make -C analog/tb all-analog
make -C analog/tb pvt-extremes
```

## Repository Layout

- `gds/` & `lef/` — Final `1x2` macro GDSII and LEF (`tt_um_bvm_mixed_signal_tile`)
- `src/project.v` — Tiny Tapeout top-level blackbox Verilog wrapper
- `info.yaml` & `docs/info.md` — Tiny Tapeout project metadata and datasheet
- `bvm_analog_tapeout/` — Full design workspace (RTL, Xschem `.sch`/`.sym`, SPICE decks, cocotb testbenches, and `scripts/gen_tile.py`)
