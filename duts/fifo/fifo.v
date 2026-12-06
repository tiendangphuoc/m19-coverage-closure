// FIFO đồng bộ có ngưỡng almost-full/empty cấu hình được, flush, cờ lỗi sticky.
// Lỗi cấy: định nghĩa BUG_1..BUG_8 khi build (bộ lỗi giữ lại, không dùng để chỉnh phương pháp).
module fifo #(parameter W = 8, parameter AW = 5) (
  input              clk, rst_n,
  input              push, pop, flush, clr_err,
  input  [W-1:0]     din,
  input  [AW-1:0]    cfg_af,   // almost_full khi count >= cfg_af+1  (1..D)
  input  [AW-1:0]    cfg_ae,   // almost_empty khi count <= cfg_ae
  output [W-1:0]     dout,
  output             full, empty, almost_full, almost_empty,
  output reg         overflow, underflow,
  output [AW:0]      count
);
  localparam D = 1 << AW;
  reg [W-1:0] mem [0:D-1];
  reg [AW:0] wp, rp;
  reg [3:0] ppf;   // đếm push+pop liên tiếp khi full (chỉ dùng cho BUG_10)
  wire [AW:0] cnt = wp - rp;
  assign count = cnt;
`ifdef BUG_1
  assign full  = (cnt >= D-1);                 // full sớm 1 phần tử
`else
  assign full  = (cnt == D);
`endif
  assign empty = (cnt == 0);
`ifdef BUG_2
  assign almost_full  = (cnt >  {1'b0,cfg_af} + 1);   // so sánh > thay vì >=
`elsif BUG_9
  assign almost_full  = (cfg_af == D-1) ? (cnt >= D-1) : (cnt >= {1'b0,cfg_af} + 1);  // sai ở ngưỡng tối đa
`else
  assign almost_full  = (cnt >= {1'b0,cfg_af} + 1);
`endif
`ifdef BUG_3
  assign almost_empty = (cnt <  {1'b0,cfg_ae}) || (cnt == 0);
`elsif BUG_12
  assign almost_empty = (cfg_ae >= 28) ? (cnt < {1'b0,cfg_ae}) : (cnt <= {1'b0,cfg_ae});  // sai khi ngưỡng cao
`else
  assign almost_empty = (cnt <= {1'b0,cfg_ae});
`endif
  assign dout = mem[rp[AW-1:0]];

  wire do_pop  = pop && !empty;
`ifdef BUG_4
  wire do_push = push && !full;                // push+pop khi full bị từ chối
`else
  wire do_push = push && (!full || do_pop);
`endif

  always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
      wp <= 0; rp <= 0; overflow <= 0; underflow <= 0; ppf <= 0;
    end else if (flush) begin
      ppf <= 0;
`ifdef BUG_11
      underflow <= 0;                          // flush xóa nhầm cờ underflow
`endif
`ifdef BUG_5
      wp <= 0;                                 // flush quên reset rp
`else
      wp <= 0; rp <= 0;
`endif
`ifndef BUG_8
      if (clr_err) begin overflow <= 0; underflow <= 0; end
`endif
    end else begin
      if (do_push) begin
        mem[wp[AW-1:0]] <= din;
`ifdef BUG_6
        wp <= (wp[AW-1:0] == D-1) ? {~wp[AW], {AW{1'b0}}} : wp + 1;
        if (wp[AW-1:0] == D-1 && do_pop) mem[0] <= din;  // ghi đè sai khi wrap + pop
`else
        wp <= wp + 1;
`endif
      end
      if (do_pop) rp <= rp + 1;
      ppf <= (full && push && pop) ? ((ppf == 15) ? 15 : ppf + 1) : 0;
`ifdef BUG_10
      if (full && push && pop && ppf >= 7) mem[wp[AW-1:0] + 1] <= din;   // ghi sai ô sau 8 lần liên tiếp
`endif
      if (clr_err) begin overflow <= 0; underflow <= 0; end
      else begin
        if (push && !do_push) overflow <= 1;
`ifdef BUG_7
        if (pop && empty && !push) underflow <= 1;   // bỏ sót underflow khi push cùng lúc
`else
        if (pop && empty) underflow <= 1;
`endif
      end
    end
  end
`ifdef FORMAL
  initial assume (!rst_n);                                  // bắt đầu từ reset
  // Chứng minh các bin coverage unreachable (bất biến, k-induction)
  reg f_past = 0;
  always @(posedge clk) f_past <= 1;
  always @(*) begin
    assert (cnt <= D);                                        // bất biến phụ trợ
    assert (!(full && empty));                                // bin full_and_empty
    assert (!(almost_empty && cfg_ae == 0 && cnt != 0));      // bin ae_cfg_0
  end
  always @(posedge clk) if (f_past && rst_n && $past(rst_n) && !$past(overflow) && overflow)
    assert ($past(full));                                     // bin ovf_not_full
`endif
endmodule
