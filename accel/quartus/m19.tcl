# Điều khiển bản FPGA trên DE10-Standard qua cáp USB. Chạy trong thư mục accel/quartus:
#   quartus_stp -t m19.tcl check          so với kết quả mô phỏng đã lưu (expect.txt): phải trùng từng bản ghi
#   quartus_stp -t m19.tcl rand 60        chạy ngẫu nhiên khoảng 60 giây, ghi rand.txt
#   quartus_stp -t m19.tcl play           phát các chuỗi do bộ giải tìm được (stim.txt), đếm bin chạm
# Chưa được thử trên board thật tại thời điểm viết.
set here [file dirname [file normalize [info script]]]
set f [open $here/bins.txt]; set bins [split [string trim [read $f]] "\n"]; close $f; set NC [llength $bins]; set tg 0
proc hexpad {v n} { return [format %0${n}llX $v] }
proc wr {a d} { global tg; set tg [expr {1 - $tg}]
  # ghi dữ liệu và địa chỉ trước, đổi mức bit 79 sau, để không lệch nhịp giữa các bit
  set body "[format %014llX [expr {$d >> 8}]][format %02llX [expr {$d & 255}]]"
  set lo [format %02X $a]; set old [expr {1 - $tg}]
  write_source_data -instance_index 0 -value_in_hex -value "[format %02X [expr {($old << 7) | $a}]]00$body"
  write_source_data -instance_index 0 -value_in_hex -value "[format %02X [expr {($tg << 7) | $a}]]00$body" }
proc rd {w} { wr 11 $w; set h [read_probe_data -instance_index 0 -value_in_hex]; return [string range "00000000000000000$h" end-15 end] }
proc busy {} { set h [read_probe_data -instance_index 0 -value_in_hex]; set t [string index "00000000000000000$h" end-16]; return [expr {"0x$t" & 1}] }
proc clear {} { for {set i 0} {$i < 16} {incr i} { wr 9 0xFFFFFFFFFFFFFFFF }; wr 0 2 }
proc start {ep n cfg plen} { wr 1 $ep; wr 2 $n; wr 3 $cfg; wr 4 $plen; wr 0 1; while {[busy]} { after 20 } }
# trả về danh sách {phiên chu_kỳ {các bin mới}}
proc readlog {} { global NC; set n [expr 0x[rd 33]]; set out {}
  for {set i 0} {$i < $n} {incr i} { wr 10 $i; set w {}; for {set k 0} {$k < 8} {incr k} { lappend w 0x[rd $k] }
    set ep [expr {[lindex $w 0] & 0xFFFFFFFFFF}]; set t [expr {([lindex $w 0] >> 40) & 0xFFFF}]; set b {}
    for {set j 0} {$j < $NC} {incr j} { set p [expr {$j + 56}]; if {([lindex $w [expr {$p / 64}]] >> ($p % 64)) & 1} { lappend b $j } }
    if {[llength $b]} { lappend out [list $ep $t $b] } }
  return $out }
proc show {lg f} { global bins; set n 0; foreach r $lg { foreach b [lindex $r 2] { puts $f "[lindex $r 0] [lindex $r 1] [lindex $bins $b]"; incr n } }; return $n }
set hw [lindex [get_hardware_names] 0]; set dv ""; foreach d [get_device_names -hardware_name $hw] { if {[string match "@2*" $d]} { set dv $d } }
if {$dv eq ""} { set dv [lindex [get_device_names -hardware_name $hw] 0] }
puts "Cáp: $hw, chip: $dv"; start_insystem_source_probe -hardware_name $hw -device_name $dv
set h [read_source_data -instance_index 0 -value_in_hex]; set tg [expr {("0x[string index 00000000000000000000$h end-19]" >> 3) & 1}]   ;# tiếp nối mức bit ghi hiện có trên chip
set id [rd 34]; if {$id ne "4D31390000000001"} { puts "Không thấy thiết kế M19 trên chip (đọc được $id). Đã nạp output_files/m19_de10.sof chưa?"; end_insystem_source_probe; exit 1 }
set cmd [lindex $argv 0]
if {$cmd eq "check"} { clear; start [expr {1 << 32}] 2000 0 0; set f [open $here/board.txt w]; set n [show [readlog] $f]; close $f
  set a [open $here/board.txt]; set b [open $here/expect.txt]; set same [expr {[read $a] eq [read $b]}]; close $a; close $b
  puts "$n bin sau 2000 phiên, [expr 0x[rd 32]] chu kỳ. [expr {$same ? {TRÙNG KHỚP với mô phỏng} : {KHÁC mô phỏng, hãy gửi board.txt}}]"
} elseif {$cmd eq "rand"} { set s [lindex $argv 1]; clear; set ep [expr {11 << 32}]; set t0 [clock milliseconds]; set cyc 0; set f [open $here/rand.txt w]; set tot 0
  while {[clock milliseconds] - $t0 < $s * 1000} { start $ep 200000 0 0; set ep [expr {$ep + 200000}]; set cyc [expr {$cyc + "0x[rd 32]"}] }
  set tot [show [readlog] $f]; close $f; set dt [expr {([clock milliseconds] - $t0) / 1000.0}]; puts "$tot / $NC bin, $cyc chu kỳ trong $dt giây ([format %.1f [expr {$cyc / $dt / 1e6}]] triệu chu kỳ/giây). Chi tiết: rand.txt"
} elseif {$cmd eq "play"} { set f [open $here/stim.txt]; set ok 0; set n 0
  while {[gets $f line] >= 0} { set w [split $line]; set name [lindex $w 0]; set v [lrange $w 1 end]; clear; wr 5 0; foreach x $v { wr 6 0x$x }; start 1 1 0 [llength $v]; set hit 0
    foreach r [readlog] { foreach b [lindex $r 2] { if {[lindex $bins $b] eq $name} { set hit 1 } } }; incr n; incr ok $hit; puts "$name: [expr {$hit ? {chạm} : {KHÔNG chạm}}]" }
  close $f; puts "$ok / $n chuỗi của bộ giải chạm đúng bin trên board"
} else { puts "Dùng: check | rand <giây> | play" }
end_insystem_source_probe
