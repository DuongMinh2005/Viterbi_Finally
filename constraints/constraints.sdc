#===============================================================================
# File        : constraints.sdc
# Design      : viterbi_top (K=3, R=1/2 Viterbi Decoder)
# Description : Timing constraints for Synthesis (Cadence Genus) & PnR (Innovus)
#               Requirement: min 200 MHz (5.0 ns). Target pushed to 2.0 ns
#               (500 MHz) for "Highest frequency win" optimization.
#===============================================================================

set CLK_NAME      "clk"
set CLK_PERIOD    2.0
set CLK_UNCERT    0.15
set IO_DELAY_IN   0.40
set IO_DELAY_OUT  0.40

# Primary clock definition
create_clock -name $CLK_NAME -period $CLK_PERIOD [get_ports clk]
set_clock_uncertainty $CLK_UNCERT [get_clocks $CLK_NAME]
set_clock_transition  0.10 [get_clocks $CLK_NAME]

# Input/output external delays (relative to clk)
set_input_delay  $IO_DELAY_IN  -clock $CLK_NAME [get_ports {viterbi_enable input_data[*]}]
set_output_delay $IO_DELAY_OUT -clock $CLK_NAME [get_ports {output_data[*] output_done}]

# Asynchronous active-low reset (false path for synchronous recovery check)
set_false_path -from [get_ports rstn]

# Drive & load assumptions (SkyWater 130nm HD typical)
set_driving_cell -lib_cell sky130_fd_sc_hd__buf_2 [all_inputs]
set_load 0.02 [all_outputs]

# Fanout & transition DRC constraints
set_max_fanout 16 [current_design]
set_max_transition 0.50 [current_design]
