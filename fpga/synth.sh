#!/bin/bash
# Ước lượng tài nguyên Cyclone V bằng Yosys (synth_intel_alm, chưa phải Quartus; không có định thời). Dùng: bash fpga/synth.sh > fpga/synth.log
cd "$(dirname "$0")/.."
run() { local F; F=$(echo $3); echo "== $1"; yosys -p "read_verilog -sv $F; synth_intel_alm -family cyclonev -top $2; tee -o build/fpga/$2.txt stat" > build/fpga/$2.log 2>&1 || { tail -3 build/fpga/$2.log; return; }
  awk '/=== design hierarchy|=== '$2' ===/{p=1} p' build/fpga/$2.txt | grep -E "MISTRAL|\\$|cells" ; }
S() { ls build/hybrid/$1/syn_*.v; }
mkdir -p build/fpga
run fifo fifo "$(S fifo)"; run cache cache "$(S cache)"; run uart uart "$(S uart)"; run uart_oss uart "$(ls build/hybrid/uart_oss/syn_uart*.v | grep -v top)"
run axi_cdma axi_cdma_top "$(S axi_cdma)"
for i in fifo cache uart uart_oss axi_cdma; do run "$i + monitor" fm_$i "$(S $i) build/hybrid/$i/fm_$i.v"; done
run "khung FPGA axi_cdma" hycov_fpga_axi_cdma "$(S axi_cdma) build/hybrid/axi_cdma/fm_axi_cdma.v fpga/hycov_fpga_axi_cdma.v"
