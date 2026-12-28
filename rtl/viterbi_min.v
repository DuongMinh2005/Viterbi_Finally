//------------------------------------------------------------------------------
// Module      : viterbi_min
// Block       : u_min (5/6 in viterbi_top)
// Description : Balanced 2-stage binary comparator tree to select the final
//               trellis state with minimum 3-bit accumulated path metric.
//               Tie-breaking prefers lower state index (0 < 1 < 2 < 3).
//------------------------------------------------------------------------------
`timescale 1ns/1ps

module viterbi_min (
    input  wire [2:0] pm0,
    input  wire [2:0] pm1,
    input  wire [2:0] pm2,
    input  wire [2:0] pm3,
    output wire [1:0] best_state
);

    wire       cmp01;
    wire       cmp23;
    wire       cmp_final;
    wire [2:0] min01;
    wire [2:0] min23;

    // Level 1: pairwise comparisons
    assign cmp01 = (pm0 <= pm1);
    assign min01 = cmp01 ? pm0 : pm1;

    assign cmp23 = (pm2 <= pm3);
    assign min23 = cmp23 ? pm2 : pm3;

    // Level 2: final comparison
    assign cmp_final  = (min01 <= min23);
    assign best_state = cmp_final ? {1'b0, ~cmp01} : {1'b1, ~cmp23};

endmodule
