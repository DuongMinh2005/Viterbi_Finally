#!/usr/bin/env bash
# Ready-to-run Cadence Xcelium script (for university lab environment)
set -e
mkdir -p logs waves cov_work

xrun -64bit -sv -access +rwc \
    -f filelist.f \
    ../tb/tb_top/tb_viterbi_top.v \
    ../tb/sva/viterbi_sva.sv \
    ../tb/sva/viterbi_bind.sv \
    -coverage all -covoverwrite \
    -covworkdir ../cov_store \
    -covtest viterbi_regression \
    -l logs/xrun_viterbi_top.log
