//------------------------------------------------------------------------------
// Module      : viterbi_bmu
// Block       : u_bmu (3/6 in viterbi_top)
// Description : Branch Metric Unit (BMU) for K=3, R=1/2 Viterbi Decoder
//               Generator polynomials: G1 = x^2 + x + 1, G2 = x^2 + 1
//               Computes 2-bit Hamming distance from received symbol {O1, O2}
//               to each of the four possible expected encoder outputs.
//------------------------------------------------------------------------------
`timescale 1ns/1ps

module viterbi_bmu (
    input  wire [1:0] sym_in,   // Received 2-bit symbol: {O1, O2}
    output wire [1:0] bm_00,    // Hamming distance to 2'b00
    output wire [1:0] bm_01,    // Hamming distance to 2'b01
    output wire [1:0] bm_10,    // Hamming distance to 2'b10
    output wire [1:0] bm_11     // Hamming distance to 2'b11
);

    wire r1;
    wire r0;

    assign r1 = sym_in[1];
    assign r0 = sym_in[0];

    assign bm_00 = {1'b0,  r1} + {1'b0,  r0};
    assign bm_01 = {1'b0,  r1} + {1'b0, ~r0};
    assign bm_10 = {1'b0, ~r1} + {1'b0,  r0};
    assign bm_11 = {1'b0, ~r1} + {1'b0, ~r0};

endmodule
