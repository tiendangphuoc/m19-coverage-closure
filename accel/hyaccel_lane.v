// Một làn tăng tốc: nhiều phiên ngắn nối tiếp, mỗi phiên reset lõi rồi chạy tối đa EPLEN chu kỳ với stimulus sinh từ số phiên.
// Nhờ vậy mọi lần chạm bin chỉ cần ghi (số phiên, chu kỳ) là máy tính tái tạo được đúng stimulus, không cần quét trạng thái ra khỏi FPGA.
// Chế độ phát tiền tố: plen chu kỳ đầu lấy v từ RAM (đoạn do bộ giải tìm được), phần sau lại là ngẫu nhiên.
module hyaccel_lane #(parameter EPLEN = 1024, parameter AW = 11) (
  input clk, input rst_n, input go, input stop, input [39:0] ep0, input [31:0] nep, input uniform, input steer, input tab_we, input [5:0] tab_wa, input [5:0] tab_wd, input [AW-1:0] plen,
  input ram_we, input [AW-1:0] ram_wa, input [60:0] ram_wd, input clr, input [628-1:0] clr_mask,
  output reg busy, output reg [47:0] ncyc, output [628-1:0] covered, output reg [9:0] logn, input [9:0] log_ra, output reg [628+55:0] log_rd,
  output [60:0] dbg_v, output dbg_en, output [628-1:0] dbg_hit, output [34:0] dbg_prov);
  reg [39:0] ep; reg [31:0] left; reg [15:0] t; reg [3:0] warm; reg run, dut_rst; reg [628-1:0] sticky; reg [31:0] x [0:3]; integer i;
  wire [628-1:0] hit; wire dead; reg [60:0] ram [0:(1<<AW)-1]; reg [60:0] rq; reg [628+55:0] lg [0:1023];
  function [31:0] xs(input [31:0] a); reg [31:0] q; begin q = a ^ (a << 13); q = q ^ (q >> 17); xs = q ^ (q << 5); end endfunction
  function [31:0] nz(input [31:0] a); nz = (a == 0) ? 32'h1 : a; endfunction
  // cấu hình của phiên: rút từ trạng thái bộ sinh sau khởi động
  reg [2:0] kf; reg kfon; reg [1:0] kreg, kcor, krdy, kirq, kmis;
  wire [31:0] r0 = x[0] + {x[1][15:0], x[1][31:16]}, r1 = x[1] + {x[2][10:0], x[2][31:11]}, r2 = x[2] + {x[3][20:0], x[3][31:21]}, r3 = x[3] + {x[0][6:0], x[0][31:7]};
  reg [4:0] rm; reg [2:0] cor; reg pr, pi, pm; reg [5:0] op, fo; reg [5:0] tab [0:63];   // tab: bảng trọng số lệnh do máy chủ nạp để lái bộ sinh về phía điểm gần trúng
  always @(*) case ({kf, r1[31:29]})
      {3'd0, 3'd0}: fo = 6'd14;
      {3'd0, 3'd1}: fo = 6'd16;
      {3'd0, 3'd2}: fo = 6'd15;
      {3'd0, 3'd3}: fo = 6'd17;
      {3'd0, 3'd4}: fo = 6'd10;
      {3'd0, 3'd5}: fo = 6'd11;
      {3'd0, 3'd6}: fo = 6'd12;
      {3'd0, 3'd7}: fo = 6'd13;
      {3'd1, 3'd0}: fo = 6'd48;
      {3'd1, 3'd1}: fo = 6'd50;
      {3'd1, 3'd2}: fo = 6'd49;
      {3'd1, 3'd3}: fo = 6'd47;
      {3'd1, 3'd4}: fo = 6'd45;
      {3'd1, 3'd5}: fo = 6'd46;
      {3'd1, 3'd6}: fo = 6'd41;
      {3'd1, 3'd7}: fo = 6'd18;
      {3'd2, 3'd0}: fo = 6'd29;
      {3'd2, 3'd1}: fo = 6'd27;
      {3'd2, 3'd2}: fo = 6'd28;
      {3'd2, 3'd3}: fo = 6'd31;
      {3'd2, 3'd4}: fo = 6'd34;
      {3'd2, 3'd5}: fo = 6'd33;
      {3'd2, 3'd6}: fo = 6'd32;
      {3'd2, 3'd7}: fo = 6'd41;
      {3'd3, 3'd0}: fo = 6'd35;
      {3'd3, 3'd1}: fo = 6'd36;
      {3'd3, 3'd2}: fo = 6'd37;
      {3'd3, 3'd3}: fo = 6'd38;
      {3'd3, 3'd4}: fo = 6'd39;
      {3'd3, 3'd5}: fo = 6'd40;
      {3'd3, 3'd6}: fo = 6'd43;
      {3'd3, 3'd7}: fo = 6'd44;
      {3'd4, 3'd0}: fo = 6'd0;
      {3'd4, 3'd1}: fo = 6'd8;
      {3'd4, 3'd2}: fo = 6'd1;
      {3'd4, 3'd3}: fo = 6'd5;
      {3'd4, 3'd4}: fo = 6'd9;
      {3'd4, 3'd5}: fo = 6'd2;
      {3'd4, 3'd6}: fo = 6'd41;
      {3'd4, 3'd7}: fo = 6'd18;
      {3'd5, 3'd0}: fo = 6'd48;
      {3'd5, 3'd1}: fo = 6'd50;
      {3'd5, 3'd2}: fo = 6'd14;
      {3'd5, 3'd3}: fo = 6'd11;
      {3'd5, 3'd4}: fo = 6'd29;
      {3'd5, 3'd5}: fo = 6'd34;
      {3'd5, 3'd6}: fo = 6'd18;
      {3'd5, 3'd7}: fo = 6'd41;
      {3'd6, 3'd0}: fo = 6'd29;
      {3'd6, 3'd1}: fo = 6'd29;
      {3'd6, 3'd2}: fo = 6'd35;
      {3'd6, 3'd3}: fo = 6'd41;
      {3'd6, 3'd4}: fo = 6'd43;
      {3'd6, 3'd5}: fo = 6'd44;
      {3'd6, 3'd6}: fo = 6'd34;
      {3'd6, 3'd7}: fo = 6'd30;
      {3'd7, 3'd0}: fo = 6'd14;
      {3'd7, 3'd1}: fo = 6'd16;
      {3'd7, 3'd2}: fo = 6'd34;
      {3'd7, 3'd3}: fo = 6'd29;
      {3'd7, 3'd4}: fo = 6'd18;
      {3'd7, 3'd5}: fo = 6'd41;
      {3'd7, 3'd6}: fo = 6'd35;
      {3'd7, 3'd7}: fo = 6'd48;
  endcase
  always @(*) begin
    case (kreg) 0: rm = 5'h1f; 1: rm = 5'h07; 2: rm = 5'h03; default: rm = 5'h01; endcase
    case (kcor) 0: cor = 0; 1: cor = (r2[1:0] == 0) ? r2[4:2] : 0; 2: cor = r2[0] ? r2[4:2] : 0; default: cor = r2[4:2]; endcase
    case (krdy) 0, 1: pr = 1; 2: pr = r2[5]; default: pr = r2[7:5] == 0; endcase
    case (kirq) 0: pi = 0; 1: pi = r2[13:8] == 0; 2: pi = r2[11:8] == 0; default: pi = r2[9:8] == 0; endcase
    case (kmis) 0, 1: pm = 0; 2: pm = r2[17:14] == 0; default: pm = r2[15:14] == 0; endcase
    op = steer ? tab[r1[5:0]] : (kfon && r1[28:27] != 0) ? fo : r1[5:0];
  end
  wire [60:0] vg = {pm, r3[18:16] & {3{pi}}, pr, cor, op, r3[14:10] & rm, r3[9:5] & rm, r3[4:0] & rm, r0};
  // giữ đầu vào bằng 0 khi reset: lõi vẫn chốt irq trong lúc reset
  wire ram_on = t < plen; wire [60:0] v = !(run && dut_rst) ? 61'd0 : ram_on ? rq : vg; wire [AW-1:0] na = (run && dut_rst) ? t[AW-1:0] + 1 : 0;
  always @(posedge clk) if (tab_we) tab[tab_wa] <= tab_wd;
  always @(posedge clk) begin rq <= ram[na]; if (ram_we) ram[ram_wa] <= ram_wd; end
  wire en = run && dut_rst; wire last = (t + 1 == EPLEN) || dead; reg kill;
  pico_mon u (.clk(clk), .rst_n(dut_rst), .v(v), .hit(hit), .dead(dead), .prov(dbg_prov));
  // đường ống: hit được chốt một nhịp trước khi so với sticky
  reg [628-1:0] h1; reg [39:0] e1; reg [15:0] t1; wire [628-1:0] nw = h1 & ~sticky; assign covered = sticky;
  assign dbg_v = v; assign dbg_en = en; assign dbg_hit = hit;
  always @(posedge clk) begin log_rd <= lg[log_ra]; if (nw != 0) lg[logn] <= {nw, t1, e1}; end
  always @(posedge clk) if (!rst_n) begin run <= 0; busy <= 0; dut_rst <= 0; ep <= 0; left <= 0; t <= 0; warm <= 0; sticky <= 0; logn <= 0; ncyc <= 0; h1 <= 0; e1 <= 0; t1 <= 0;
      kf <= 0; kfon <= 0; kreg <= 0; kcor <= 0; krdy <= 0; kirq <= 0; kmis <= 0; kill <= 0; for (i = 0; i < 4; i = i + 1) x[i] <= 1; end
    else begin
      h1 <= en ? hit : 0; e1 <= ep; t1 <= t; ncyc <= ncyc + run; busy <= run || (h1 != 0);
      if (clr) begin sticky <= sticky & ~clr_mask; logn <= 0; end else if (nw != 0) begin sticky <= sticky | nw; logn <= logn + 1; end
      if (stop) kill <= 1;
      if (go && !run) begin run <= 1; busy <= 1; kill <= 0; ep <= ep0; left <= nep; dut_rst <= 0; warm <= 0; t <= 0; ncyc <= 0; end
      else if (run && !dut_rst) begin warm <= warm + 1;
        if (warm == 0) begin x[0] <= nz(ep[31:0] ^ 32'h9E3779B9); x[1] <= nz({ep[15:0], ep[39:24]} ^ 32'h7F4A7C15); x[2] <= nz(~{ep[23:0], ep[39:32]} ^ 32'h2545F491); x[3] <= nz({ep[7:0], ep[31:8]} ^ 32'h6C078965); end
        else if (warm < 7) begin x[0] <= nz(xs(r0)); x[1] <= nz(xs(r1)); x[2] <= nz(xs(r2)); x[3] <= nz(xs(r3)); end   // trộn phi tuyến
        else begin dut_rst <= 1; for (i = 0; i < 4; i = i + 1) x[i] <= xs(x[i]);
          kf <= r0[2:0]; kfon <= !uniform && r0[3]; kreg <= steer ? 1 : uniform ? 0 : r0[5:4]; kcor <= uniform ? 0 : steer ? 2 : r0[7:6]; krdy <= steer ? 0 : uniform ? 2 : r0[9:8]; kirq <= uniform ? 2 : r0[11:10]; kmis <= steer ? 0 : uniform ? 3 : r0[13:12]; end end
      else if (run) begin t <= t + 1; for (i = 0; i < 4; i = i + 1) x[i] <= xs(x[i]);
        if (last) begin t <= 0; warm <= 0; dut_rst <= 0; ep <= ep + 1; left <= left - 1; if (left == 1 || kill) run <= 0; end end
    end
endmodule
