// Testbench chung cho ModelSim / Questa / Icarus (-g2012).
// Đọc stimulus từ file text do Python sinh (+STIM=...), ghi trace (+TRACE=...).
// Định dạng stimulus: dòng 1 = số test; mỗi test: số chu kỳ, rồi từng word input (hex).
// Mỗi chu kỳ: áp input -> lấy mẫu output (trước cạnh) -> cạnh lên. Thêm 1 mẫu cuối.
// Scoreboard và functional coverage chạy trong Python trên trace (dùng chung với luồng Verilator),
// nên kết quả của hai simulator so sánh trực tiếp được.
`timescale 1ns/1ps
module tb_top;
  reg clk = 0, rst_n = 0;
  reg [31:0] v;
  wire [31:0] o0, o1, o2;
`ifdef IP_FIFO
  `include "io_fifo.svh"
`elsif IP_CACHE
  `include "io_cache.svh"
`elsif IP_UART
  `include "io_uart.svh"
`endif
  integer fi, fo, nt, nc, t, c, r;
  reg [1023:0] stim_f, trace_f, vcd_f;
  task tick; begin #5 clk = 1; #5 clk = 0; end endtask
  task dump; begin
    #1;
    if (NOUT == 1) $fdisplay(fo, "%b", o0);
    else if (NOUT == 2) $fdisplay(fo, "%b %b", o0, o1);
    else $fdisplay(fo, "%b %b %b", o0, o1, o2);
  end endtask
  initial begin
    if (!$value$plusargs("STIM=%s", stim_f)) stim_f = "stim.txt";
    if (!$value$plusargs("TRACE=%s", trace_f)) trace_f = "trace.txt";
    // +VCD=<file>: ghi waveform dạng VCD (make wave); không ảnh hưởng trace
    if ($value$plusargs("VCD=%s", vcd_f)) begin $dumpfile(vcd_f); $dumpvars(0, tb_top); end
    fi = $fopen(stim_f, "r"); fo = $fopen(trace_f, "w");
    r = $fscanf(fi, "%d\n", nt);
    for (t = 0; t < nt; t = t + 1) begin
      r = $fscanf(fi, "%d\n", nc);
      $fdisplay(fo, "T %0d", nc);
      v = 0; rst_n = 0; #1; tick; tick; rst_n = 1; #1;
      for (c = 0; c < nc; c = c + 1) begin
        r = $fscanf(fi, "%h\n", v);
        dump;
        tick;
      end
      v = 0; dump;
    end
    $fclose(fo); $fclose(fi);
    $finish;
  end
endmodule
