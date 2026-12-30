// Wrapper kiểm chứng cho IP mã nguồn mở axi_cdma (alexforencich/verilog-axi 516bd5d, MIT). KHÔNG thuộc IP. Gồm:
// (1) bộ phát descriptor giữ valid/dữ liệu tới khi bắt tay; (2) AXI slave tuân thủ giao thức, độ trễ và mã lỗi do input điều khiển.
`timescale 1ns / 1ps
module axi_cdma_top (
  input wire clk, input wire rst_n,
  input wire d_req, input wire [6:0] d_src, input wire [6:0] d_dst, input wire [7:0] d_len,
  input wire t_ar, input wire t_r, input wire t_aw, input wire t_w, input wire t_b,
  input wire e_r, input wire e_b, input wire e_dec,
  output reg dv, output wire dr, output reg [6:0] q_src, output reg [6:0] q_dst, output reg [7:0] q_len,
  output wire sv, output wire [3:0] serr,
  output wire arv, output wire arr, output wire [7:0] arlen, output wire [13:0] araddr,
  output reg rv, output wire rr, output reg rl,
  output wire awv, output wire awr, output wire [7:0] awlen, output wire [13:0] awaddr,
  output wire wv, output wire wr, output wire wl, output wire [3:0] wstrb,
  output reg bv, output wire br
);
  wire rst = !rst_n;
  // địa chỉ: bit 6 = 1 -> 0x0FC0..0x0FFF (sát biên 4 KB), bit 6 = 0 -> 0x0100..0x013F; độ dài 1..256 byte
  wire [13:0] src = {2'b00, q_src[6] ? 6'b111111 : 6'b000100, q_src[5:0]};
  wire [13:0] dst = {2'b01, q_dst[6] ? 6'b111111 : 6'b000100, q_dst[5:0]};
  always @(posedge clk) if (rst) begin dv <= 0; q_src <= 0; q_dst <= 0; q_len <= 0; end
    else if (dv && dr) dv <= 0;
    else if (!dv && d_req) begin dv <= 1; q_src <= d_src; q_dst <= d_dst; q_len <= d_len; end
  // kênh đọc: một burst mỗi lúc
  reg rbusy; reg [7:0] rcnt; reg [1:0] rresp; assign arr = !rbusy && t_ar;
  always @(posedge clk) if (rst) begin rbusy <= 0; rcnt <= 0; rv <= 0; rl <= 0; rresp <= 0; end
    else begin
      if (arv && arr) begin rbusy <= 1; rcnt <= arlen; end
      if (rv && rr) begin rv <= 0; if (rl) rbusy <= 0; end
      if (rbusy && (!rv || (rr && !rl)) && t_r) begin rv <= 1; rl <= rcnt == 0; rcnt <= rcnt - 1; rresp <= e_r ? {1'b1, e_dec} : 2'b00; end
    end
  // kênh ghi: một burst mỗi lúc, tối đa 7 đáp ứng B chờ
  reg wbusy; reg [2:0] bpend; reg [1:0] bresp; wire wdone = wv && wr && wl; wire bset = (bpend != 0) && !bv && t_b;
  assign awr = !wbusy && t_aw && bpend != 7; assign wr = wbusy && t_w;
  always @(posedge clk) if (rst) begin wbusy <= 0; bpend <= 0; bv <= 0; bresp <= 0; end
    else begin
      if (awv && awr) wbusy <= 1; else if (wdone) wbusy <= 0;
      if (bv && br) bv <= 0;
      if (bset) begin bv <= 1; bresp <= e_b ? {1'b1, e_dec} : 2'b00; end
      bpend <= bpend + wdone - bset;
    end
  axi_cdma #(.AXI_DATA_WIDTH(32), .AXI_ADDR_WIDTH(14), .AXI_ID_WIDTH(1), .AXI_MAX_BURST_LEN(16), .LEN_WIDTH(9), .TAG_WIDTH(1),
    .ENABLE_UNALIGNED(1)) u_dma (.clk(clk), .rst(rst), .s_axis_desc_read_addr(src), .s_axis_desc_write_addr(dst),
    .s_axis_desc_len({1'b0, q_len} + 9'd1), .s_axis_desc_tag(1'b0), .s_axis_desc_valid(dv), .s_axis_desc_ready(dr),
    .m_axis_desc_status_error(serr), .m_axis_desc_status_valid(sv),
    .m_axi_awaddr(awaddr), .m_axi_awlen(awlen), .m_axi_awvalid(awv), .m_axi_awready(awr),
    .m_axi_wstrb(wstrb), .m_axi_wlast(wl), .m_axi_wvalid(wv), .m_axi_wready(wr),
    .m_axi_bid(1'b0), .m_axi_bresp(bresp), .m_axi_bvalid(bv), .m_axi_bready(br),
    .m_axi_araddr(araddr), .m_axi_arlen(arlen), .m_axi_arvalid(arv), .m_axi_arready(arr),
    .m_axi_rid(1'b0), .m_axi_rdata({18'd0, araddr}), .m_axi_rresp(rresp), .m_axi_rlast(rl), .m_axi_rvalid(rv), .m_axi_rready(rr),
    .enable(1'b1));
endmodule
