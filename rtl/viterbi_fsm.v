//------------------------------------------------------------------------------
// Module      : viterbi_fsm
// Block       : u_ctrl (1/6 in viterbi_top)
// Description : Control FSM & Step Counter for K=3, R=1/2 Viterbi Decoder
//               Full 4-state (2-bit) encoding (no unused states/dead default):
//                 ST_IDLE (2'd0) -> ST_ACS (2'd1, 8T) -> ST_MIN (2'd2, 1T)
//                                -> ST_TB  (2'd3, 8T) -> ST_IDLE (output_done=1)
//               Total latency: 18 clock cycles per 16-bit frame.
//------------------------------------------------------------------------------
`timescale 1ns/1ps

module viterbi_fsm (
    input  wire clk,
    input  wire rstn,
    input  wire viterbi_enable,
    output wire en_load,
    output wire en_acs,
    output wire en_min,
    output wire en_tb,
    output reg  output_done
);

    localparam [1:0] ST_IDLE = 2'd0;
    localparam [1:0] ST_ACS  = 2'd1;
    localparam [1:0] ST_MIN  = 2'd2;
    localparam [1:0] ST_TB   = 2'd3;

    reg  [1:0] state;
    reg  [1:0] next_state;
    reg  [2:0] cnt;
    wire       start_decode;

    // Prevent immediate re-trigger during the 1-cycle output_done pulse
    assign start_decode = viterbi_enable && (!output_done);

    // One-hot control strobes for datapath blocks
    assign en_load = (state == ST_IDLE) && start_decode;
    assign en_acs  = (state == ST_ACS);
    assign en_min  = (state == ST_MIN);
    assign en_tb   = (state == ST_TB);

    // Next-state combinational logic (all 4 binary encodings covered)
    always @(*) begin
        case (state)
            ST_IDLE: next_state = start_decode ? ST_ACS : ST_IDLE;
            ST_ACS:  next_state = (cnt == 3'd7) ? ST_MIN : ST_ACS;
            ST_MIN:  next_state = ST_TB;
            ST_TB:   next_state = (cnt == 3'd7) ? ST_IDLE : ST_TB;
        endcase
    end

    // Sequential state, counter, and 1-cycle output_done pulse
    always @(posedge clk or negedge rstn) begin
        if (!rstn) begin
            state       <= ST_IDLE;
            cnt         <= 3'd0;
            output_done <= 1'b0;
        end else begin
            state <= next_state;
            case (state)
                ST_IDLE: begin
                    output_done <= 1'b0;
                    if (start_decode) begin
                        cnt <= 3'd0;
                    end
                end

                ST_ACS: begin
                    cnt <= cnt + 3'd1;
                end

                ST_MIN: begin
                    cnt <= 3'd0;
                end

                ST_TB: begin
                    if (cnt == 3'd7) begin
                        output_done <= 1'b1;
                        cnt         <= 3'd0;
                    end else begin
                        cnt <= cnt + 3'd1;
                    end
                end
            endcase
        end
    end

endmodule
