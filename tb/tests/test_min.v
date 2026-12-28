//------------------------------------------------------------------------------
// Unit Test   : test_min
// Target      : rtl/viterbi_min.v
// Description : Exhaustive check over all 7^4 = 2401 combinations (pm in 0..6)
//------------------------------------------------------------------------------
`timescale 1ns/1ps

module test_min;
    reg  [2:0] pm0, pm1, pm2, pm3;
    wire [1:0] best_state;
    integer a, b, c, d, pass_cnt, fail_cnt;
    reg [2:0] min_v;
    reg [1:0] exp_s;

    viterbi_min dut (
        .pm0(pm0), .pm1(pm1), .pm2(pm2), .pm3(pm3),
        .best_state(best_state)
    );

    initial begin
        if ($test$plusargs("DUMP")) begin
            $dumpfile("waves/test_min.vcd");
            $dumpvars(0, test_min);
        end
        pass_cnt = 0; fail_cnt = 0;
        for (a = 0; a <= 6; a = a + 1)
            for (b = 0; b <= 6; b = b + 1)
                for (c = 0; c <= 6; c = c + 1)
                    for (d = 0; d <= 6; d = d + 1) begin
                        pm0 = a[2:0]; pm1 = b[2:0]; pm2 = c[2:0]; pm3 = d[2:0];
                        min_v = pm0; exp_s = 2'd0;
                        if (pm1 < min_v) begin min_v = pm1; exp_s = 2'd1; end
                        if (pm2 < min_v) begin min_v = pm2; exp_s = 2'd2; end
                        if (pm3 < min_v) begin min_v = pm3; exp_s = 2'd3; end
                        #1;
                        if (best_state !== exp_s) begin
                            $display("[FAIL] MIN %d %d %d %d -> got %d exp %d",
                                     pm0, pm1, pm2, pm3, best_state, exp_s);
                            fail_cnt = fail_cnt + 1;
                        end else pass_cnt = pass_cnt + 1;
                    end
        if (fail_cnt == 0)
            $display("UNIT TEST MIN: %0d/%0d PASS (0 FAIL)", pass_cnt, pass_cnt);
        else
            $display("UNIT TEST MIN: FAIL (%0d errors)", fail_cnt);
        $finish;
    end
endmodule
