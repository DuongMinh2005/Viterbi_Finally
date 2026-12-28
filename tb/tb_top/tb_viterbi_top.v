//------------------------------------------------------------------------------
// Testbench   : tb_viterbi_top
// Description : Self-checking directed & exhaustive testbench for viterbi_top
//               Matches IC Design Lab requirement:
//                 - Reads 16-bit encoded stimulus from output.txt
//                 - Reads 8-bit golden expected output from input.txt
//                 - Verifies 100% pass rate
//                 - Verifies exact 1-cycle output_done pulse, held-enable mode,
//                   mid-decode disturbance immunity, async reset recovery,
//                   1-bit error correction, and worst-case multi-bit errors.
//------------------------------------------------------------------------------
`timescale 1ns/1ps

module tb_viterbi_top;

    localparam CLK_PERIOD = 5; // 200 MHz target clock (5 ns period)

    reg         clk;
    reg         rstn;
    reg         viterbi_enable;
    reg  [15:0] input_data;
    wire [7:0]  output_data;
    wire        output_done;

    // Instantiate DUT (exact required port list)
    viterbi_top u_dut (
        .clk            (clk),
        .rstn           (rstn),
        .viterbi_enable (viterbi_enable),
        .input_data     (input_data),
        .output_data    (output_data),
        .output_done    (output_done)
    );

    // 200 MHz clock generation
    initial clk = 1'b0;
    always #(CLK_PERIOD / 2.0) clk = ~clk;

    // Reference encoder matching PDF specification
    function [15:0] conv_encode;
        input [7:0] msg;
        integer t;
        reg s0, s1, b, o1, o2;
        begin
            s0 = 1'b0;
            s1 = 1'b0;
            conv_encode = 16'd0;
            for (t = 0; t < 8; t = t + 1) begin
                b  = msg[t];
                o1 = b ^ s0 ^ s1;
                o2 = b ^ s1;
                conv_encode[2*t + 1] = o1;
                conv_encode[2*t]     = o2;
                s1 = s0;
                s0 = b;
            end
        end
    endfunction

    // Counters
    integer file_pass, file_fail;
    integer err1_pass, err1_fail;
    integer err1_tail_pass, err1_tail_fail;
    integer proto_fail;
    integer total_fail;

    // Task: run one decode transaction with 1-cycle viterbi_enable pulse
    task run_decode_pulse;
        input  [15:0] enc_in;
        output [7:0]  dec_out;
        integer guard;
        begin
            @(negedge clk);
            input_data     = enc_in;
            viterbi_enable = 1'b1;
            @(negedge clk);
            viterbi_enable = 1'b0;

            guard = 0;
            while (output_done !== 1'b1 && guard < 40) begin
                @(negedge clk);
                guard = guard + 1;
            end
            if (guard >= 40) begin
                $display("[ERROR] Timeout waiting for output_done!");
                proto_fail = proto_fail + 1;
            end
            dec_out = output_data;

            // Verify output_done is strictly a 1-clock-cycle pulse
            @(negedge clk);
            if (output_done !== 1'b0) begin
                $display("[ERROR] output_done stayed high for >1 cycle!");
                proto_fail = proto_fail + 1;
            end
        end
    endtask

    // Task: test async active-low reset asserted after N cycles of ST_ACS
    task test_async_reset_after;
        input integer wait_cycles;
        input [15:0] enc_in;
        integer k;
        begin
            @(negedge clk);
            input_data     = enc_in;
            viterbi_enable = 1'b1;
            @(negedge clk);
            viterbi_enable = 1'b0;
            for (k = 0; k < wait_cycles; k = k + 1) begin
                @(negedge clk);
            end
            // Assert async reset mid-transaction
            rstn = 1'b0;
            #1;
            if (output_done !== 1'b0 || output_data !== 8'd0) begin
                $display("[ERROR] Async reset failed at wait=%0d: done=%b data=%h",
                         wait_cycles, output_done, output_data);
                proto_fail = proto_fail + 1;
            end
            @(negedge clk);
            rstn = 1'b1;
            @(negedge clk);
        end
    endtask

    // File handles & scratch variables
    integer fd_in, fd_out, r_in, r_out, vec_idx;
    reg [7:0]  exp_msg;
    reg [15:0] enc_vec;
    reg [7:0]  got_msg;
    integer    m, bit_i;
    reg [15:0] orig_enc;
    reg [7:0]  res_a, res_b;
    integer    guard;

    initial begin
        // Optional waveform dump: run with +DUMP
        if ($test$plusargs("DUMP")) begin
            $dumpfile("waves/tb_viterbi_top.vcd");
            $dumpvars(0, tb_viterbi_top);
        end

        rstn           = 1'b0;
        viterbi_enable = 1'b0;
        input_data     = 16'd0;

        file_pass      = 0;
        file_fail      = 0;
        err1_pass      = 0;
        err1_fail      = 0;
        err1_tail_pass = 0;
        err1_tail_fail = 0;
        proto_fail     = 0;

        // Hold reset for 3 cycles
        repeat (3) @(negedge clk);
        rstn = 1'b1;
        repeat (2) @(negedge clk); // Exercise IDLE self-loop (enable == 0)

        //----------------------------------------------------------------------
        // TEST 1: File-based test (reads output.txt -> input_data,
        //         compares output_data against input.txt)
        //----------------------------------------------------------------------
        $display("=== TEST 1: File-based verification (output.txt vs input.txt) ===");
        fd_in  = $fopen("../tb/tb_top/input.txt", "r");
        fd_out = $fopen("../tb/tb_top/output.txt", "r");
        if (fd_in == 0 || fd_out == 0) begin
            $display("[FATAL] Cannot open ../tb/tb_top/input.txt or ../tb/tb_top/output.txt");
            $finish;
        end

        vec_idx = 0;
        while (!$feof(fd_in) && !$feof(fd_out)) begin
            r_in  = $fscanf(fd_in,  "%b\n", exp_msg);
            r_out = $fscanf(fd_out, "%b\n", enc_vec);
            if (r_in == 1 && r_out == 1) begin
                run_decode_pulse(enc_vec, got_msg);
                if (got_msg === exp_msg) begin
                    file_pass = file_pass + 1;
                end else begin
                    $display("[FAIL] vec=%0d enc=%b got=%b exp=%b",
                             vec_idx, enc_vec, got_msg, exp_msg);
                    file_fail = file_fail + 1;
                end
                vec_idx = vec_idx + 1;
            end
        end
        $fclose(fd_in);
        $fclose(fd_out);
        $display("File test result: %0d/%0d PASS (%0d FAIL)",
                 file_pass, file_pass + file_fail, file_fail);

        //----------------------------------------------------------------------
        // TEST 2: PDF worked example check (6-bit 011001 -> 010111111011,
        //         padded with 2 zero bits at MSB -> 8-bit 00_011001)
        //----------------------------------------------------------------------
        $display("=== TEST 2: PDF Reference Example Check ===");
        orig_enc = conv_encode(8'b00_011001);
        if (orig_enc[11:0] !== 12'b010111111011) begin
            $display("[ERROR] Encoder mismatch with PDF example: %b", orig_enc[11:0]);
            proto_fail = proto_fail + 1;
        end
        run_decode_pulse(orig_enc, got_msg);
        if (got_msg !== 8'b00_011001) begin
            $display("[ERROR] PDF example decode fail: got=%b exp=00011001", got_msg);
            proto_fail = proto_fail + 1;
        end else begin
            $display("PDF example PASS: enc=%b -> dec=%b (low 12b=%b -> low 6b=%b)",
                     orig_enc, got_msg, orig_enc[11:0], got_msg[5:0]);
        end

        //----------------------------------------------------------------------
        // TEST 3: Held-high viterbi_enable + mid-decode input/enable disturbance
        //----------------------------------------------------------------------
        $display("=== TEST 3: Protocol & Disturbance Immunity Check ===");
        @(negedge clk);
        input_data     = conv_encode(8'hA5);
        viterbi_enable = 1'b1;
        @(negedge clk);
        // Corrupt input_data mid-decode while enable remains high
        input_data     = 16'hFFFF;
        guard = 0;
        while (output_done !== 1'b1 && guard < 40) begin
            @(negedge clk);
            guard = guard + 1;
        end
        res_a = output_data;
        if (res_a !== 8'hA5) begin
            $display("[ERROR] Held-enable/disturbance test A failed: got=%h exp=a5", res_a);
            proto_fail = proto_fail + 1;
        end
        // Supply next input while output_done is high (continuous mode)
        input_data = conv_encode(8'h5A);
        @(negedge clk);
        if (output_done !== 1'b0) begin
            $display("[ERROR] output_done did not deassert after 1 cycle in held-enable mode!");
            proto_fail = proto_fail + 1;
        end
        viterbi_enable = 1'b1;
        guard = 0;
        while (output_done !== 1'b1 && guard < 40) begin
            @(negedge clk);
            guard = guard + 1;
        end
        res_b = output_data;
        viterbi_enable = 1'b0;
        if (res_b !== 8'h5A) begin
            $display("[ERROR] Continuous back-to-back test B failed: got=%h exp=5a", res_b);
            proto_fail = proto_fail + 1;
        end
        @(negedge clk);
        // Check output_data remains stable in IDLE
        if (output_data !== 8'h5A) begin
            $display("[ERROR] output_data did not stay stable in IDLE: got=%h exp=5a", output_data);
            proto_fail = proto_fail + 1;
        end

        //----------------------------------------------------------------------
        // TEST 4: Async active-low reset during ACS, MIN, TB, and DONE states
        //----------------------------------------------------------------------
        $display("=== TEST 4: Async Reset Recovery Check ===");
        test_async_reset_after(2,  conv_encode(8'h3C)); // during ST_ACS
        test_async_reset_after(8,  conv_encode(8'hC3)); // during ST_MIN
        test_async_reset_after(12, conv_encode(8'hF0)); // during ST_TB
        test_async_reset_after(17, conv_encode(8'h0F)); // during output_done pulse in ST_IDLE
        // Confirm normal decode immediately after reset recovery
        run_decode_pulse(conv_encode(8'h96), got_msg);
        if (got_msg !== 8'h96) begin
            $display("[ERROR] Post-reset decode failed: got=%h exp=96", got_msg);
            proto_fail = proto_fail + 1;
        end

        //----------------------------------------------------------------------
        // TEST 5: Exhaustive 1-bit error correction (256 codewords x 16 bits)
        //         Bits 0..13 must be 100% corrected; bits 14..15 are the final
        //         unterminated symbol where 1-bit flip causes exact distance-1 tie.
        //----------------------------------------------------------------------
        $display("=== TEST 5: Single-bit Error Correction (256 x 16 = 4096 cases) ===");
        for (m = 0; m < 256; m = m + 1) begin
            orig_enc = conv_encode(m[7:0]);
            for (bit_i = 0; bit_i < 16; bit_i = bit_i + 1) begin
                run_decode_pulse(orig_enc ^ (16'd1 << bit_i), got_msg);
                if (bit_i < 14) begin
                    if (got_msg === m[7:0]) err1_pass = err1_pass + 1;
                    else begin
                        $display("[FAIL-1BIT] msg=%b flip_bit=%0d got=%b",
                                 m[7:0], bit_i, got_msg);
                        err1_fail = err1_fail + 1;
                    end
                end else begin
                    if (got_msg === m[7:0]) err1_tail_pass = err1_tail_pass + 1;
                    else err1_tail_fail = err1_tail_fail + 1;
                end
            end
        end
        $display("1-bit error (bits 0..13):  %0d/%0d PASS (%0d FAIL)",
                 err1_pass, err1_pass + err1_fail, err1_fail);
        $display("1-bit error (bits 14..15, unterminated tail ties): %0d/%0d match",
                 err1_tail_pass, err1_tail_pass + err1_tail_fail);

        //----------------------------------------------------------------------
        // TEST 6: Worst-case multi-bit corrupted inputs (maximizes toggle coverage)
        //----------------------------------------------------------------------
        $display("=== TEST 6: Multi-bit Corrupted Stress Patterns ===");
        run_decode_pulse(16'hFFFF, got_msg);
        run_decode_pulse(16'h0000, got_msg);
        run_decode_pulse(16'hAAAA, got_msg);
        run_decode_pulse(16'h5555, got_msg);
        run_decode_pulse(16'hF0F0, got_msg);
        run_decode_pulse(16'h0F0F, got_msg);
        run_decode_pulse(16'h3333, got_msg);
        run_decode_pulse(16'hCCCC, got_msg);
        run_decode_pulse(16'hFF00, got_msg);
        run_decode_pulse(16'h00FF, got_msg);

        //----------------------------------------------------------------------
        // Final Summary
        //----------------------------------------------------------------------
        total_fail = file_fail + err1_fail + proto_fail;
        $display("=================================================================");
        if (total_fail == 0) begin
            $display("ALL REQUIRED TESTS PASSED! (File: %0d/%0d, 1-bit[0..13]: %0d/%0d, Proto: PASS)",
                     file_pass, file_pass + file_fail,
                     err1_pass, err1_pass + err1_fail);
        end else begin
            $display("TESTBENCH FAILED! file_fail=%0d err1_fail=%0d proto_fail=%0d",
                     file_fail, err1_fail, proto_fail);
        end
        $display("=================================================================");
        $finish;
    end

endmodule
