`timescale 1ns / 1ps

// ============================================================
// analog_models.v
// Fixed-point (mV / nA) Verilog-2001 behavioral models for all
// 8 analog blocks in bvm_analog_tapeout (SKY130 1.8 V tile).
// ============================================================

// 1. Resistor-based bias reference (resistor_ref)
module resistor_ref_beh (
    input  wire        vdd_ok,
    output reg         bias_ok,
    output reg  [15:0] nbias_n_mv,
    output reg  [15:0] nbias_p_mv
);
    initial begin
        bias_ok    = 1'b0;
        nbias_n_mv = 16'd0;
        nbias_p_mv = 16'd0;
    end

    always @(*) begin
        if (vdd_ok) begin
            bias_ok    = 1'b1;
            nbias_n_mv = 16'd600;   // ~0.60 V NMOS bias
            nbias_p_mv = 16'd1180;  // ~1.18 V PMOS bias
        end else begin
            bias_ok    = 1'b0;
            nbias_n_mv = 16'd0;
            nbias_p_mv = 16'd0;
        end
    end
endmodule

// 2. 5-bit trimmable current bias generator (bias_gen)
module bias_gen_beh (
    input  wire        bias_en,
    input  wire [4:0]  bias_trim,
    input  wire [15:0] nbias_n_mv,
    output reg  [15:0] ibias_na,
    output reg  [15:0] ibias_mon_mv
);
    always @(*) begin
        if (bias_en && (nbias_n_mv >= 16'd400)) begin
            // 500 nA per LSB: code 16 -> 8000 nA (8.0 uA), code 31 -> 15500 nA
            ibias_na     = bias_trim * 16'd500;
            // Monitor voltage across equivalent 75 kOhm test load (clamped 1.65 V)
            ibias_mon_mv = (bias_trim * 16'd37 + 16'd8 > 16'd1650) ? 16'd1650 : (bias_trim * 16'd37 + 16'd8);
        end else begin
            ibias_na     = 16'd0;
            ibias_mon_mv = 16'd0;
        end
    end
endmodule

// 3. Unity-gain Miller-compensated output buffer (out_buf)
module out_buf_beh (
    input  wire        en,
    input  wire [15:0] vin_mv,
    input  wire [15:0] nbias_n_mv,
    output reg  [15:0] vout_mv
);
    always @(*) begin
        if (!en || (nbias_n_mv < 16'd400)) begin
            vout_mv = 16'd0;
        end else if (vin_mv < 16'd100) begin
            vout_mv = 16'd100;
        end else if (vin_mv > 16'd1700) begin
            vout_mv = 16'd1700;
        end else begin
            vout_mv = vin_mv;
        end
    end
endmodule

// 4. Edge-triggered 2x clock doubler (clk_doubler)
module clk_doubler_beh (
    input  wire        clk_in,
    input  wire        dbl_en,
    input  wire [15:0] nbias_n_mv,
    output reg         clk2x,
    output wire [15:0] clk2x_mv
);
    initial clk2x = 1'b0;

    always @(posedge clk_in or negedge clk_in) begin
        if (dbl_en && (nbias_n_mv >= 16'd400)) begin
            clk2x <= 1'b1;
            #5;
            clk2x <= 1'b0;
        end else begin
            clk2x <= 1'b0;
        end
    end

    assign clk2x_mv = clk2x ? 16'd1650 : 16'd0;
endmodule

// 5. RC-filtered PWM DAC (pwm_dac)
// Exact 64-sample moving average of pwm_in scaled to 1800 mV full scale.
module pwm_dac_beh (
    input  wire        clk_sample,
    input  wire        rst_n,
    input  wire        pwm_in,
    output reg  [15:0] vout_mv
);
    reg [63:0] hist;
    integer    ones;
    integer    i;

    always @(posedge clk_sample or negedge rst_n) begin
        if (!rst_n) begin
            hist    <= 64'd0;
            vout_mv <= 16'd0;
        end else begin
            hist <= {hist[62:0], pwm_in};
            ones = 0;
            for (i = 0; i < 64; i = i + 1) begin
                if (i == 0)
                    ones = ones + (pwm_in ? 1 : 0);
                else
                    ones = ones + (hist[i-1] ? 1 : 0);
            end
            vout_mv <= (ones * 1800) / 64;
        end
    end
endmodule

// 6. 4:1 transmission-gate analog multiplexer (analog_mux)
module analog_mux_beh (
    input  wire [15:0] in0_mv,
    input  wire [15:0] in1_mv,
    input  wire [15:0] in2_mv,
    input  wire [15:0] in3_mv,
    input  wire [1:0]  sel,
    output reg  [15:0] mux_out_mv
);
    always @(*) begin
        case (sel)
            2'b00:   mux_out_mv = in0_mv;
            2'b01:   mux_out_mv = in1_mv;
            2'b10:   mux_out_mv = in2_mv;
            2'b11:   mux_out_mv = in3_mv;
            default: mux_out_mv = in0_mv;
        endcase
    end
endmodule

// 7. Switched-capacitor folded-cascode OTA (sc_ota)
module sc_ota_beh (
    input  wire        ota_en,
    input  wire [15:0] vip_mv,
    input  wire [15:0] vin_mv,
    input  wire [15:0] nbias_n_mv,
    output reg  [15:0] vout_mv
);
    integer diff;
    integer raw;
    always @(*) begin
        if (!ota_en || (nbias_n_mv < 16'd400)) begin
            vout_mv = 16'd900; // mid-rail high-Z common mode
        end else begin
            diff = $signed({1'b0, vip_mv}) - $signed({1'b0, vin_mv});
            raw  = 900 + diff * 100; // 40 dB behavioral gain for swing verification
            if (raw < 50)
                vout_mv = 16'd50;
            else if (raw > 1750)
                vout_mv = 16'd1750;
            else
                vout_mv = raw[15:0];
        end
    end
endmodule

// 8. Switched-capacitor bandgap core (bandgap_core)
module bandgap_core_beh (
    input  wire        bg_en,
    input  wire [3:0]  bg_trim,
    input  wire        phi1,
    input  wire        phi2,
    input  wire        cap,
    input  wire        ota_en,
    input  wire        i8_en,
    input  wire [15:0] nbias_n_mv,
    output reg  [15:0] vref_mv
);
    integer trimmed;
    always @(*) begin
        if (!bg_en || (nbias_n_mv < 16'd400)) begin
            vref_mv = 16'd0;
        end else begin
            // Nominal 1.240 V at midcode bg_trim = 8, 10 mV / LSB
            trimmed = 1240 + ($signed({1'b0, bg_trim}) - 8) * 10;
            if (trimmed < 1000)
                vref_mv = 16'd1000;
            else if (trimmed > 1500)
                vref_mv = 16'd1500;
            else
                vref_mv = trimmed[15:0];
        end
    end
endmodule
