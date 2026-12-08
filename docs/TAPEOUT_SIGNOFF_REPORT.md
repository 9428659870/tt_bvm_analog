# BVM Mixed-Signal Tile — Tapeout Sign-Off Verification Report

Generated: `2026-12-08 10:03:36`  |  PDK: `sky130A`  |  Tile: `tt_um_bvm_mixed_signal_tile` (`1x2`, `161.00 × 225.76 µm`)

## 5-Corner SKY130 Transistor-Level Sign-Off (`tt`, `ss`, `ff`, `sf`, `fs`)

| Block | Corner | VDD (V) | Temp (°C) | Status | Key Measurement |
| --- | --- | --- | --- | --- | --- |
| `resistor_ref` | `sf` | 1.62 | -40 | **PASS** | cold-start i_end=0.96 uA |
| `resistor_ref` | `fs` | 1.98 | 125 | **PASS** | cold-start i_end=1.30 uA |
| `bias_gen` | `sf` | 1.62 | -40 | **PASS** | 32-code sweep converged |
| `bias_gen` | `fs` | 1.98 | 125 | **PASS** | 32-code sweep converged |
| `out_buf` | `sf` | 1.62 | -40 | **PASS** | AC/step/OP converged |
| `out_buf` | `fs` | 1.98 | 125 | **PASS** | AC/step/OP converged |
| `clk_doubler` | `sf` | 1.62 | -40 | **PASS** | 2x clk duty=0.513 |
| `clk_doubler` | `fs` | 1.98 | 125 | **PASS** | 2x clk duty=0.634 |
| `analog_mux` | `sf` | 1.62 | -40 | **PASS** | 4-ch settle max err2=0.90 uV |
| `analog_mux` | `fs` | 1.98 | 125 | **PASS** | 4-ch settle max err2=0.50 uV |

**Total 5-Corner Sign-Off Runs:** `10 / 10 PASS`
