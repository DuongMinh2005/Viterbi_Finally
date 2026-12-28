//------------------------------------------------------------------------------
// Module      : viterbi_traceback
// Block       : u_tb (6/6 in viterbi_top)
// Description : Survivor Memory (32-bit LIFO SR) & Traceback Output Unit
//               - Stores 1-bit survivor per state (8 steps x 4 states = 32 DFF)
//                 using prev_state = {tb_state[0], curr_surv_bit}
//               - Pushes during en_acs, pops from [3:0] during en_tb (no 8:1 mux)
//               - Left-shifts decoded bit tb_state[1] into output_data[7:0]
//------------------------------------------------------------------------------
`timescale 1ns/1ps

module viterbi_traceback (
    input  wire       clk,
    input  wire       rstn,
    input  wire       en_acs,
    input  wire       en_min,
    input  wire       en_tb,
    input  wire [3:0] surv_row,
    input  wire [1:0] best_state,
    output reg  [7:0] output_data
);

    reg  [31:0] surv_mem;
    reg  [1:0]  tb_state;
    wire [3:0]  curr_surv_row;
    wire        curr_surv_bit;

    assign curr_surv_row = surv_mem[3:0];
    assign curr_surv_bit = curr_surv_row[tb_state];

    always @(posedge clk or negedge rstn) begin
        if (!rstn) begin
            surv_mem    <= 32'd0;
            tb_state    <= 2'd0;
            output_data <= 8'd0;
        end else if (en_acs) begin
            surv_mem <= {surv_mem[27:0], surv_row};
        end else if (en_min) begin
            tb_state <= best_state;
        end else if (en_tb) begin
            output_data <= {output_data[6:0], tb_state[1]};
            tb_state    <= {tb_state[0], curr_surv_bit};
            surv_mem    <= {4'b0000, surv_mem[31:4]};
        end
    end

endmodule
