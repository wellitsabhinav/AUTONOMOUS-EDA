set platform /OpenROAD-flow-scripts/flow/platforms/sky130hd
set_thread_count 2
read_lef $platform/lef/sky130_fd_sc_hd.tlef
read_lef $platform/lef/sky130_fd_sc_hd_merged.lef
read_liberty $platform/lib/sky130_fd_sc_hd__tt_025C_1v80.lib

proc save_global_route_checkpoint {command operation} {
  if {[catch {write_db /work/global-route.odb} message]} {
    puts "RF_GLOBAL_ROUTE_CHECKPOINT_UNAVAILABLE $message"
  } else {
    puts "RF_GLOBAL_ROUTE_CHECKPOINT_SAVED"
  }
}
trace add execution ::detailed_route enter save_global_route_checkpoint

set fillers {}
foreach size {8 4 2 1} {
  lappend fillers sky130_fd_sc_hd__fill_$size
}
generate_ram -name ibex_rf_32x32_2r1w \
  -num_words 32 -word_size 32 -mask_size 32 \
  -rw_ports 0 -r_ports 2 -w_ports 1 \
  -storage_cell sky130_fd_sc_hd__dfbbp_1 \
  -read_style and_or -zero_word 0 -reset_value 0 \
  -register_read_address 0 -write_style mux \
  -power_net_name VPWR -ground_net_name VGND \
  -routing_layer {met1 0.48} -ver_layer {met2 0.48 40} -hor_layer {met3 0.48 20} \
  -filler_cells $fillers -tapcell sky130_fd_sc_hd__tap_1 -max_tap_dist 15 \
  -write_behavioral_verilog /work/behavioral.v

write_db /work/macro.odb
write_def /work/macro.def
write_abstract_lef -bloat_occupied_layers /work/macro.lef
puts "RF_ROUTE_OUTPUT_SAVED"
