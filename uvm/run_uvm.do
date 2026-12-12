# Chạy môi trường UVM (uvm/) trên ModelSim / Questa.
# Đứng trong thư mục sim/ của repo rồi gõ (trong cửa sổ Transcript của ModelSim, hoặc vsim -c -do "..."):
#
#   do ../uvm/run_uvm.do fifo                 stimulus Python ở out/uvm_fifo/stim.txt (make uvm-msim tự sinh)
#   do ../uvm/run_uvm.do cache rand           test ngẫu nhiên thuần UVM, không cần Python (m19_rand_test)
#   do ../uvm/run_uvm.do uart BUG_3           bản có lỗi cấy BUG_3, stimulus ở out/uvm_uart_BUG_3/stim.txt
#   do ../uvm/run_uvm.do fifo nocg            bỏ covergroup (bản ModelSim/Questa không hỗ trợ covergroup)
#   do ../uvm/run_uvm.do fifo rand norand     m19_rand_test nhưng không gọi randomize() (thiếu license)
#   do ../uvm/run_uvm.do fifo gui             mở dạng sóng sau khi chạy
#
# Thư viện UVM: biên dịch một lần từ mã nguồn UVM có sẵn trong bản cài ModelSim/Questa
# (<cài đặt>/verilog_src/uvm-1.2/src) với +define+UVM_NO_DPI, vào thư viện sim/work_uvm_lib.
# Muốn dùng UVM khác: gõ "set UVM_SRC C:/duong/dan/uvm/src" trước lệnh do.
#
# Kết quả: out/uvm_<ip>[_BUG_n]/trace.txt, sb.txt, cov.txt; log ở log/uvm_<...>_compile.log, _sim.log.
# So với Python: python ../uvm/check_uvm_out.py <ip> out/uvm_<ip> (make uvm-msim làm sẵn bước này).

# dừng script; ở chế độ -c thì thoát vsim với mã lỗi để make biết
if {[batch_mode]} { onerror {quit -f -code 1} }   ;# lỗi vlog/vsim ở chế độ -c: thoát, không treo
proc m19_fail {msg} { echo $msg; if {[batch_mode]} { quit -f -code 1 }; abort }

if {$argc < 1} {
  echo "Cach dung: do ../uvm/run_uvm.do <fifo|cache|uart|fifo_oss> \[rand\] \[BUG_n\] \[nocg\] \[norand\] \[gui\]"
  if {[batch_mode]} { quit -f -code 1 }
  abort
}
set ip $1
set nargs $argc
set opts {}
for {set i 2} {$i <= $nargs} {incr i} { shift; lappend opts $1 }

set root ..
set test m19_file_test
set bug ""
set defs [list +define+UVM_NO_DPI +define+IP_[string toupper $ip]]
set gui 0
foreach o $opts {
  switch -glob -- $o {
    rand    { set test m19_rand_test }
    nocg    { lappend defs +define+M19_NO_CG }
    norand  { lappend defs +define+M19_NO_RAND }
    gui     { set gui 1 }
    BUG_*   { set bug $o; lappend defs +define+$o }
    default { echo "Bo qua tham so khong biet: $o" }
  }
}
set run uvm_$ip[expr {$bug ne "" ? "_$bug" : ""}]
set out out/$run
set lib work_$run
file mkdir $out
file mkdir log

# ---------- mô phỏng ----------
set args [list +UVM_TESTNAME=$test +TRACE=$out/trace.txt +SB=$out/sb.txt +COV=$out/cov.txt]
if {$test eq "m19_file_test"} {
  if {![file exists $out/stim.txt]} {
    m19_fail "Chua co $out/stim.txt. Sinh bang: make uvm-msim IP=$ip (trong WSL), hoac chay che do 'rand'."
  }
  lappend args +STIM=$out/stim.txt
} else {
  lappend args +NTESTS=20 +NCYC=1000
}

# ---------- tìm mã nguồn UVM ----------
if {![info exists UVM_SRC] || $UVM_SRC eq ""} {
  set UVM_SRC ""
  if {[info exists env(MODEL_TECH)]} {
    foreach v {uvm-1.2 uvm-1.1d} {
      set d [file normalize $env(MODEL_TECH)/../verilog_src/$v/src]
      if {[file exists $d/uvm_pkg.sv]} { set UVM_SRC $d; break }
    }
  }
}
if {$UVM_SRC eq "" || ![file exists $UVM_SRC/uvm_pkg.sv]} {
  m19_fail "KHONG TIM THAY uvm_pkg.sv. Go: set UVM_SRC <thu muc chua uvm_pkg.sv> roi chay lai."
}
echo "UVM: $UVM_SRC"

# ---------- biên dịch thư viện UVM (một lần) ----------
set uvmlib work_uvm_lib
if {![file exists $uvmlib/_info]} {
  if {[file exists $uvmlib]} { vdel -lib $uvmlib -all }
  vlib $uvmlib
  vlog -work $uvmlib -sv -timescale 1ns/1ps +define+UVM_NO_DPI +incdir+$UVM_SRC $UVM_SRC/uvm_pkg.sv \
       -l log/uvm_lib_compile.log
}

# ---------- biên dịch DUT + testbench UVM ----------
set dutdir $root/duts/$ip
set srcs {}
if {[file exists $dutdir/srcs.txt]} {
  set fh [open $dutdir/srcs.txt]
  foreach l [split [read $fh] "\n"] { set l [string trim $l]; if {$l ne ""} { lappend srcs $dutdir/$l } }
  close $fh
} else {
  set srcs [lsort [glob $dutdir/*.v]]
}
if {[file exists $lib]} { vdel -lib $lib -all }
vlib $lib
eval vlog -work $lib -sv -timescale 1ns/1ps -L $uvmlib $defs +incdir+$UVM_SRC +incdir+$root/uvm \
     +incdir+$root/tb +incdir+$dutdir $srcs \
     $root/uvm/m19_if.sv $root/uvm/m19_pkg.sv $root/uvm/m19_top.sv -l log/${run}_compile.log

# ---------- mô phỏng ----------
set vopt [expr {$gui ? "-voptargs=+acc" : ""}]
eval vsim -lib $lib -L $uvmlib $vopt -onfinish stop m19_top $args -l log/${run}_sim.log
if {$gui} { add wave -r /m19_top/* }
run -all
echo "Xong $run: ket qua o sim/$out (trace.txt, sb.txt, cov.txt), log o sim/log/${run}_sim.log"
if {[batch_mode]} { quit -f }
