//------------------------------------------------------------------------------
// Module      : viterbi_top
// Description : Top-level Optimized Viterbi Decoder (K=3, R=1/2)
//               Generator polynomials: G1 = x^2 + x + 1, G2 = x^2 + 1
//               Hierarchical layout contains 6 distinct blocks (>= 5 required):
//                 1. u_ctrl (viterbi_fsm)       - 4-state 2-bit FSM & counter
//                 2. u_pmu  (viterbi_pmu)       - 16-bit input SR & 4x3-bit PM
//                 3. u_bmu  (viterbi_bmu)       - 2-bit Hamming branch metrics
//                 4. u_acs  (viterbi_acs)       - 4-way parallel ACS unit
//                 5. u_min  (viterbi_min)       - 2-stage binary min tree
//                 6. u_tb   (viterbi_traceback) - 32-bit LIFO survivor & output
//
//               Port interface matches exact specification (no extra ports).
//------------------------------------------------------------------------------
`timescale 1ns/1ps

module viterbi_top (
    input  wire        clk,
    input  wire        rstn,
    input  wire        viterbi_enable,
    input  wire [15:0] input_data,
    output wire [7:0]  output_data,
    output wire        output_done
);

    // Control strobes from u_ctrl
    wire       en_load;
    wire       en_acs;
    wire       en_min;
    wire       en_tb;

    // Inter-block datapath buses
    wire [1:0] sym_in;
    wire [2:0] pm0, pm1, pm2, pm3;
    wire [2:0] next_pm0, next_pm1, next_pm2, next_pm3;
    wire [1:0] bm_00, bm_01, bm_10, bm_11;
    wire [3:0] surv_row;
    wire [1:0] best_state;

    // Block 1: Control FSM & step counter
    viterbi_fsm u_ctrl (
        .clk            (clk),
        .rstn           (rstn),
        .viterbi_enable (viterbi_enable),
        .en_load        (en_load),
        .en_acs         (en_acs),
        .en_min         (en_min),
        .en_tb          (en_tb),
        .output_done    (output_done)
    );

    // Block 2: Input shift buffer & 3-bit path metric registers
    viterbi_pmu u_pmu (
        .clk        (clk),
        .rstn       (rstn),
        .en_load    (en_load),
        .en_acs     (en_acs),
        .input_data (input_data),
        .next_pm0   (next_pm0),
        .next_pm1   (next_pm1),
        .next_pm2   (next_pm2),
        .next_pm3   (next_pm3),
        .sym_out    (sym_in),
        .pm0        (pm0),
        .pm1        (pm1),
        .pm2        (pm2),
        .pm3        (pm3)
    );

    // Block 3: Branch Metric Unit
    viterbi_bmu u_bmu (
        .sym_in (sym_in),
        .bm_00  (bm_00),
        .bm_01  (bm_01),
        .bm_10  (bm_10),
        .bm_11  (bm_11)
    );

    // Block 4: Add-Compare-Select Unit (4 parallel states)
    viterbi_acs u_acs (
        .pm0_in   (pm0),
        .pm1_in   (pm1),
        .pm2_in   (pm2),
        .pm3_in   (pm3),
        .bm_00    (bm_00),
        .bm_01    (bm_01),
        .bm_10    (bm_10),
        .bm_11    (bm_11),
        .pm0_out  (next_pm0),
        .pm1_out  (next_pm1),
        .pm2_out  (next_pm2),
        .pm3_out  (next_pm3),
        .surv_out (surv_row)
    );

    // Block 5: 4-way Minimum Path Metric Finder
    viterbi_min u_min (
        .pm0        (pm0),
        .pm1        (pm1),
        .pm2        (pm2),
        .pm3        (pm3),
        .best_state (best_state)
    );

    // Block 6: LIFO Survivor Memory & Traceback Output
    viterbi_traceback u_tb (
        .clk         (clk),
        .rstn        (rstn),
        .en_acs      (en_acs),
        .en_min      (en_min),
        .en_tb       (en_tb),
        .surv_row    (surv_row),
        .best_state  (best_state),
        .output_data (output_data)
    );

endmodule
