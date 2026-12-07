// Top của testbench UVM. Chọn IP lúc biên dịch: +define+IP_FIFO | IP_CACHE | IP_UART
// (giống tb/tb_top.sv). DUT được nối bằng đúng file tb/io_<ip>.svh dùng cho ModelSim/Icarus.
`timescale 1ns/1ps
module m19_top;
  import uvm_pkg::*;
  import m19_pkg::*;
  m19_if vif();
  wire clk = vif.clk;
  wire rst_n = vif.rst_n;
  wire [31:0] v = vif.v;
  wire [31:0] o0, o1, o2;
`ifdef IP_FIFO
  `include "io_fifo.svh"
`elsif IP_CACHE
  `include "io_cache.svh"
`elsif IP_FIFO_OSS
  `include "io_fifo_oss.svh"
`elsif IP_UART
  `include "io_uart.svh"
`endif
  assign vif.o0 = o0;
  assign vif.o1 = o1;
  assign vif.o2 = o2;
  initial begin
    uvm_config_db#(virtual m19_if)::set(null, "*", "vif", vif);
    run_test("m19_file_test");   // đổi bằng +UVM_TESTNAME=m19_rand_test
  end
endmodule
