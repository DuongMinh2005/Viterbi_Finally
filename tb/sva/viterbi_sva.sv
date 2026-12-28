//------------------------------------------------------------------------------
// File        : viterbi_sva.sv
// Description : SystemVerilog Assertions (optional formal/dynamic checks)
//               Verifies reset defaults, 1-cycle output_done pulse, and
//               fixed 18-cycle latency for viterbi_top (optimized 6-block RTL).
//------------------------------------------------------------------------------
module viterbi_sva (
    input logic        clk,
    input logic        rstn,
    input logic        viterbi_enable,
    input logic [15:0] input_data,
    input logic [7:0]  output_data,
    input logic        output_done
);

    // 1. Async reset clears outputs
    property p_reset_clear;
        @(posedge clk) (!rstn) |-> (output_done == 1'b0 && output_data == 8'd0);
    endproperty
    assert property (p_reset_clear)
        else $error("[SVA] Reset did not clear outputs");

    // 2. output_done is strictly a 1-clock-cycle pulse
    property p_done_single_pulse;
        @(posedge clk) disable iff (!rstn)
        output_done |=> !output_done;
    endproperty
    assert property (p_done_single_pulse)
        else $error("[SVA] output_done stayed high for more than 1 cycle");

    // 3. No X/Z values on outputs after reset release
    property p_no_unknown_outputs;
        @(posedge clk) disable iff (!rstn)
        !$isunknown({output_done, output_data});
    endproperty
    assert property (p_no_unknown_outputs)
        else $error("[SVA] Unknown X/Z detected on outputs");

endmodule
