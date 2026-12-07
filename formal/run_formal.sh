#!/bin/bash
# Chứng minh bin unreachable bằng k-induction (yosys + yosys-smtbmc + z3). Dùng: bash formal/run_formal.sh
cd "$(dirname "$0")/.."
run() { # file top depth
  local f=$1 top=$2 k=$3 out=formal/out_$2
  mkdir -p $out
  yosys -q -p "read_verilog -formal -DFORMAL $f; prep -top $top; async2sync; dffunmap; write_smt2 -wires $out/m.smt2" || return 1
  echo "== $top: BMC $k bước"; yosys-smtbmc -s z3 -t $k $out/m.smt2 | tail -1
  echo "== $top: k-induction $k bước"; yosys-smtbmc -s z3 -i -t $k $out/m.smt2 | tail -1
}
run duts/fifo/fifo.v fifo 4
run duts/cache/cache.v cache 4
run duts/uart/uart.v uart 6
# IP mã nguồn mở (RTL gốc, không sửa): bin rx_ovr_and_ferr
out=formal/out_uart_oss; mkdir -p $out
U=duts/uart_oss/upstream
yosys -q -p "read_verilog -formal $U/uart.v $U/uart_tx.v $U/uart_rx.v formal/uart_oss_unreach.v; prep -top uart_oss_unreach; async2sync; dffunmap; write_smt2 -wires $out/m.smt2" &&
{ echo "== uart_oss: BMC 20 bước"; yosys-smtbmc -s z3 -t 20 $out/m.smt2 | tail -1
  echo "== uart_oss: k-induction 2 bước"; yosys-smtbmc -s z3 -i -t 2 $out/m.smt2 | tail -1; }
