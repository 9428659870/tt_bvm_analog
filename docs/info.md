## How it works

A single SPI register bank controls every block on this `1x2` mixed-signal tile (`161.00 × 225.76 µm`, `1.8 V` single supply, SKY130A).

The digital macro (`dig_top`, `161.00 × 110.00 µm`) sits in the north half of the tile and contains an SPI slave (mode 0, 16-bit frames), a 9-register control bank (`0x00`–`0x08`), two 6/8-bit PWM generators (`uo[0]`, `uo[1]`), and a phase sequencer.

The analog subsystem occupies the south half of the tile beneath a grounded `VSS` shield bar and contains five custom blocks:

- **`resistor_ref`**: Self-starting resistor-divider voltage and bias reference (`VREF ≈ 0.718 V`, `VBIAS_N ≈ 0.600 V`, `~2.0 µA`).
- **`bias_gen`**: 5-bit SPI-trimmable monotonic NMOS current-sink bias generator (`~56.4 nA/LSB`, codes `0`–`31`).
- **`out_buf`**: Unity-gain Miller-compensated output buffer (`f_-3dB ≈ 13.1 MHz`) buffering `VREF`.
- **`clk_doubler`**: SPI-enabled `2×` clock doubler driven by `pwm0_clk` (`~49.3%` output duty cycle, rail-to-rail `0`–`1.8 V`).
- **`analog_mux`**: Complementary CMOS (`W=4 µm` NMOS + `W=8 µm` PMOS) 4:1 transmission-gate multiplexer routing the selected internal analog node to the single active analog pin **`ua[0]`**.

### SPI frame

`CS_N` (`uio[0]`) low, 16 clocks on `SCK` (`uio[3]`), MSB first:

| Bits | Field |
| --- | --- |
| `[15]` | R/W (`1` = read, `0` = write) |
| `[14:8]` | Register address |
| `[7:0]` | Data |

### Register map

| Addr | Name | Bits | Reset |
| --- | --- | --- | --- |
| `0x00` | `BG_CTRL` | `[7]` `bg_en`, `[3:0]` `bg_trim` (`[1:0]` selects `analog_mux` channel) | `0x88` |
| `0x01` | `BIAS_CTRL` | `[7]` `bias_en`, `[4:0]` `bias_trim` | `0x90` |
| `0x02` | `CLK_CTRL` | `[0]` `dbl_en` | `0x00` |
| `0x03` | `PWM0_DUTY` | `[7:0]` `duty` | `0x80` |
| `0x04` | `PWM0_CTRL` | `[0]` `en`, `[1]` `width`, `[2]` `clk_sel` | `0x01` |
| `0x05` | `PWM1_DUTY` | `[7:0]` `duty` | `0x80` |
| `0x06` | `PWM1_CTRL` | `[0]` `en`, `[1]` `width`, `[2]` `clk_sel` | `0x01` |
| `0x07` | `STATUS` | `[0]` `bg_ok`, `[1]` `bg_valid` (read-only) | — |
| `0x08` | `BG_SEQ` | `[2:0]` `div_sel`, `[3]` `burst`, `[7:4]` `hold_exp` | `0x04` |

### Analog Mux Channel Map (`ua[0]`)

Selected via `BG_CTRL[1:0]` (`bg_trim[1:0]` at address `0x00`):

| `BG_CTRL[1:0]` | Routed Signal | Expected on `ua[0]` (typ, `1.8 V`) |
| --- | --- | --- |
| `00` | `out_buf` (buffered `VREF`) | `~0.718 V` |
| `01` | `bias_gen` (`IBIAS` NMOS sink) | `~0 V` unloaded; `~0.24 V`–`1.69 V` with external `100 kΩ` pull-up to `1.8 V` depending on `bias_trim[4:0]` |
| `10` | `resistor_ref` (`VREF` direct) | `~0.718 V` |
| `11` | `clk_doubler` (`CLK2X`) | `0`–`1.8 V` rail-to-rail `2×` clock when `CLK_CTRL[0] = 1` |

## How to test

Bring-up order matters. Prove the digital path first before sweeping the analog mux.

1. Hold `rst_n` low, then release. With no SPI traffic, both `uo[0]` and `uo[1]` output a 50% duty square wave.
2. Write `0x40` to `PWM0_DUTY` (`0x03`). `uo[0]` moves to 25% duty while `uo[1]` stays at 50%.
3. Read `PWM0_DUTY` (`0x03`) back over SPI and verify it returns `0x40`.
4. Probe **`ua[0]`** with a high-impedance voltmeter or oscilloscope:
   - Write `0x80` to `BG_CTRL` (`0x00`, mux `00`): measure buffered `VREF` (`~0.718 V`).
   - Write `0x82` to `BG_CTRL` (`0x00`, mux `10`): measure direct `VREF` (`~0.718 V`).
   - Write `0x81` to `BG_CTRL` (`0x00`, mux `01`) with an external pull-up resistor (e.g. `100 kΩ` to `1.8 V`) on `ua[0]` and sweep `BIAS_CTRL[4:0]` (`0x01`) with bit 7 set (`0x80`–`0x9F`) to observe the 5-bit monotonic current steps (`~56.4 nA/LSB`).
   - Write `0x01` to `CLK_CTRL` (`0x02`) and `0x83` to `BG_CTRL` (`0x00`, mux `11`): observe the rail-to-rail `2×` clock on `ua[0]`.

Keep SPI `SCK` below ~5 MHz: it is oversampled by the 50 MHz core clock through a 3-stage synchroniser.

## External hardware

An SPI master (any microcontroller) and a high-impedance voltmeter or oscilloscope on `ua[0]`. To characterize the `bias_gen` NMOS current sink on mux channel `01`, attach an external pull-up resistor (e.g. `100 kΩ` to `1.8 V`) or SMU to `ua[0]`.
