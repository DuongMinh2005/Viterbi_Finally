#===============================================================================
# File        : synthesis.tcl
# Tool        : Cadence Genus (for SkyWater 130nm lab environment)
# Description : Synthesizes viterbi_top (6 hierarchical blocks) with SDC
#               constraints and writes netlist, post-synth SDC, and PPA reports.
#===============================================================================

set DESIGN      "viterbi_top"
set RTL_DIR     "../rtl"
set LIB_DIR     "../lib"
set LEF_DIR     "../lef"
set SDC_FILE    "../constraints/constraints.sdc"
set OUT_DIR     "./outputs"
set RPT_DIR     "./reports"

file mkdir $OUT_DIR $RPT_DIR

# 1. Library setup (update filename to match installed Sky130 liberty/LEF)
set_db init_lib_search_path "$LIB_DIR $LEF_DIR"
set_db library sky130_fd_sc_hd__tt_025C_1v80.lib
set_db lef_library {sky130_fd_sc_hd.tlef sky130_fd_sc_hd.lef}

# 2. Read RTL (all 6 submodule blocks + top wrapper)
read_hdl -language v2001 [list \
    $RTL_DIR/viterbi_fsm.v \
    $RTL_DIR/viterbi_pmu.v \
    $RTL_DIR/viterbi_bmu.v \
    $RTL_DIR/viterbi_acs.v \
    $RTL_DIR/viterbi_min.v \
    $RTL_DIR/viterbi_traceback.v \
    $RTL_DIR/viterbi_top.v \
]

# 3. Elaborate & check
elaborate $DESIGN
check_design -unresolved

# 4. Read timing constraints
read_sdc $SDC_FILE

# 5. Keep 6-block hierarchy for backend floorplan (>= 5 blocks requirement)
set_db auto_ungroup none

# 6. Synthesize with high effort for PPA optimization
set_db syn_generic_effort high
set_db syn_map_effort     high
set_db syn_opt_effort     high

syn_generic
syn_map
syn_opt

# 7. Export netlist and post-synthesis SDC
write_hdl > $OUT_DIR/${DESIGN}_netlist.v
write_sdc > $OUT_DIR/${DESIGN}_post.sdc

# 8. Export reports
report_timing -max_paths 10 > $RPT_DIR/timing.rpt
report_area   -depth 2      > $RPT_DIR/area.rpt
report_power  -depth 2      > $RPT_DIR/power.rpt
report_gates                > $RPT_DIR/gates.rpt
report_qor                  > $RPT_DIR/qor.rpt

puts "=== Synthesis complete for $DESIGN ==="
exit
