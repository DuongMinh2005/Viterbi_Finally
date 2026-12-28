//------------------------------------------------------------------------------
// Unit Test   : test_acs
// Target      : rtl/viterbi_acs.v
// Description : Tests valid path metric combinations (0..6) and symbols (0..3)
//------------------------------------------------------------------------------
`timescale 1ns/1ps

module test_acs;
    reg  [2:0] pm0, pm1, pm2, pm3;
    reg  [1:0] sym_in;
    wire [1:0] bm_00, bm_01, bm_10, bm_11;
    wire [2:0] npm0, npm1, npm2, npm3;
    wire [3:0] surv;

    viterbi_bmu u_bmu (.sym_in(sym_in), .bm_00(bm_00), .bm_01(bm_01), .bm_10(bm_10), .bm_11(bm_11));
    viterbi_acs dut (
        .pm0_in(pm0), .pm1_in(pm1), .pm2_in(pm2), .pm3_in(pm3),
        .bm_00(bm_00), .bm_01(bm_01), .bm_10(bm_10), .bm_11(bm_11),
        .pm0_out(npm0), .pm1_out(npm1), .pm2_out(npm2), .pm3_out(npm3),
        .surv_out(surv)
    );

    integer p0, p1, p2, p3, s, pass_cnt, fail_cnt;
    reg [3:0] a, b;

    task check_state;
        input [2:0] pa, pb;
        input [1:0] bma, bmb;
        input [2:0] got_pm;
        input       got_sel;
        input [1:0] idx;
        begin
            a = {1'b0, pa} + {2'b00, bma};
            b = {1'b0, pb} + {2'b00, bmb};
            if (a <= b) begin
                if (got_pm !== a[2:0] || got_sel !== 1'b0) begin
                    $display("[FAIL] ACS s=%0d a=%0d b=%0d got_pm=%0d got_sel=%b", idx, a, b, got_pm, got_sel);
                    fail_cnt = fail_cnt + 1;
                end else pass_cnt = pass_cnt + 1;
            end else begin
                if (got_pm !== b[2:0] || got_sel !== 1'b1) begin
                    $display("[FAIL] ACS s=%0d a=%0d b=%0d got_pm=%0d got_sel=%b", idx, a, b, got_pm, got_sel);
                    fail_cnt = fail_cnt + 1;
                end else pass_cnt = pass_cnt + 1;
            end
        end
    endtask

    initial begin
        if ($test$plusargs("DUMP")) begin
            $dumpfile("waves/test_acs.vcd");
            $dumpvars(0, test_acs);
        end
        pass_cnt = 0; fail_cnt = 0;
        for (p0 = 0; p0 <= 5; p0 = p0 + 1)
            for (p1 = 0; p1 <= 6; p1 = p1 + 2)
                for (p2 = 0; p2 <= 5; p2 = p2 + 2)
                    for (p3 = 0; p3 <= 6; p3 = p3 + 2)
                        for (s = 0; s < 4; s = s + 1) begin
                            pm0 = p0[2:0]; pm1 = p1[2:0]; pm2 = p2[2:0]; pm3 = p3[2:0];
                            sym_in = s[1:0];
                            #1;
                            check_state(pm0, pm1, bm_00, bm_11, npm0, surv[0], 2'd0);
                            check_state(pm2, pm3, bm_10, bm_01, npm1, surv[1], 2'd1);
                            check_state(pm0, pm1, bm_11, bm_00, npm2, surv[2], 2'd2);
                            check_state(pm2, pm3, bm_01, bm_10, npm3, surv[3], 2'd3);
                        end
        if (fail_cnt == 0)
            $display("UNIT TEST ACS: %0d/%0d PASS (0 FAIL)", pass_cnt, pass_cnt);
        else
            $display("UNIT TEST ACS: FAIL (%0d errors)", fail_cnt);
        $finish;
    end
endmodule
