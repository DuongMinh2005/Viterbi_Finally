//------------------------------------------------------------------------------
// Module      : viterbi_acs
// Block       : u_acs (4/6 in viterbi_top)
// Description : Add-Compare-Select (ACS) Unit for 4-state trellis (K=3, R=1/2)
//               Candidate sums are 4-bit (max 6 + 2 = 8 <= 15);
//               winning path metrics are guaranteed <= 6 (3-bit output).
//------------------------------------------------------------------------------
`timescale 1ns/1ps

module viterbi_acs (
    input  wire [2:0] pm0_in,
    input  wire [2:0] pm1_in,
    input  wire [2:0] pm2_in,
    input  wire [2:0] pm3_in,
    input  wire [1:0] bm_00,
    input  wire [1:0] bm_01,
    input  wire [1:0] bm_10,
    input  wire [1:0] bm_11,
    output wire [2:0] pm0_out,
    output wire [2:0] pm1_out,
    output wire [2:0] pm2_out,
    output wire [2:0] pm3_out,
    output wire [3:0] surv_out   // {surv_s3, surv_s2, surv_s1, surv_s0}
);

    wire [3:0] cand0_a, cand0_b;
    wire [3:0] cand1_a, cand1_b;
    wire [3:0] cand2_a, cand2_b;
    wire [3:0] cand3_a, cand3_b;

    wire sel0, sel1, sel2, sel3;

    // Next state 00: prev 00 (bm_00) vs prev 01 (bm_11)
    assign cand0_a = {1'b0, pm0_in} + {2'b00, bm_00};
    assign cand0_b = {1'b0, pm1_in} + {2'b00, bm_11};
    assign sel0    = (cand0_a <= cand0_b) ? 1'b0 : 1'b1;
    assign pm0_out = sel0 ? cand0_b[2:0] : cand0_a[2:0];

    // Next state 01: prev 10 (bm_10) vs prev 11 (bm_01)
    assign cand1_a = {1'b0, pm2_in} + {2'b00, bm_10};
    assign cand1_b = {1'b0, pm3_in} + {2'b00, bm_01};
    assign sel1    = (cand1_a <= cand1_b) ? 1'b0 : 1'b1;
    assign pm1_out = sel1 ? cand1_b[2:0] : cand1_a[2:0];

    // Next state 10: prev 00 (bm_11) vs prev 01 (bm_00)
    assign cand2_a = {1'b0, pm0_in} + {2'b00, bm_11};
    assign cand2_b = {1'b0, pm1_in} + {2'b00, bm_00};
    assign sel2    = (cand2_a <= cand2_b) ? 1'b0 : 1'b1;
    assign pm2_out = sel2 ? cand2_b[2:0] : cand2_a[2:0];

    // Next state 11: prev 10 (bm_01) vs prev 11 (bm_10)
    assign cand3_a = {1'b0, pm2_in} + {2'b00, bm_01};
    assign cand3_b = {1'b0, pm3_in} + {2'b00, bm_10};
    assign sel3    = (cand3_a <= cand3_b) ? 1'b0 : 1'b1;
    assign pm3_out = sel3 ? cand3_b[2:0] : cand3_a[2:0];

    assign surv_out = {sel3, sel2, sel1, sel0};

endmodule
