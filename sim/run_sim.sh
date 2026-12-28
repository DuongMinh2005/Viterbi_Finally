#!/usr/bin/env bash
#===============================================================================
# Open-source Verification & Regression Script (Icarus Verilog + Verilator)
# Runs:
#   1. Verilator strict lint (-Wall) on Optimized 6-block RTL
#   2. Unit tests: test_bmu, test_acs, test_min
#   3. System regression: Optimized v1 (6 blocks) vs input.txt/output.txt
#   4. Baseline v0 simulation (for before/after comparison)
#   5. Verilator coverage collection -> ../cov_store/ & ../coverage_html/
#===============================================================================
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p logs waves ../cov_store ../coverage_html

echo "=== [1/5] Verilator Lint (-Wall) ==="
verilator --lint-only -Wall --top-module viterbi_top -f filelist.f 2>&1 | tee logs/verilator_lint.log

echo "=== [2/5] Unit Tests ==="
iverilog -Wall -g2001 -o waves/test_bmu.vvp ../rtl/viterbi_bmu.v ../tb/tests/test_bmu.v
vvp waves/test_bmu.vvp +DUMP | tee logs/test_bmu.log

iverilog -Wall -g2001 -o waves/test_acs.vvp ../rtl/viterbi_bmu.v ../rtl/viterbi_acs.v ../tb/tests/test_acs.v
vvp waves/test_acs.vvp +DUMP | tee logs/test_acs.log

iverilog -Wall -g2001 -o waves/test_min.vvp ../rtl/viterbi_min.v ../tb/tests/test_min.v
vvp waves/test_min.vvp +DUMP | tee logs/test_min.log

echo "=== [3/5] System Regression: Optimized v1 (6 blocks) ==="
iverilog -Wall -g2001 -o waves/tb_viterbi_top_opt.vvp -f filelist.f ../tb/tb_top/tb_viterbi_top.v
vvp waves/tb_viterbi_top_opt.vvp +DUMP | tee logs/sim_v1_optimized.log

echo "=== [4/5] System Regression: Baseline v0 ==="
iverilog -Wall -g2001 -o waves/tb_viterbi_top_base.vvp ../docs/baseline_rtl/viterbi_top_baseline.v ../tb/tb_top/tb_viterbi_top.v
vvp waves/tb_viterbi_top_base.vvp | tee logs/sim_v0_baseline.log

echo "=== [5/5] Verilator Coverage ==="
cat << 'EOF' > /tmp/cov_main.cpp
#include "Vtb_viterbi_top.h"
#include "verilated.h"
#include "verilated_cov.h"
int main(int argc, char** argv) {
    VerilatedContext ctx;
    ctx.commandArgs(argc, argv);
    Vtb_viterbi_top top(&ctx);
    while (!ctx.gotFinish()) {
        top.eval();
        if (!top.eventsPending()) break;
        ctx.time(top.nextTimeSlot());
    }
    VerilatedCov::write("../cov_store/viterbi_opt_coverage.dat");
    return 0;
}
EOF
verilator --cc --exe --build --timing --coverage-line --coverage-toggle --coverage-user \
    -Wno-INITIALDLY -Wno-BLKSEQ --top-module tb_viterbi_top \
    -Mdir /tmp/obj_dir_vproj -f filelist.f ../tb/tb_top/tb_viterbi_top.v /tmp/cov_main.cpp >/dev/null
/tmp/obj_dir_vproj/Vtb_viterbi_top > logs/verilator_cov_run.log
rm -rf /tmp/cov_main.cpp /tmp/obj_dir_vproj
echo "Coverage saved to ../cov_store/viterbi_opt_coverage.dat"
