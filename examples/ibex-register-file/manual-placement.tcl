proc corners {rectangle} {
  return [list [$rectangle xMin] [$rectangle yMin] [$rectangle xMax] [$rectangle yMax]]
}

read_db $::env(AEDA_MANUAL_ODB)
set block [ord::get_db_block]
set stream [open /work/$::env(AEDA_MANUAL_GEOMETRY) w]
puts $stream [join [list design [$block getName] [$block getDbUnitsPerMicron] {*}[corners [$block getDieArea]]] "\t"]
foreach inst [$block getInsts] {
  if {![$inst isPlaced]} { continue }
  set master [$inst getMaster]
  set model [$master getName]
  set name [$inst getName]
  set type logic
  if {[string match "gen_regfile_ff.register_file_i.*" $name] || $model eq "sky130_fd_sc_hd__dfbbp_1"} {
    set type storage
  }
  if {[$master getType] ni {CORE CORE_TIEHIGH CORE_TIELOW} || [string match "*__tap_*" $model] || [string match "*__tapvpwrvgnd_*" $model]} {
    set type physical
  }
  puts $stream [join [list cell $type {*}[corners [$inst getBBox]]] "\t"]
}
close $stream
