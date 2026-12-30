// Khung tăng tốc trên FPGA cho axi_cdma: bộ sinh stimulus ngẫu nhiên có ràng buộc (LFSR + ngưỡng), DUT, monitor coverage (fm_axi_cdma,
// sinh bởi hybrid/monitors.py) và thanh ghi hit tích lũy. Giao tiếp thanh ghi kiểu Avalon-MM (nối cầu HPS-FPGA hoặc JTAG-to-Avalon).
// Thanh ghi ghi: 0 {start(bit0), src từ RAM(bit1)}; 1 seed; 2 số chu kỳ; 3..5 ngưỡng 8 bit của 11 bit Bernoulli; 6 chế độ địa chỉ/độ dài;
//                7 địa chỉ RAM; 8 dữ liệu RAM (tự tăng địa chỉ). Đọc: 0 {busy}; 1 chu kỳ đã chạy; 8..10 hit tích lũy.
module hycov_fpga_axi_cdma #(parameter AW = 11) (
  input clk, input rst_n, input wr, input [3:0] adr, input [31:0] wdata, output reg [31:0] rdata, output [31:0] dbg_v, output dbg_run);
  reg run, use_ram, dut_rst_n; reg [31:0] seed, ncyc, cyc, thr0, thr1, thr2, mode; reg [AW-1:0] ra; reg [70:0] sticky; reg [1:0] pre;
  reg [31:0] ram [0:(1<<AW)-1]; reg [31:0] rq; wire [70:0] hit;
  // 4 thanh ghi xorshift32 độc lập -> 128 bit ngẫu nhiên mỗi chu kỳ
  reg [31:0] x [0:3]; integer i;
  function [31:0] xs(input [31:0] a); reg [31:0] b; begin b = a ^ (a << 13); b = b ^ (b >> 17); xs = b ^ (b << 5); end endfunction
  wire [127:0] r = {x[3], x[2], x[1], x[0]};
  wire [87:0] th = {thr2[23:0], thr1, thr0}; wire [10:0] b;
  genvar g; generate for (g = 0; g < 11; g = g + 1) begin : bern
    assign b[g] = (th[8*g +: 8] == 8'hff) || (r[8*g +: 8] < th[8*g +: 8]); end endgenerate
  // mode: [0]/[1] src rand / giá trị bit 6, [2]/[3] dst như vậy, [4] căn từ, [12:5] mặt nạ độ dài, [20:13] OR độ dài
  wire [6:0] s = {mode[0] ? r[94] : mode[1], r[93:90], r[89:88] & {2{!mode[4]}}}, d = {mode[2] ? r[101] : mode[3], r[100:97], r[96:95] & {2{!mode[4]}}};
  wire [7:0] ln = (r[109:102] & mode[12:5]) | mode[20:13];
  wire [31:0] vg = {1'b0, r[110], b[6], b[6] & r[111] | b[7], b[5:1], ln, d, s, b[0]};
  wire [31:0] v = !run ? 32'd0 : use_ram ? rq : vg;
  assign dbg_v = v; assign dbg_run = run;
  wire [AW-1:0] na = (run && use_ram) ? cyc[AW-1:0] + 1 : (pre != 0) ? 0 : ra;
  always @(posedge clk) begin rq <= ram[na]; if (wr && adr == 8) ram[ra] <= wdata; end
  always @(posedge clk) if (!rst_n) begin run <= 0; use_ram <= 0; dut_rst_n <= 0; seed <= 1; ncyc <= 0; cyc <= 0; thr0 <= 0; thr1 <= 0; thr2 <= 0;
      mode <= 0; ra <= 0; sticky <= 0; pre <= 0; for (i = 0; i < 4; i = i + 1) x[i] <= i + 1; end
    else begin
      if (wr) case (adr) 1: seed <= wdata; 2: ncyc <= wdata; 3: thr0 <= wdata; 4: thr1 <= wdata; 5: thr2 <= wdata; 6: mode <= wdata; 7: ra <= wdata[AW-1:0];
        8: ra <= ra + 1; 9: sticky <= 0; default: ; endcase
      if (wr && adr == 0 && wdata[0]) begin pre <= 3; dut_rst_n <= 0; use_ram <= wdata[1]; cyc <= 0;
        x[0] <= seed ^ 32'h9E3779B9; x[1] <= {seed[15:0], seed[31:16]} ^ 32'h7F4A7C15; x[2] <= ~seed ^ 32'h2545F491; x[3] <= {seed[7:0], seed[31:8]} ^ 32'h6C078965; end
      else if (pre != 0) begin pre <= pre - 1; if (pre == 1) begin dut_rst_n <= 1; run <= 1; end end
      else if (run) begin sticky <= sticky | hit; cyc <= cyc + 1; for (i = 0; i < 4; i = i + 1) x[i] <= xs(x[i]); if (cyc + 1 == ncyc) run <= 0; end
    end
  always @(*) case (adr) 0: rdata = {31'd0, run || pre != 0}; 1: rdata = cyc; 8: rdata = sticky[31:0]; 9: rdata = sticky[63:32]; 10: rdata = {25'd0, sticky[70:64]};
    default: rdata = 32'd0; endcase
  fm_axi_cdma u (.clk(clk), .rst_n(dut_rst_n), .v(v), .hit(hit));
endmodule
