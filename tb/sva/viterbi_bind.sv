//------------------------------------------------------------------------------
// File        : viterbi_bind.sv
// Description : Bind viterbi_sva checker to viterbi_top without altering RTL
//------------------------------------------------------------------------------
bind viterbi_top viterbi_sva u_viterbi_sva (
    .clk            (clk),
    .rstn           (rstn),
    .viterbi_enable (viterbi_enable),
    .input_data     (input_data),
    .output_data    (output_data),
    .output_done    (output_done)
);
