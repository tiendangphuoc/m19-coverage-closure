# Chạy môi trường UVM (uvm/) trên ModelSim / Questa.
# Đứng trong thư mục sim/ của repo rồi gõ (trong cửa sổ Transcript của ModelSim, hoặc vsim -c -do "..."):
#
#   do ../uvm/run_uvm.do fifo                 stimulus Python ở out/uvm_fifo/stim.txt (make uvm-msim tự sinh)
#   do ../uvm/run_uvm.do cache rand           test ngẫu nhiên thuần UVM, không cần Python (m19_rand_test)
#   do ../uvm/run_uvm.do uart BUG_3           bản có lỗi cấy BUG_3, stimulus ở out/uvm_uart_BUG_3/stim.txt
#   do ../uvm/run_uvm.do fifo nocg            bỏ covergroup (bản ModelSim/Questa không hỗ trợ covergroup)
#   do ../uvm/run_uvm.do fifo rand norand     m19_rand_test nhưng không gọi randomize() (thiếu license)
#   do ../uvm/run_uvm.do fifo gui             mở dạng sóng sau khi chạy
#   do ../uvm/run_uvm.do fifo compileonly     chỉ biên dịch (dùng bởi core/sim.py, UVM_SIM=modelsim)
#
# Thư viện UVM: mặc định dùng UVM 1.2 biên dịch sẵn trong bản cài (<cài đặt>/uvm-1.2, đã có sẵn
# uvm_dpi.dll và dpiexportobj nên KHÔNG cần trình biên dịch C). Mã nguồn <cài đặt>/verilog_src/uvm-1.2/src
# chỉ dùng cho uvm_macros.svh.
#   do ../uvm/run_uvm.do fifo uvmsrc        tự biên dịch UVM từ mã nguồn với +define+UVM_NO_DPI vào
#                                           sim/work_uvm_lib (dùng khi bản cài không có uvm-1.2 biên dịch sẵn;
#                                           vsim có thể đòi trình biên dịch C, lỗi vsim-7019)
# Muốn chỉ đường khác: "set UVM_SRC <thư mục uvm_pkg.sv>" / "set UVM_PRE <thư mục uvm-1.2 biên dịch sẵn>" trước lệnh do.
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
set defs [list +define+IP_[string toupper $ip]]
set gui 0
set compileonly 0
set uvmsrc 0
foreach o $opts {
  switch -glob -- $o {
    rand    { set test m19_rand_test }
    nocg    { lappend defs +define+M19_NO_CG }
    norand  { lappend defs +define+M19_NO_RAND }
    gui     { set gui 1 }
    uvmsrc  { set uvmsrc 1 }
    compileonly { set compileonly 1 }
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
  if {!$compileonly && ![file exists $out/stim.txt]} {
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

# ---------- thư viện UVM ----------
if {![info exists UVM_PRE] || $UVM_PRE eq ""} {
  # <cài đặt>/verilog_src/uvm-1.2/src -> <cài đặt>/uvm-1.2
  set UVM_PRE [file dirname [file dirname [file dirname $UVM_SRC]]]/[file tail [file dirname $UVM_SRC]]
}
if {!$uvmsrc && [file exists $UVM_PRE/_info]} {
  # UVM biên dịch sẵn (có DPI dựng sẵn). Đặt tên logic m19_uvm trong sim/modelsim.ini
  # (tên mtiUvm có sẵn của bản cài trỏ tới uvm-1.1d, không dùng).
  vmap m19_uvm $UVM_PRE
  set uvmlib m19_uvm
  echo "UVM bien dich san: $UVM_PRE"
} else {
  if {!$uvmsrc} { echo "Khong thay UVM bien dich san o $UVM_PRE, tu bien dich tu ma nguon" }
  lappend defs +define+UVM_NO_DPI
  set uvmlib work_uvm_lib
  if {![file exists $uvmlib/_info]} {
    if {[file exists $uvmlib]} { vdel -lib $uvmlib -all }
    vlib $uvmlib
    vlog -work $uvmlib -sv -timescale 1ns/1ps +define+UVM_NO_DPI +incdir+$UVM_SRC $UVM_SRC/uvm_pkg.sv \
         -l log/uvm_lib_compile.log
  }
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

# compileonly: chỉ biên dịch (core/sim.py gọi khi dùng ModelSim làm simulator cho vòng lặp đóng coverage,
# rồi tự chạy vsim cho từng lô). Ghi tên thư viện UVM để Python dùng lại.
set fh [open $out/uvmlib.txt w]; puts $fh $uvmlib; close $fh
if {$compileonly} {
  echo "Da bien dich $run (thu vien UVM: $uvmlib)"
  if {[batch_mode]} { quit -f }
  return
}

# ---------- mô phỏng ----------
set vopt [expr {$gui ? "-voptargs=+acc" : ""}]
# -nodpiexports: không dựng lớp vỏ C cho các hàm DPI export (cần gcc, ModelSim SE cho Windows không kèm gcc,
# lỗi vsim-7019). Không có mã C nào của đồ án gọi export. Bỏ bằng "set M19_DPIEXP {}" trước lệnh do.
if {![info exists M19_DPIEXP]} { set M19_DPIEXP -nodpiexports }
eval vsim -lib $lib -L $uvmlib $vopt $M19_DPIEXP -onfinish stop m19_top $args -l log/${run}_sim.log
if {$gui} { add wave -r /m19_top/* }
run -all
echo "Xong $run: ket qua o sim/$out (trace.txt, sb.txt, cov.txt), log o sim/log/${run}_sim.log"
if {[batch_mode]} { quit -f }
