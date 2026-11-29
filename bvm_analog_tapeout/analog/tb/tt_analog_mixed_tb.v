`timescale 1ns / 1ps

// ============================================================
// tt_analog_mixed_tb.v
// Mixed-signal cocotb top-level wrapper connecting the real
// dig_top RTL to all 8 analog block models + analog_mux -> ua[0].
// ============================================================

module tt_analog_mixed_tb (
    input  wire        clk,
    input  wire        rst_n,
    input  wire        ena,
    input  wire        vdd_ok,

    // SPI interface (directly matches spi_bfm.py signal names!)
    input  wire        spi_cs_n,
    input  wire        spi_sck,
    input  wire        spi_mosi,
    output wire        spi_miso,

    // Test hooks for standalone analog block verification
    input  wire [1:0]  mux_sel,
    input  wire        buf_override,
    input  wire [15:0] buf_ext_vin_mv,
    input  wire        ota_override_en,
    input  wire [15:0] ota_vip_mv,
    input  wire [15:0] ota_vin_mv,

    // Digital outputs & status
    output wire        pwm0_out,
    output wire        pwm1_out,
    output wire        bias_ok,
    output wire        bg_en,
    output wire [3:0]  bg_trim,
    output wire        bias_en,
    output wire [4:0]  bias_trim,
    output wire        dbl_en,
    output wire        pwm0_clk_sel,
    output wire        pwm1_clk_sel,
    output wire        phi1,
    output wire        phi2,
    output wire        cap,
    output wire        ota_en,
    output wire        i8_en,
    output wire        bg_valid,
    output wire        bg_ok_combined,

    // Analog node monitors (mV / nA)
    output wire [15:0] nbias_n_mv,
    output wire [15:0] nbias_p_mv,
    output wire [15:0] ibias_na,
    output wire [15:0] ibias_mon_mv,
    output wire [15:0] vref_mv,
    output wire [15:0] vbuf_mv,
    output wire [15:0] vdac_mv,
    output wire [15:0] vota_mv,
    output wire        clk2x,
    output wire [15:0] clk2x_mv,
    output wire [15:0] ua0_mv
);

    // Clock muxes feeding dig_top PWM clocks
    wire pwm0_clk = pwm0_clk_sel ? clk2x : clk;
    wire pwm1_clk = pwm1_clk_sel ? clk2x : clk;

    // Real RTL digital core
    dig_top u_dig (
        .clk            (clk),
        .rst_n          (rst_n),
        .ena            (ena),
        .spi_cs_n       (spi_cs_n),
        .spi_sck        (spi_sck),
        .spi_mosi       (spi_mosi),
        .spi_miso       (spi_miso),
        .bias_ok        (bias_ok),
        .pwm0_clk       (pwm0_clk),
        .pwm1_clk       (pwm1_clk),
        .pwm0_out       (pwm0_out),
        .pwm1_out       (pwm1_out),
        .bg_en          (bg_en),
        .bg_trim        (bg_trim),
        .bias_en        (bias_en),
        .bias_trim      (bias_trim),
        .dbl_en         (dbl_en),
        .pwm0_clk_sel   (pwm0_clk_sel),
        .pwm1_clk_sel   (pwm1_clk_sel),
        .phi1           (phi1),
        .phi2           (phi2),
        .cap            (cap),
        .ota_en         (ota_en),
        .i8_en          (i8_en),
        .bg_valid       (bg_valid),
        .bg_ok_combined (bg_ok_combined)
    );

    // 1. resistor_ref
    resistor_ref_beh u_ref (
        .vdd_ok     (vdd_ok),
        .bias_ok    (bias_ok),
        .nbias_n_mv (nbias_n_mv),
        .nbias_p_mv (nbias_p_mv)
    );

    // 2. bias_gen
    bias_gen_beh u_bias (
        .bias_en      (bias_en),
        .bias_trim    (bias_trim),
        .nbias_n_mv   (nbias_n_mv),
        .ibias_na     (ibias_na),
        .ibias_mon_mv (ibias_mon_mv)
    );

    // 3. bandgap_core
    bandgap_core_beh u_bg (
        .bg_en      (bg_en),
        .bg_trim    (bg_trim),
        .phi1       (phi1),
        .phi2       (phi2),
        .cap        (cap),
        .ota_en     (ota_en),
        .i8_en      (i8_en),
        .nbias_n_mv (nbias_n_mv),
        .vref_mv    (vref_mv)
    );

    // 4. out_buf (buffers bandgap vref, or external sweep voltage in unit test)
    wire [15:0] buf_in_mv = buf_override ? buf_ext_vin_mv : vref_mv;
    out_buf_beh u_buf (
        .en         (bg_en | buf_override),
        .vin_mv     (buf_in_mv),
        .nbias_n_mv (nbias_n_mv),
        .vout_mv    (vbuf_mv)
    );

    // 5. clk_doubler
    clk_doubler_beh u_dbl (
        .clk_in     (clk),
        .dbl_en     (dbl_en),
        .nbias_n_mv (nbias_n_mv),
        .clk2x      (clk2x),
        .clk2x_mv   (clk2x_mv)
    );

    // 6. pwm_dac (filters PWM0 output)
    pwm_dac_beh u_dac (
        .clk_sample (pwm0_clk),
        .rst_n      (rst_n),
        .pwm_in     (pwm0_out),
        .vout_mv    (vdac_mv)
    );

    // 7. sc_ota
    sc_ota_beh u_ota (
        .ota_en     (ota_en | ota_override_en),
        .vip_mv     (ota_vip_mv),
        .vin_mv     (ota_vin_mv),
        .nbias_n_mv (nbias_n_mv),
        .vout_mv    (vota_mv)
    );

    // 8. analog_mux -> single Tiny Tapeout analog pin ua[0]
    analog_mux_beh u_mux (
        .in0_mv     (vbuf_mv),
        .in1_mv     (ibias_mon_mv),
        .in2_mv     (vdac_mv),
        .in3_mv     (clk2x_mv),
        .sel        (mux_sel),
        .mux_out_mv (ua0_mv)
    );

endmodule
