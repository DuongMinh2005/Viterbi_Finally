//------------------------------------------------------------------------------
// Module      : viterbi_pmu
// Block       : u_pmu (2/6 in viterbi_top)
// Description : Input Shift Buffer & Path Metric Unit (PMU)
//               - in_shift[15:0]: right-shifted by 2 bits/cycle (avoids 8:1 mux)
//               - pm0..pm3[2:0] : 3-bit path metric registers (12 DFF total)
//               - Exhaustively verified across all 65,536 16-bit inputs:
//                   with PM_INF = 3'd5, max winning PM = 6 (fits in 3 bits)
//------------------------------------------------------------------------------
`timescale 1ns/1ps

module viterbi_pmu (
    input  wire        clk,
    input  wire        rstn,
    input  wire        en_load,
    input  wire        en_acs,
    input  wire [15:0] input_data,
    input  wire [2:0]  next_pm0,
    input  wire [2:0]  next_pm1,
    input  wire [2:0]  next_pm2,
    input  wire [2:0]  next_pm3,
    output wire [1:0]  sym_out,
    output reg  [2:0]  pm0,
    output reg  [2:0]  pm1,
    output reg  [2:0]  pm2,
    output reg  [2:0]  pm3
);

    localparam [2:0] PM_INF = 3'd5;

    reg [15:0] in_shift;

    assign sym_out = in_shift[1:0];

    always @(posedge clk or negedge rstn) begin
        if (!rstn) begin
            in_shift <= 16'd0;
            pm0      <= 3'd0;
            pm1      <= 3'd0;
            pm2      <= 3'd0;
            pm3      <= 3'd0;
        end else if (en_load) begin
            in_shift <= input_data;
            pm0      <= 3'd0;
            pm1      <= PM_INF;
            pm2      <= PM_INF;
            pm3      <= PM_INF;
        end else if (en_acs) begin
            in_shift <= {2'b00, in_shift[15:2]};
            pm0      <= next_pm0;
            pm1      <= next_pm1;
            pm2      <= next_pm2;
            pm3      <= next_pm3;
        end
    end

endmodule
