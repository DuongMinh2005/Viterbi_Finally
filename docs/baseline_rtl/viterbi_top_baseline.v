//------------------------------------------------------------------------------
// Baseline Reference RTL (v0 - Unoptimized)
// Kept ONLY under docs/baseline_rtl/ for reproducible before/after comparison.
// Characteristics vs Optimized v1 (rtl/):
//   - 5-state FSM (3-bit: IDLE, ACS, MIN, TB, DONE) -> 19 cycles latency
//   - 5-bit path metrics (PM_INF = 5'd16) -> 20 DFF, 5-bit add/cmp
//   - 64-bit survivor memory storing full 2-bit previous state (8 steps x 4 x 2b)
//     read via indexed 8:1 mux instead of LIFO shift register
//   - input_reg[15:0] read via indexed 8:1 2-bit mux instead of shift register
//   - output_data[7:0] written via 3:8 decoder instead of shift register
//   - viterbi_min uses 2-bit index muxes (idx01[1:0], idx23[1:0])
//------------------------------------------------------------------------------
`timescale 1ns/1ps

module viterbi_top (
    input  wire        clk,
    input  wire        rstn,
    input  wire        viterbi_enable,
    input  wire [15:0] input_data,
    output reg  [7:0]  output_data,
    output reg         output_done
);

    localparam [2:0] ST_IDLE = 3'd0;
    localparam [2:0] ST_ACS  = 3'd1;
    localparam [2:0] ST_MIN  = 3'd2;
    localparam [2:0] ST_TB   = 3'd3;
    localparam [2:0] ST_DONE = 3'd4;
    localparam [4:0] PM_INF  = 5'd16;

    reg  [2:0]  state, next_state;
    reg  [2:0]  cnt;
    reg  [15:0] input_reg;
    reg  [4:0]  pm0, pm1, pm2, pm3;
    reg  [7:0]  surv_mem [0:7]; // 8 steps x 4 states x 2-bit prev_state = 64 DFF
    reg  [1:0]  tb_state;

    // Indexed 8:1 input symbol mux
    reg  [1:0]  sym_in;
    always @(*) begin
        case (cnt)
            3'd0: sym_in = input_reg[1:0];
            3'd1: sym_in = input_reg[3:2];
            3'd2: sym_in = input_reg[5:4];
            3'd3: sym_in = input_reg[7:6];
            3'd4: sym_in = input_reg[9:8];
            3'd5: sym_in = input_reg[11:10];
            3'd6: sym_in = input_reg[13:12];
            default: sym_in = input_reg[15:14];
        endcase
    end

    // BMU (5-bit extended)
    wire [1:0] bm_00 = {1'b0,  sym_in[1]} + {1'b0,  sym_in[0]};
    wire [1:0] bm_01 = {1'b0,  sym_in[1]} + {1'b0, ~sym_in[0]};
    wire [1:0] bm_10 = {1'b0, ~sym_in[1]} + {1'b0,  sym_in[0]};
    wire [1:0] bm_11 = {1'b0, ~sym_in[1]} + {1'b0, ~sym_in[0]};

    // ACS (5-bit adders & comparators, 2-bit prev_state survivor)
    wire [4:0] c0a = pm0 + {3'b000, bm_00};
    wire [4:0] c0b = pm1 + {3'b000, bm_11};
    wire [4:0] n_pm0 = (c0a <= c0b) ? c0a : c0b;
    wire [1:0] s0    = (c0a <= c0b) ? 2'b00 : 2'b01;

    wire [4:0] c1a = pm2 + {3'b000, bm_10};
    wire [4:0] c1b = pm3 + {3'b000, bm_01};
    wire [4:0] n_pm1 = (c1a <= c1b) ? c1a : c1b;
    wire [1:0] s1    = (c1a <= c1b) ? 2'b10 : 2'b11;

    wire [4:0] c2a = pm0 + {3'b000, bm_11};
    wire [4:0] c2b = pm1 + {3'b000, bm_00};
    wire [4:0] n_pm2 = (c2a <= c2b) ? c2a : c2b;
    wire [1:0] s2    = (c2a <= c2b) ? 2'b00 : 2'b01;

    wire [4:0] c3a = pm2 + {3'b000, bm_01};
    wire [4:0] c3b = pm3 + {3'b000, bm_10};
    wire [4:0] n_pm3 = (c3a <= c3b) ? c3a : c3b;
    wire [1:0] s3    = (c3a <= c3b) ? 2'b10 : 2'b11;

    // 5-bit MIN finder with full 2-bit index muxes
    wire [4:0] min01 = (pm0 <= pm1) ? pm0  : pm1;
    wire [1:0] idx01 = (pm0 <= pm1) ? 2'd0 : 2'd1;
    wire [4:0] min23 = (pm2 <= pm3) ? pm2  : pm3;
    wire [1:0] idx23 = (pm2 <= pm3) ? 2'd2 : 2'd3;
    wire [1:0] best_state = (min01 <= min23) ? idx01 : idx23;

    // Indexed 8:1 survivor row read mux
    wire [7:0] surv_rd_row = surv_mem[cnt];
    reg  [1:0] prev_state;
    always @(*) begin
        case (tb_state)
            2'd0: prev_state = surv_rd_row[1:0];
            2'd1: prev_state = surv_rd_row[3:2];
            2'd2: prev_state = surv_rd_row[5:4];
            default: prev_state = surv_rd_row[7:6];
        endcase
    end

    always @(*) begin
        next_state = ST_IDLE;
        case (state)
            ST_IDLE: next_state = viterbi_enable ? ST_ACS : ST_IDLE;
            ST_ACS:  next_state = (cnt == 3'd7) ? ST_MIN : ST_ACS;
            ST_MIN:  next_state = ST_TB;
            ST_TB:   next_state = (cnt == 3'd0) ? ST_DONE : ST_TB;
            ST_DONE: next_state = ST_IDLE;
            default: next_state = ST_IDLE;
        endcase
    end

    integer i;
    always @(posedge clk or negedge rstn) begin
        if (!rstn) begin
            state       <= ST_IDLE;
            cnt         <= 3'd0;
            input_reg   <= 16'd0;
            pm0         <= 5'd0;
            pm1         <= 5'd0;
            pm2         <= 5'd0;
            pm3         <= 5'd0;
            tb_state    <= 2'd0;
            output_data <= 8'd0;
            output_done <= 1'b0;
            for (i = 0; i < 8; i = i + 1) begin
                surv_mem[i] <= 8'd0;
            end
        end else begin
            state <= next_state;
            case (state)
                ST_IDLE: begin
                    output_done <= 1'b0;
                    if (viterbi_enable) begin
                        input_reg <= input_data;
                        pm0       <= 5'd0;
                        pm1       <= PM_INF;
                        pm2       <= PM_INF;
                        pm3       <= PM_INF;
                        cnt       <= 3'd0;
                    end
                end
                ST_ACS: begin
                    pm0           <= n_pm0;
                    pm1           <= n_pm1;
                    pm2           <= n_pm2;
                    pm3           <= n_pm3;
                    surv_mem[cnt] <= {s3, s2, s1, s0};
                    cnt           <= cnt + 3'd1;
                end
                ST_MIN: begin
                    tb_state <= best_state;
                    cnt      <= 3'd7;
                end
                ST_TB: begin
                    output_data[cnt] <= tb_state[1];
                    tb_state         <= prev_state;
                    if (cnt == 3'd0) begin
                        output_done <= 1'b1;
                    end else begin
                        cnt <= cnt - 3'd1;
                    end
                end
                ST_DONE: begin
                    output_done <= 1'b0;
                end
                default: begin
                    output_done <= 1'b0;
                end
            endcase
        end
    end

endmodule
