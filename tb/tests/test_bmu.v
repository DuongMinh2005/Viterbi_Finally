//------------------------------------------------------------------------------
// Unit Test   : test_bmu
// Target      : rtl/viterbi_bmu.v
// Description : Exhaustive check of all 4 input symbol patterns (00..11)
//------------------------------------------------------------------------------
`timescale 1ns/1ps

module test_bmu;
    reg  [1:0] sym_in;
    wire [1:0] bm_00, bm_01, bm_10, bm_11;
    integer i, fail_cnt;

    viterbi_bmu dut (
        .sym_in(sym_in),
        .bm_00(bm_00), .bm_01(bm_01), .bm_10(bm_10), .bm_11(bm_11)
    );

    function [1:0] hdist;
        input [1:0] a, b;
        begin
            hdist = {1'b0, a[1]^b[1]} + {1'b0, a[0]^b[0]};
        end
    endfunction

    initial begin
        if ($test$plusargs("DUMP")) begin
            $dumpfile("waves/test_bmu.vcd");
            $dumpvars(0, test_bmu);
        end
        fail_cnt = 0;
        for (i = 0; i < 4; i = i + 1) begin
            sym_in = i[1:0];
            #1;
            if (bm_00 !== hdist(sym_in, 2'b00) ||
                bm_01 !== hdist(sym_in, 2'b01) ||
                bm_10 !== hdist(sym_in, 2'b10) ||
                bm_11 !== hdist(sym_in, 2'b11)) begin
                $display("[FAIL] BMU sym=%b -> %d %d %d %d", sym_in, bm_00, bm_01, bm_10, bm_11);
                fail_cnt = fail_cnt + 1;
            end
        end
        if (fail_cnt == 0)
            $display("UNIT TEST BMU: 4/4 PASS (0 FAIL)");
        else
            $display("UNIT TEST BMU: FAIL (%0d errors)", fail_cnt);
        $finish;
    end
endmodule
